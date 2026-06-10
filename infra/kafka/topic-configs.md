# Kafka Topic Configuration Guide

Recommended local topic settings are intentionally small. Production settings must be sized for throughput, recovery objectives, and broker count.

| Topic | Local Partitions | Production Considerations |
|---|---:|---|
| `transactions.v1` | 3 | partition by account ID; set retention for replay window |
| `risk-signals.v1` | 3 | partition by account ID; monitor consumer lag |
| `risk-velocity-signals.v1` | 3 | align with Flink parallelism |
| `cases.v1` | 3 | retain for downstream workflow audit |
| `transactions.dlq.v1` | 3 | longer retention; restricted analyst access |

## Security

Use TLS and SASL in shared environments. Grant producers and consumers topic-level permissions through least-privilege ACLs. Restrict DLQ access because payloads may contain sensitive transaction attributes.
