#!/usr/bin/env bash
set -euo pipefail
curl --fail --silent --show-error -X POST -H 'Content-Type: application/json' --data @infra/debezium/postgres-connector.json http://localhost:8083/connectors
printf '\nConnector registered.\n'
