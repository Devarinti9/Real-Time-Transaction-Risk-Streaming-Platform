from pathlib import Path
import os, sys
from datetime import datetime, timezone, timedelta
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DATABASE_URL", "sqlite:///./risk_platform.db")
from app.db import Base, SessionLocal, engine
from app.schemas import TransactionCreate
from app.services.pipeline import ingest_and_evaluate

Base.metadata.create_all(bind=engine)
now = datetime.now(timezone.utc)
items = [
    TransactionCreate(external_id="txn-safe-001", account_id="acct-safe", amount=49.95, merchant_id="coffee-shop", merchant_category="food", country="US", device_id="device-known-1", ip_country="US", channel="mobile", event_time=now),
    TransactionCreate(external_id="txn-review-001", account_id="acct-review", amount=7250.00, merchant_id="electronics-1", merchant_category="electronics", country="US", device_id="device-new-77", ip_country="RU", channel="web", event_time=now + timedelta(seconds=1)),
]
with SessionLocal() as db:
    for item in items:
        _, decision, case, duplicate = ingest_and_evaluate(db, item)
        print({"external_id": item.external_id, "score": decision.score, "decision": decision.decision, "case": bool(case), "duplicate": duplicate})
