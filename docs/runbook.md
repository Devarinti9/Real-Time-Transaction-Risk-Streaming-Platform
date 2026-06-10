# Operational Runbook

## API unhealthy

1. Check `/health`.
2. Review application logs.
3. Check database connectivity.
4. Inspect transaction latency metrics.

## Kafka consumer lag rising

1. Inspect Kafka UI consumer groups.
2. Check worker error logs.
3. Review DLQ topic volume.
4. Scale consumers only after confirming partition count.

## Debezium connector failed

1. Query Kafka Connect REST status.
2. Check PostgreSQL replication slot state.
3. Check WAL retention and connector credentials.
4. Do not delete offsets until the recovery plan is understood.

## Flink checkpoint failures

1. Check checkpoint duration and failure count.
2. Review state-backend access.
3. Inspect backpressure and watermark delay.
4. Restore from a controlled savepoint when appropriate.
