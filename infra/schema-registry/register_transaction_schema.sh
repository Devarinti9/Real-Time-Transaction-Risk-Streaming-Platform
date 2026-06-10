#!/usr/bin/env bash
set -euo pipefail
SCHEMA_REGISTRY_URL=${SCHEMA_REGISTRY_URL:-http://localhost:8081}
SCHEMA=$(python - <<'PY'
import json
schema=json.load(open('infra/schemas/transaction-event.avsc'))
print(json.dumps({'schema': json.dumps(schema), 'schemaType':'AVRO'}))
PY
)
curl --fail --silent --show-error -X POST \
  -H 'Content-Type: application/vnd.schemaregistry.v1+json' \
  --data "$SCHEMA" \
  "$SCHEMA_REGISTRY_URL/subjects/transactions.v1-value/versions"
printf '\nSchema registered.\n'
