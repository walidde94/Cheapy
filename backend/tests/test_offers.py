from fastapi.testclient import TestClient
from app.models.offer import Merchant


def create_offer_payload(merchant: Merchant) -> dict:
    return {
        "title": "4K Television",
        "description": "Crystal clear 4K HDR display",
        "price": 999.99,
        "currency": "USD",
        "availability": "in_stock",
        "url": "https://example.com/tv",
        "metadata": {"category": "electronics", "brand": "Vision"},
        "merchant_id": merchant.id,
    }


def test_create_offer(client: TestClient, merchant: Merchant):
    response = client.post("/offers", json=create_offer_payload(merchant))
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "4K Television"
    assert data["merchant_id"] == merchant.id


def test_update_offer(client: TestClient, merchant: Merchant):
    create_response = client.post("/offers", json=create_offer_payload(merchant))
    offer_id = create_response.json()["id"]

    update_payload = {"price": 899.99, "availability": "limited"}
    response = client.put(f"/offers/{offer_id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["price"] == 899.99
    assert data["availability"] == "limited"


def test_recommendations(client: TestClient, merchant: Merchant):
    client.post("/offers", json=create_offer_payload(merchant))
    client.post(
        "/offers",
        json={
            "title": "Gaming Laptop",
            "description": "High refresh rate display",
            "price": 1499.0,
            "currency": "USD",
            "availability": "in_stock",
            "url": "https://example.com/laptop",
            "metadata": {"category": "electronics", "type": "laptop"},
            "merchant_id": merchant.id,
        },
    )

    response = client.get("/offers/recommendations", params={"query": "laptop"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["title"] in {"Gaming Laptop", "4K Television"}
