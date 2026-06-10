# Service-Level Objectives

Suggested targets for a production implementation:

| SLI | Target |
|---|---|
| ingestion API availability | 99.9% monthly |
| ingestion p95 latency | < 300 ms |
| risk-signal freshness | 99% within 5 seconds |
| case creation freshness for review events | 99% within 10 seconds |
| Kafka consumer lag | below agreed topic threshold |
| DLQ rate | alert when above baseline |

These targets are planning examples. Validate them against business requirements and capacity tests.
