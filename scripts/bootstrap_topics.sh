#!/usr/bin/env bash
set -euo pipefail
for topic in transactions.v1 risk-signals.v1 risk-velocity-signals.v1 cases.v1 transactions.dlq.v1; do
  docker compose exec kafka kafka-topics.sh --bootstrap-server kafka:29092 --create --if-not-exists --topic "$topic" --partitions 3 --replication-factor 1
done
