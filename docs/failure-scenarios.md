# Failure Scenarios

## Duplicate client submission

Mitigation: unique `external_id`, idempotent response, consumer-side deduplication.

## Worker crash after reading event

Mitigation: commit Kafka offsets only after successful side effects; publish failed records to a retry or DLQ path.

## Database write succeeds but publish fails

Mitigation: transactional outbox table and CDC/outbox publisher.

## Debezium outage

Mitigation: connector resumes from stored offsets; monitor slot lag and WAL retention.

## Schema-breaking change

Mitigation: Schema Registry compatibility policy and versioned topics for intentional breaks.

## Flink restart

Mitigation: checkpoint recovery and replay from Kafka offsets.
