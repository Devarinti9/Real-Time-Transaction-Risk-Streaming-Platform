"""Kafka risk worker for asynchronous streaming mode."""
import asyncio
import json
import os
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from app.schemas import TransactionCreate
from app.services.risk_engine import evaluate

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092")
IN_TOPIC = os.getenv("KAFKA_TRANSACTION_TOPIC", "transactions.v1")
OUT_TOPIC = os.getenv("KAFKA_RISK_TOPIC", "risk-signals.v1")
DLQ_TOPIC = os.getenv("KAFKA_DLQ_TOPIC", "transactions.dlq.v1")
GROUP = os.getenv("KAFKA_RISK_GROUP", "risk-engine-v1")

async def main():
    consumer = AIOKafkaConsumer(IN_TOPIC, bootstrap_servers=BOOTSTRAP, group_id=GROUP, enable_auto_commit=False)
    producer = AIOKafkaProducer(bootstrap_servers=BOOTSTRAP, enable_idempotence=True)
    await consumer.start(); await producer.start()
    try:
        async for msg in consumer:
            try:
                envelope = json.loads(msg.value.decode())
                payload = envelope.get("payload", envelope)
                tx = TransactionCreate.model_validate(payload)
                result = evaluate(tx)
                event = {
                    "event_id": envelope.get("event_id"),
                    "transaction_external_id": tx.external_id,
                    "score": result.score,
                    "decision": result.decision,
                    "reasons": result.reasons,
                    "rule_hits": result.rule_hits,
                }
                await producer.send_and_wait(OUT_TOPIC, json.dumps(event).encode(), key=tx.account_id.encode())
            except Exception as exc:
                dlq = {"source_topic": IN_TOPIC, "payload": msg.value.decode(errors="replace"), "error": str(exc)}
                await producer.send_and_wait(DLQ_TOPIC, json.dumps(dlq).encode())
            finally:
                await consumer.commit()
    finally:
        await consumer.stop(); await producer.stop()

if __name__ == "__main__":
    asyncio.run(main())
