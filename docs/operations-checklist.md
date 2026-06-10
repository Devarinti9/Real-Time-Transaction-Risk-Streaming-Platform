# Operations Checklist

## Before Release

- [ ] Validate topic names, partition counts, and retention settings.
- [ ] Enforce Schema Registry compatibility mode.
- [ ] Confirm Debezium table allowlist.
- [ ] Review replication-slot and WAL-retention monitoring.
- [ ] Verify producer idempotence and consumer offset behavior.
- [ ] Confirm DLQ dashboards and analyst ownership.
- [ ] Test replay approval workflow.
- [ ] Review dashboards, alerts, and on-call routing.
- [ ] Load test with synthetic data.
- [ ] Rotate demo credentials and disable plaintext listeners.

## After Release

- [ ] Monitor API latency and errors.
- [ ] Watch outbox backlog and connector lag.
- [ ] Watch Kafka consumer lag and DLQ volume.
- [ ] Check Flink checkpoint success and backpressure.
- [ ] Review open-case volume and analyst SLA.
