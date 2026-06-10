#!/usr/bin/env bash
# Reference only: adapt principals and bootstrap configuration for your secured cluster.
set -euo pipefail
BOOTSTRAP=${BOOTSTRAP:-localhost:9092}
kafka-acls.sh --bootstrap-server "$BOOTSTRAP" --add --allow-principal User:risk-ingestion --operation Write --topic transactions.v1
kafka-acls.sh --bootstrap-server "$BOOTSTRAP" --add --allow-principal User:risk-engine --operation Read --topic transactions.v1 --group risk-engine-v1
kafka-acls.sh --bootstrap-server "$BOOTSTRAP" --add --allow-principal User:risk-engine --operation Write --topic risk-signals.v1
kafka-acls.sh --bootstrap-server "$BOOTSTRAP" --add --allow-principal User:case-management --operation Read --topic risk-signals.v1 --group case-management-v1
