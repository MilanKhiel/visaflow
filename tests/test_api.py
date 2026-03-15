from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict
from uuid import UUID

from fastapi.testclient import TestClient

import app.api.main as api_main


def test_create_and_get_payment_flow(monkeypatch) -> None:
    store: Dict[str, Dict[str, Any]] = {}
    queue_items = []

    def fake_create_payment_record(payment_row: Dict[str, Any]) -> None:
        now = datetime.now(tz=timezone.utc)
        store[payment_row["id"]] = {
            **payment_row,
            "amount": Decimal(str(payment_row["amount"])),
            "created_at": now,
            "updated_at": now,
        }

    def fake_get_payment_by_id(payment_id: UUID) -> Dict[str, Any] | None:
        return store.get(str(payment_id))

    def fake_enqueue_payment(payment_id: str) -> None:
        queue_items.append(payment_id)

    monkeypatch.setattr(api_main, "create_payment_record", fake_create_payment_record)
    monkeypatch.setattr(api_main, "get_payment_by_id", fake_get_payment_by_id)
    monkeypatch.setattr(api_main, "enqueue_payment", fake_enqueue_payment)

    client = TestClient(api_main.app)

    create_resp = client.post(
        "/payments",
        json={
            "amount": "1200.50",
            "currency": "usd",
            "card_country": "us",
            "ip_country": "gb",
            "card_bin": "777123",
            "merchant_id": "merchant-1",
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["status"] == "queued"
    assert len(queue_items) == 1

    payment_id = created["id"]
    get_resp = client.get(f"/payments/{payment_id}")
    assert get_resp.status_code == 200
    payment = get_resp.json()
    assert payment["id"] == payment_id
    assert payment["status"] == "queued"
    assert payment["currency"] == "USD"
    assert payment["card_country"] == "US"
    assert payment["ip_country"] == "GB"
