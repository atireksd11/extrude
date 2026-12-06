"""BOM lifecycle and cost evidence using the existing mapped CSV rows."""

from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
import math
import re
from types import SimpleNamespace

from extrude import nexar_client
from extrude.bom_lifecycle_table import TABLE_VERSION, lookup, normalize_mpn
from extrude.parse.workspace_bom import csv_facts, mapped_rows

FAMILY = "bom.lifecycle"

# Literal package labels and KiCad library names observed on the cohort.
_PACKAGES = {
    "0402": "0402",
    "0603": "0603",
    "0805": "0805",
    "c_0402_1005metric": "0402",
    "r_0402_1005metric": "0402",
    "c_0603_1608metric": "0603",
    "r_0603_1608metric": "0603",
    "c_0805_2012metric": "0805",
    "r_0805_2012metric": "0805",
    "dip-40": "DIP-40",
    "lqfp-32": "LQFP-32",
    "tqfp-32": "TQFP-32",
}


def normalize_footprint(footprint):
    return _PACKAGES.get(footprint.strip().rsplit(":", 1)[-1].lower())


def _column(columns, *aliases):
    candidates = [col for col in columns if col.strip().casefold() in aliases]
    return candidates[0] if len(candidates) == 1 else None


def _unit_price(raw):
    text = raw.strip().removeprefix("$").strip()
    if not re.fullmatch(r"(?:\d{1,12}(?:\.\d{1,8})?|\.\d{1,8})", text):
        return None
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def _money(amount):
    text = format(amount, "f")
    if "." not in text:
        return f"${text}.00"
    whole, fraction = text.split(".")
    return f"${whole}.{fraction.rstrip('0').ljust(2, '0')}"


def _finding(path, rows, kind, message, fix, entry, *, blocked=False):
    refs = ", ".join(ref for row in rows for ref in row["references"])
    mpn = entry.mpn or "missing"
    measured = "; ".join(f"{', '.join(row['references'])} {row['value'] or 'unrecorded'}" for row in rows)
    citation = f"BOM lifecycle table {TABLE_VERSION}, read {entry.read_date}, source {entry.source or 'no matching table entry'}"
    facts = (f"MPN {mpn}. BOM value {measured}; table value {entry.description or 'unavailable'}. "
             f"Status {entry.status}; LTB {entry.last_time_buy or 'unpublished'}; "
             f"successor {entry.successor or 'unrecorded'}. {citation}.")
    detail = f"{message} " if message else ""
    return dict(rule_id=f"{FAMILY}.{kind}", domain="bom", status="verified",
                severity="error" if blocked else "warning", lifecycle="present_at_head",
                summary=f"{'BLOCKED' if blocked else 'REVIEW'} — {refs}: {detail}{facts} {fix}",
                sources=[(path, f"line {row['line']}: {', '.join(row['references'])}") for row in rows])


def _compare(path, row, entry, parsers, notes):
    kind = {"EOL": "lifecycle_eol", "Obsolete": "lifecycle_obsolete", "NRND": "lifecycle_nrnd"}.get(entry.status)
    if kind:
        fix = ("Redesign around a supported processor." if entry.status == "EOL" else
               "Qualify the successor and verify electrical, firmware, and footprint compatibility.")
        yield _finding(path, [row], kind, entry.migration_note, fix, entry, blocked=entry.status != "NRND")
    if entry.value is not None:
        measured = parsers[entry.value_kind](row["value"])
        gap = None if measured is None else abs(measured - entry.value)
        band = entry.value * max(entry.tolerance, .05)
        if gap is None:
            notes.append(f"Not checked: {', '.join(row['references'])} value was not parsed.")
        elif gap > band and not math.isclose(gap, band, rel_tol=1e-12):
            yield _finding(path, [row], "mpn_value_mismatch", "BOM value differs from the table.",
                           "Correct the BOM value or select an MPN with the required value.", entry)
    footprint = normalize_footprint(row["footprint"])
    if footprint is None:
        notes.append(f"Not checked: {', '.join(row['references'])} footprint is unmapped.")
    elif footprint != entry.package:
        yield _finding(path, [row], "mpn_footprint_mismatch",
                       f"BOM footprint {row['footprint']} maps to {footprint}; table package is {entry.package}.",
                       "Use the specified package footprint or select a package-compatible MPN.", entry)


def _conflict_key(row, entry, parsers):
    value = row["value"].strip()
    if not value:
        return None
    parse = parsers.get(entry.value_kind)
    if parse is None:
        prefix = row["references"][0][:1]
        parse = {"R": parsers["resistance"], "C": parsers["capacitance"]}.get(prefix)
    measured = parse(value) if parse is not None else None
    return measured if measured is not None else value.casefold()


def analyze_bom(path, data, parts, exclusions, parsers):
    """Analyze explicit MPN columns without treating distributor SKU as an MPN."""
    try:
        facts = csv_facts(data, "\t" if path.lower().endswith(".tsv") else ",")
        cols = facts["columns"]
        mapping = SimpleNamespace(
            reference_column=_column(cols, "reference", "references", "ref", "refs", "designator"),
            part_column=_column(cols, "mpn", "manufacturer part number", "manufacturer part #"),
            quantity_column=_column(cols, "quantity", "qty"),
            dnp_column=_column(cols, "dnp", "dni", "population", "do not populate"),
        )
        if not mapping.reference_column or not mapping.part_column:
            return [], [(path, FAMILY, "Not checked: BOM requires explicit designator and manufacturer MPN columns.")], set()
        rows = mapped_rows(facts, mapping, include_fields=True)
    except ValueError as exc:
        return [], [(path, FAMILY, f"Not checked: {exc}")], set()
    notes = [f"Not checked: BOM line {issue['line']}: {issue['detail']}" for issue in rows["issues"]]
    value_col = _column(cols, "value", "comment")
    footprint_col = _column(cols, "footprint", "package")
    price_col = _column(cols, "unit price", "unit price (usd)", "unit (usd)", "cost/item")
    source_col = _column(cols, "price source", "source", "link")
    date_col = _column(cols, "price read date", "read date")
    currency_col = _column(cols, "currency")
    findings, unknown, unpriced = [], [], []
    total = Decimal(0)
    groups = defaultdict(list)
    for row in rows["rows"]:
        refs, fields = row["references"], row["fields"]
        row["value"] = fields.get(value_col, "").strip()
        row["footprint"] = fields.get(footprint_col, "").strip()
        excluded = tuple(ref for ref in refs if row["dnp"] or ref in exclusions
                         or (ref in parts and (not parts[ref].fitted or not parts[ref].in_bom)))
        fitted = tuple(ref for ref in refs if ref not in excluded)
        price = _unit_price(fields.get(price_col, "")) if fields.get(currency_col, "USD").strip().upper() == "USD" else None
        source = fields.get(source_col, "").strip() or path
        read_date = fields.get(date_col, "").strip() or date.today().isoformat()
        quantity = row["quantity"]
        if excluded:
            excluded_qty = quantity if not fitted else len(excluded) if quantity == len(refs) else None
            would_be = (_money(price * excluded_qty) if price is not None and excluded_qty is not None
                        else "unpriced or quantity ambiguous")
            provenance = f"; source {source}; read {read_date}" if price is not None else ""
            notes.append(f"DNP/excluded {', '.join(excluded)} — would-be cost {would_be}{provenance}.")
        if not fitted:
            continue
        row["references"] = fitted
        fitted_qty = quantity if not excluded else len(fitted) if quantity == len(refs) else None
        if price is None or fitted_qty is None:
            unpriced.append(", ".join(fitted))
        else:
            cost = price * fitted_qty
            total += cost
            notes.append(f"{', '.join(fitted)} reference cost: {fitted_qty} × {_money(price)} = "
                         f"{_money(cost)} USD; source {source}; read {read_date}.")
        entry = lookup(row["part"])
        if not row["part"]:
            findings.append(_finding(path, [row], "missing_mpn", "Manufacturer part number missing.",
                                     "Enter the exact manufacturer part number for the fitted item.", entry))
            continue
        groups[normalize_mpn(row["part"])].append(row)
        if entry.status == "unknown":
            unknown.append(f"{', '.join(fitted)} ({entry.mpn})")
        else:
            findings.extend(_compare(path, row, entry, parsers, notes))
    for mpn, group in groups.items():
        entry = lookup(mpn)
        if len({_conflict_key(row, entry, parsers) for row in group} - {None}) > 1:
            findings.append(_finding(path, group, "duplicate_mpn_conflict",
                                     "The same MPN is recorded with conflicting values.",
                                     "Reconcile all BOM values against the manufacturer's part specification.", entry))
    if unknown:
        notes.append(f"Not checked: lifecycle unknown for {len(unknown)} fitted BOM line(s): {'; '.join(unknown)}.")
    if unpriced or rows["issues"]:
        detail = f"; {len(rows['issues'])} ambiguous line(s)" if rows["issues"] else ""
        names = f": {'; '.join(unpriced)}" if unpriced else ""
        notes.append(f"Fitted reference cost total PARTIAL: {_money(total)} USD; {len(unpriced)} unpriced fitted "
                     f"line(s){names}{detail}.")
    else:
        notes.append(f"Fitted reference cost total COMPLETE: {_money(total)} USD.")
    return findings, [(path, FAMILY, note) for note in notes], set(groups)


def live_coverage(mpns):
    results, rejected, skip = nexar_client.enrich(sorted(mpns))
    if skip:
        return [("", FAMILY, f"Not checked: live enrichment — {skip}.")]
    notes = [("", FAMILY, f"Not checked: live enrichment for {mpn} — {reason}.")
             for mpn, reason in rejected.items()]
    for mpn, result in results.items():
        notes.append(("", FAMILY, f"Octopart enrichment for {mpn}: {result['status']}; "
                      f"datasheet {result['datasheet_url']}; {len(result['offers'])} parsed offers."))
        for offer in result["offers"]:
            prices = ", ".join(f"{price['quantity']}+ at {price['price']} {price['currency']}"
                               for price in offer["prices"]) or "no price breaks"
            notes.append(("", FAMILY, f"Octopart enrichment for {mpn}, {offer['seller']}: "
                          f"stock {offer['stock']}; MOQ {offer['moq']}; factory lead time "
                          f"{offer['factory_lead_days']} days; {prices}."))

    return notes
