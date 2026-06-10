from pathlib import Path
import os, sys
from datetime import datetime, timezone, timedelta
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["DATABASE_URL"] = "sqlite:///./test_risk_platform.db"
from fastapi.testclient import TestClient
from app.db import Base, engine
from app.main import app
from app.services.risk_engine import velocity_tracker

client = TestClient(app)

def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    velocity_tracker._events.clear()

def payload(external_id="txn-1", **overrides):
    body = {
        "external_id": external_id,
        "account_id": "acct-1",
        "amount": 20.0,
        "currency": "USD",
        "merchant_id": "merchant-1",
        "merchant_category": "food",
        "country": "US",
        "device_id": "device-known-1",
        "ip_country": "US",
        "channel": "web",
        "event_time": datetime.now(timezone.utc).isoformat(),
    }
    body.update(overrides)
    return body

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_low_risk_transaction_is_allowed():
    response = client.post("/api/v1/transactions", json=payload())
    assert response.status_code == 200
    assert response.json()["risk_decision"]["decision"] == "ALLOW"
    assert response.json()["case"] is None

def test_high_risk_transaction_opens_case():
    response = client.post("/api/v1/transactions", json=payload(
        external_id="txn-review",
        amount=8000,
        merchant_category="electronics",
        device_id="device-new-11",
        ip_country="RU",
    ))
    assert response.status_code == 200
    body = response.json()
    assert body["risk_decision"]["score"] >= 70
    assert body["risk_decision"]["decision"] == "REVIEW"
    assert body["case"] is not None

def test_idempotent_ingestion_returns_duplicate():
    body = payload(external_id="txn-duplicate")
    first = client.post("/api/v1/transactions", json=body)
    second = client.post("/api/v1/transactions", json=body)
    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["duplicate"] is True

def test_velocity_rule_triggers_step_up_or_review():
    now = datetime.now(timezone.utc)
    result = None
    for i in range(5):
        result = client.post("/api/v1/transactions", json=payload(
            external_id=f"txn-velocity-{i}",
            account_id="acct-velocity",
            event_time=(now + timedelta(seconds=i)).isoformat(),
        ))
    assert result.status_code == 200
    assert result.json()["risk_decision"]["decision"] in {"STEP_UP", "REVIEW"}

def test_case_update():
    created = client.post("/api/v1/transactions", json=payload(
        external_id="txn-case-update", amount=9000, merchant_category="electronics", device_id="device-new-x", ip_country="RU"
    )).json()
    case_id = created["case"]["id"]
    updated = client.patch(f"/api/v1/cases/{case_id}", json={"status":"IN_REVIEW", "assigned_to":"analyst-1"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "IN_REVIEW"
