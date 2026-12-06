"""Opt-in Octopart enrichment. A failed lookup yields only coverage evidence."""

import json
import math
import os
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

TOKEN_URL = "https://identity.nexar.com/connect/token"
GRAPHQL_URL = "https://api.nexar.com/graphql"

# Octopart API Reference, Supply schema: Query.supMultiMatch, SupPartMatchQuery,
# SupPart, SupSpec, SupDocument, SupPartSeller, SupOffer and SupPricePoint.
# https://docs.developer.altium.com/octopart-api-docs/reference/supply/schema.graphql
# Exact Part Match example and lifecycle attribute selection:
# https://www.altium.com/documentation/altium-developer-center/octopart/api/example-queries#exact-part-match
# https://support.nexar.com/support/solutions/articles/101000434626-supply-lifecycle-information-for-parts
QUERY = """
query MatchParts($queries: [SupPartMatchQuery!]!) {
  supMultiMatch(queries: $queries) {
    hits
    reference
    error
    parts {
      mpn
      specs {
        attribute { shortname }
        displayValue
      }
      bestDatasheet { url }
      sellers {
        company { name }
        offers {
          inventoryLevel
          moq
          factoryLeadDays
          prices { price currency quantity }
        }
      }
    }
  }
}
"""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _post(url, headers, body):
    with build_opener(_NoRedirect()).open(Request(url, body, headers), timeout=10) as response:
        payload = response.read(2_000_001)
    if len(payload) > 2_000_000:
        raise ValueError("response size limit")
    return json.loads(payload)


def _field(row, key, expected):
    if not isinstance(row, dict) or key not in row or type(row[key]) not in expected:
        raise ValueError(f"missing or invalid {key}")
    return row[key]


def _string(row, key):
    value = _field(row, key, (str,))
    if not value.strip():
        raise ValueError(f"empty {key}")
    return value


def _number(row, key, *types):
    value = _field(row, key, types)
    if value < 0 or (type(value) is float and not math.isfinite(value)):
        raise ValueError(f"invalid {key}")
    return value


def _parse_part(part):
    statuses = []
    for spec in _field(part, "specs", (list,)):
        attribute = _field(spec, "attribute", (dict,))
        name = _string(attribute, "shortname")
        if name == "lifecyclestatus":
            statuses.append(_string(spec, "displayValue"))
    if len(statuses) != 1:
        raise ValueError("missing or ambiguous lifecyclestatus")
    datasheet = _field(part, "bestDatasheet", (dict,))
    url = _string(datasheet, "url")
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("invalid datasheet URL")
    offers = []
    for seller in _field(part, "sellers", (list,)):
        company = _string(_field(seller, "company", (dict,)), "name")
        for offer in _field(seller, "offers", (list,)):
            prices = [
                dict(price=_number(price, "price", int, float),
                     currency=_string(price, "currency"),
                     quantity=_number(price, "quantity", int))
                for price in _field(offer, "prices", (list,))
            ]
            offers.append(dict(seller=company, stock=_number(offer, "inventoryLevel", int),
                               moq=_number(offer, "moq", int),
                               factory_lead_days=_number(offer, "factoryLeadDays", int),
                               prices=prices))
    return dict(status=statuses[0], datasheet_url=url, offers=offers)


def parse_response(response, mpns):
    """Resolve the echoed input reference and require one exact part per MPN."""
    if not isinstance(response, dict) or response.get("errors"):
        raise ValueError("GraphQL returned errors or an invalid response")
    rows = _field(_field(response, "data", (dict,)), "supMultiMatch", (list,))
    matches = {}
    for row in rows:
        reference = _string(row, "reference")
        if reference not in mpns or reference in matches:
            raise ValueError("unexpected or repeated match reference")
        matches[reference] = row
    results, reasons = {}, {}
    for mpn in mpns:
        try:
            row = matches.get(mpn)
            if row is None:
                raise ValueError("missing match reference")
            if _field(row, "error", (str, type(None))):
                raise ValueError("Octopart returned a match error")
            _number(row, "hits", int)
            parts = [part for part in _field(row, "parts", (list,))
                     if _string(part, "mpn").strip().upper() == mpn.upper()]
            if len(parts) != 1:
                raise ValueError("no unique exact MPN match")
            results[mpn] = _parse_part(parts[0])
        except ValueError as exc:
            reasons[mpn] = str(exc)
    return results, reasons


def configuration(environ=None):
    env = os.environ if environ is None else environ
    return env.get("EXTRUDE_BOM_LIVE") == "1", bool(env.get("NEXAR_CLIENT_ID") and env.get("NEXAR_CLIENT_SECRET"))


def enrich(mpns, *, transport=_post, environ=None):
    """Return data, per-MPN failures, and an optional reason the step was skipped."""
    env = os.environ if environ is None else environ
    enabled, credentials = configuration(env)
    if not enabled or not credentials:
        reasons = []
        if not enabled:
            reasons.append("EXTRUDE_BOM_LIVE is disabled")
        if not credentials:
            reasons.append("NEXAR_CLIENT_ID or NEXAR_CLIENT_SECRET is missing")
        return {}, {}, "; ".join(reasons)
    client_id = env["NEXAR_CLIENT_ID"]
    secret = env["NEXAR_CLIENT_SECRET"]
    mpns = tuple(dict.fromkeys(mpns))
    if not mpns:
        return {}, {}, "no fitted MPNs to enrich"
    try:
        form = urlencode(dict(grant_type="client_credentials", client_id=client_id,
                              client_secret=secret, scope="supply.domain")).encode()
        token = _string(transport(TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"},
                                  form), "access_token")
        if any(ch.isspace() for ch in token):
            raise ValueError("invalid OAuth token")
    except (OSError, ValueError, TimeoutError):
        return {}, dict.fromkeys(mpns, "OAuth transport or response failed"), None

    query = [dict(mpn=mpn, reference=mpn) for mpn in mpns]
    try:
        body = json.dumps(dict(query=QUERY, variables=dict(queries=query))).encode()
        response = transport(GRAPHQL_URL, {"Content-Type": "application/json",
                                           "Authorization": f"Bearer {token}"}, body)
    except (OSError, ValueError, TimeoutError):
        return {}, dict.fromkeys(mpns, "GraphQL transport or response failed"), None
    try:
        results, reasons = parse_response(response, mpns)
    except ValueError as exc:
        return {}, dict.fromkeys(mpns, str(exc)), None
    return results, reasons, None
