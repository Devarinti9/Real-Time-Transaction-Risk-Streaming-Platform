# Real-Time Transaction Risk Streaming Platform

Corporate-style reference implementation for ingesting transactions, evaluating real-time risk, creating review cases, and operating a CDC + Kafka + Flink streaming architecture.

The repository supports two modes:

1. **Quick-start mode**: one FastAPI process with SQLite and an in-process event pipeline. This mode runs immediately in GitHub Codespaces without Kafka or Docker.
2. **Full streaming mode**: PostgreSQL, Debezium CDC, Kafka, Schema Registry, Redis, Flink SQL, Prometheus, Grafana, and worker processes through Docker Compose.

## Why this project exists

Fraud and operational-risk systems must respond quickly to events while preserving replayability, auditability, and explainable decisions. This project demonstrates a production-oriented architecture with:

- immutable transaction events
- idempotent ingestion
- configurable risk rules
- velocity checks
- CDC artifacts
- Kafka topic contracts
- case-management workflow
- dead-letter topics
- replay guidance
- observability assets
- operational runbooks

## Architecture

```mermaid
flowchart LR
    C[Client] --> API[Transaction Ingestion API]
    API --> PG[(PostgreSQL)]
    API --> OUT[(Outbox Events)]
    PG --> DBZ[Debezium CDC]
    OUT --> K[Kafka transactions.v1]
    DBZ --> CDC[Kafka CDC topics]
    K --> FLINK[Flink Risk Aggregation]
    K --> RW[Risk Worker]
    FLINK --> SIG[Kafka risk-signals.v1]
    RW --> SIG
    SIG --> CW[Case Worker]
    CW --> CASES[(Risk Cases)]
    API --> MET[/metrics]
    MET --> PROM[Prometheus]
    PROM --> GRAF[Grafana]
```

## Main Capabilities

- Submit and validate transactions
- Prevent duplicate ingestion with idempotency keys
- Evaluate amount, velocity, geography, merchant-risk, and device-risk signals
- Store explainable risk decisions
- Open investigation cases above a configurable threshold
- Update case status and analyst notes
- Expose risk metrics and dashboard summaries
- Generate test traffic with a demo script
- Run transactional-outbox publisher and Kafka consumers in full streaming mode
- Publish failures to a dead-letter topic for investigation
- Register a Debezium PostgreSQL connector
- Use Flink SQL for sliding-window velocity aggregation

## Quick Start in GitHub Codespaces

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
cp .env.example .env
python scripts/seed_demo.py
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open the forwarded port and visit:

```text
/docs
```

Run tests:

```bash
python -m pytest -q
```

## Docker Compose Full Stack

```bash
cp .env.example .env
docker compose --profile streaming up --build -d
bash scripts/bootstrap_topics.sh
bash scripts/register_debezium_connector.sh
```

Open:

```text
API docs:       http://localhost:8000/docs
Kafka UI:       http://localhost:8080
Prometheus:     http://localhost:9090
Grafana:        http://localhost:3000
Schema Registry:http://localhost:8081
Kafka Connect:  http://localhost:8083
Flink UI:       http://localhost:8082
```

## API Endpoints

```text
GET    /health
GET    /metrics
POST   /api/v1/transactions
GET    /api/v1/transactions
GET    /api/v1/transactions/{transaction_id}
GET    /api/v1/risk-decisions
GET    /api/v1/cases
GET    /api/v1/cases/{case_id}
PATCH  /api/v1/cases/{case_id}
GET    /api/v1/dashboard/summary
POST   /api/v1/admin/replay/{transaction_id}
```

## Sample Transaction

```json
{
  "external_id": "txn-demo-1001",
  "account_id": "acct-100",
  "amount": 7250.00,
  "currency": "USD",
  "merchant_id": "merchant-electronics-1",
  "merchant_category": "electronics",
  "country": "US",
  "device_id": "device-new-77",
  "ip_country": "RU",
  "channel": "web",
  "event_time": "2026-06-09T16:20:00Z"
}
```

## Repository Structure

```text
app/                         FastAPI quick-start API and domain logic
workers/                     Kafka consumer workers for full streaming mode
flink/sql/                   Flink SQL streaming job
infra/                       Docker, CDC, schema, monitoring, dashboard assets
docs/                        Architecture, contracts, runbooks, ADRs, SLOs
scripts/                     Seed, bootstrap, CDC registration, smoke test
samples/                     Example payloads
tests/                       Unit and API tests
.github/workflows/           CI pipeline
```

## Important Notes

- The quick-start path is intentionally self-contained and tested without Kafka.
- The Docker Compose stack is designed as a local integration environment, not a production cluster.
- Replace demo configuration, credentials, and network settings before any real deployment.
- The risk rules are examples for engineering demonstration and must not be used as real financial controls without validation, governance, and model-risk review.

## Detailed Documentation

See [`docs/README.md`](./docs/README.md).
