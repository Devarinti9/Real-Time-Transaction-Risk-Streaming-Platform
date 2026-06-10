# Architecture

## Goals

The platform separates transaction acceptance, event propagation, stateful evaluation, case creation, and operational visibility. The local quick-start path keeps the same domain boundaries but executes them in-process for fast demonstration.

## Full Streaming Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as Ingestion API
    participant DB as PostgreSQL
    participant DBZ as Debezium
    participant K as Kafka
    participant F as Flink / Risk Worker
    participant C as Case Worker
    Client->>API: POST /transactions
    API->>DB: Insert transaction + outbox event
    API-->>Client: Decision response in quick-start mode
    DBZ->>DB: Read committed row changes
    DBZ->>K: Publish CDC record
    K->>F: Consume transaction event
    F->>K: Publish risk signal
    K->>C: Consume risk signal
    C->>DB: Create or update case
```

## Reliability Principles

- Use unique external transaction IDs for idempotency.
- Store an outbox event in the same database workflow as transaction acceptance.
- Use durable Kafka topics for asynchronous processing and replay.
- Use dead-letter topics for records that cannot be processed safely.
- Use Schema Registry compatibility checks as contracts evolve.
- Use Flink checkpoints and replayable Kafka offsets for failure recovery.

## Asynchronous Worker Chain

In full streaming mode, `workers/outbox_publisher.py` polls unpublished outbox rows and publishes normalized transaction events. `workers/risk_consumer.py` evaluates events and routes failures to `transactions.dlq.v1`. `workers/case_consumer.py` persists decisions and opens review cases.

The API runs with `SYNC_EVALUATION_ENABLED=false` in Docker mode so the streaming worker chain owns the asynchronous decision path.
