from fastapi.testclient import TestClient

from app.models.offer import Merchant

from .test_offers import create_offer_payload


def test_register_click_updates_billing(client: TestClient, merchant: Merchant):
    offer_response = client.post("/offers", json=create_offer_payload(merchant))
    offer_id = offer_response.json()["id"]

    click_payload = {"offer_id": offer_id, "shopper_query": "tv deals", "cost_per_click": 1.25}
    response = client.post("/clicks", json=click_payload)
    assert response.status_code == 201

    ledger_response = client.get(f"/offers/merchants/{merchant.id}/billing")
    assert ledger_response.status_code == 200
    ledger = ledger_response.json()
    assert ledger["total_spend"] == 1.25
