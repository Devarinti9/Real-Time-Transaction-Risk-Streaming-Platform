# Security and Threat Model

## Protected Assets

- transaction payloads
- account identifiers
- risk decisions
- analyst notes
- replay controls
- Kafka credentials
- database credentials

## Primary Threats

- duplicate events causing repeated side effects
- forged or malformed transaction payloads
- unauthorized replay requests
- leaked analyst notes
- CDC connector over-collection
- topic-level unauthorized access
- insecure demo credentials

## Recommended Controls

- authenticate clients with OAuth 2.0 or mTLS
- authorize analyst and admin endpoints separately
- encrypt Kafka and database traffic
- use short-lived secrets
- restrict Debezium table include lists
- mask sensitive data in logs
- maintain append-only audit history
- approve and rate-limit replay operations
- validate schema compatibility in CI
