# CDC Design

The Debezium connector in `infra/debezium/postgres-connector.json` monitors `public.transactions`.

## Why CDC

CDC decouples downstream processing from synchronous database writes. A committed database change becomes a Kafka event without requiring every writer to call every downstream system.

## Operational Steps

1. Start PostgreSQL with logical WAL enabled.
2. Start Kafka and Kafka Connect.
3. Submit the connector registration request.
4. Verify connector state through Kafka Connect REST.
5. Insert a transaction and inspect the generated topic.

## Caveat

Production teams should review replication slots, WAL retention, snapshot behavior, topic naming, access control, and connector offset storage before deployment.
