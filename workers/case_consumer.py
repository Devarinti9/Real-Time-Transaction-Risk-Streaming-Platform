"""Persists asynchronous risk decisions and opens analyst cases."""
import asyncio
import json
import os
from aiokafka import AIOKafkaConsumer
from app.db import SessionLocal
from app.models import RiskCase, RiskDecision
from app.services.audit import record

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092")
IN_TOPIC = os.getenv("KAFKA_RISK_TOPIC", "risk-signals.v1")
GROUP = os.getenv("KAFKA_CASE_GROUP", "case-management-v1")
THRESHOLD = int(os.getenv("RISK_CASE_THRESHOLD", "70"))

async def main():
    consumer = AIOKafkaConsumer(IN_TOPIC, bootstrap_servers=BOOTSTRAP, group_id=GROUP, enable_auto_commit=False)
    await consumer.start()
    try:
        async for msg in consumer:
            signal = json.loads(msg.value.decode())
            external_id = signal["transaction_external_id"]
            with SessionLocal() as db:
                decision = db.query(RiskDecision).filter(RiskDecision.transaction_external_id == external_id).first()
                if not decision:
                    decision = RiskDecision(
                        transaction_external_id=external_id,
                        score=int(signal["score"]),
                        decision=signal["decision"],
                        reasons=signal["reasons"],
                        rule_hits=signal["rule_hits"],
                    )
                    db.add(decision); db.commit()
                case = db.query(RiskCase).filter(RiskCase.transaction_external_id == external_id).first()
                if int(signal["score"]) >= THRESHOLD and not case:
                    case = RiskCase(
                        case_reference=f"CASE-{external_id}",
                        transaction_external_id=external_id,
                        score=int(signal["score"]),
                        reasons=signal["reasons"],
                    )
                    db.add(case); db.commit()
                record(db, action="ASYNC_RISK_SIGNAL_PROCESSED", entity_type="transaction", entity_id=external_id,
                       detail={"score": signal["score"], "decision": signal["decision"], "case_opened": bool(case)})
            await consumer.commit()
    finally:
        await consumer.stop()

if __name__ == "__main__":
    asyncio.run(main())
