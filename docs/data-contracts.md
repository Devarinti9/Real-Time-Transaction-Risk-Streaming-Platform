# Data Contracts

## Topic Inventory

| Topic | Producer | Consumer | Purpose |
|---|---|---|---|
| `transactions.v1` | ingestion publisher | risk worker, Flink | normalized transaction events |
| `risk-signals.v1` | risk worker | case worker | explainable rule-based signals |
| `risk-velocity-signals.v1` | Flink SQL job | enrichment pipeline | windowed velocity anomalies |
| `cases.v1` | case worker | downstream ops | case lifecycle events |
| `transactions.dlq.v1` | error handler | operations | records requiring investigation |

## Schema Evolution

The repository includes `infra/schemas/transaction-event.avsc`. Treat schemas as API contracts. Add fields with compatible defaults. Do not remove required fields without a versioned migration.

## Idempotency

`external_id` is globally unique for transaction ingestion. Consumers should also persist processed event IDs before applying side effects.
