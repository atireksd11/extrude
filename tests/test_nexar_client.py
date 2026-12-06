import json
from urllib.parse import parse_qs

import pytest

from extrude import nexar_client


@pytest.fixture
def response():
    return {"data": {"supMultiMatch": [{
        "reference": "LM339", "hits": 1, "error": None, "parts": [{
            "mpn": "LM339",
            "specs": [{"attribute": {"shortname": "lifecyclestatus"},
                       "displayValue": "Production (Last Updated: 2 years ago)"}],
            "bestDatasheet": {"url": "https://example.com/example.pdf"},
            "sellers": [{"company": {"name": "Example"}, "offers": [{
                "inventoryLevel": 50, "moq": 1, "factoryLeadDays": 42,
                "prices": [{"price": .5, "quantity": 1, "currency": "USD"}],
            }]}],
        }],
    }]}}


def test_oauth_and_match_shape(response):
    calls = []

    def transport(url, headers, body):
        calls.append(url)
        if url == nexar_client.TOKEN_URL:
            assert parse_qs(body.decode()) == {"grant_type": ["client_credentials"],
                                                "client_id": ["fixture-id"], "client_secret": ["fixture-secret"],
                                                "scope": ["supply.domain"]}
            return {"access_token": "fixture-token"}
        assert url == nexar_client.GRAPHQL_URL
        assert headers["Authorization"] == "Bearer fixture-token"
        assert json.loads(body)["variables"] == {"queries": [{"mpn": "LM339", "reference": "LM339"}]}
        return response

    results, failed, skip = nexar_client.enrich(
        ["LM339"], transport=transport,
        environ={"EXTRUDE_BOM_LIVE": "1", "NEXAR_CLIENT_ID": "fixture-id", "NEXAR_CLIENT_SECRET": "fixture-secret"},
    )
    assert calls == [nexar_client.TOKEN_URL, nexar_client.GRAPHQL_URL]
    assert not failed and skip is None
    assert results["LM339"]["status"].startswith("Production")
    assert results["LM339"]["offers"][0]["factory_lead_days"] == 42


@pytest.mark.parametrize("field", ["mpn", "specs", "bestDatasheet", "sellers", "moq", "factoryLeadDays",
                                  "inventoryLevel", "prices", "quantity", "currency", "price"])
def test_missing_required_field_fails_closed(response, field):
    part = response["data"]["supMultiMatch"][0]["parts"][0]
    offer = part["sellers"][0]["offers"][0]
    price = offer["prices"][0]
    for container in (part, offer, price):
        if field in container:
            del container[field]
    results, reasons = nexar_client.parse_response(response, ["LM339"])
    assert results == {}
    assert field in reasons["LM339"]


def test_missing_credentials_and_disabled_do_not_send():
    def unexpected(*args):
        pytest.fail("transport called while enrichment was disabled")

    for env in ({}, {"EXTRUDE_BOM_LIVE": "1"}, {"NEXAR_CLIENT_ID": "id", "NEXAR_CLIENT_SECRET": "secret"}):
        results, failed, reason = nexar_client.enrich(["LM339"], transport=unexpected, environ=env)
        assert results == failed == {}
        assert reason


def test_transport_failure_once_and_response_errors():
    calls = []

    def transport(url, headers, body):
        calls.append(url)
        if url == nexar_client.TOKEN_URL:
            return {"access_token": "fixture-token"}
        raise OSError("fixture-secret must never appear in diagnostics")

    found, failed, reason = nexar_client.enrich(
        ["LM339"], transport=transport,
        environ={"EXTRUDE_BOM_LIVE": "1", "NEXAR_CLIENT_ID": "fixture-id", "NEXAR_CLIENT_SECRET": "fixture-secret"},
    )
    assert found == {} and reason is None
    assert failed == {"LM339": "GraphQL transport or response failed"}
    assert calls == [nexar_client.TOKEN_URL, nexar_client.GRAPHQL_URL]
    with pytest.raises(ValueError, match="GraphQL"):
        nexar_client.parse_response({"errors": [{"message": "plan unavailable"}]}, ["LM339"])
