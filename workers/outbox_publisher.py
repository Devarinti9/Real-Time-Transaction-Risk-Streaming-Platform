"""Transactional-outbox publisher for full streaming mode.

Polls unpublished database outbox rows, publishes normalized transaction events to
Kafka with idempotent producer semantics, and marks rows published only after the
broker acknowledges the write.
"""
import asyncio
import json
import os
from aiokafka import AIOKafkaProducer
from app.db import SessionLocal
from app.models import OutboxEvent

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092")
TOPIC = os.getenv("KAFKA_TRANSACTION_TOPIC", "transactions.v1")
POLL_SECONDS = float(os.getenv("OUTBOX_POLL_SECONDS", "1"))

async def publish_batch(producer: AIOKafkaProducer) -> int:
    with SessionLocal() as db:
        rows = db.query(OutboxEvent).filter(OutboxEvent.published.is_(False)).order_by(OutboxEvent.id).limit(100).all()
        for row in rows:
            envelope = {
                "event_id": str(row.id),
                "event_type": row.event_type,
                "aggregate_id": row.aggregate_id,
                "payload": row.payload,
            }
            await producer.send_and_wait(TOPIC, json.dumps(envelope).encode(), key=row.aggregate_id.encode())
            row.published = True
            db.add(row)
        db.commit()
        return len(rows)

async def main():
    producer = AIOKafkaProducer(bootstrap_servers=BOOTSTRAP, enable_idempotence=True)
    await producer.start()
    try:
        while True:
            published = await publish_batch(producer)
            if published == 0:
                await asyncio.sleep(POLL_SECONDS)
    finally:
        await producer.stop()

if __name__ == "__main__":
    asyncio.run(main())
