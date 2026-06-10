# ADR-001: Provide Quick-Start and Full Streaming Modes

## Status
Accepted

## Decision
Provide an SQLite in-process demo mode and a Docker-based streaming integration mode.

## Rationale
Reviewers can execute the core logic quickly, while platform engineers can inspect realistic Kafka, CDC, Flink, and monitoring assets.

## Consequence
The quick-start mode is not a performance benchmark for the full distributed architecture.
