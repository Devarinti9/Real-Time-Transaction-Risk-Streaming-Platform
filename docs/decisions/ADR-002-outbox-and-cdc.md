# ADR-002: Use Outbox Records and CDC Artifacts

## Status
Accepted

## Decision
Persist outbox events alongside accepted transactions and include Debezium connector configuration.

## Rationale
A database commit and an asynchronous publish should not rely on a fragile dual-write pattern.

## Consequence
Operations must monitor connector offsets, replication slots, WAL retention, and unpublished outbox records.
