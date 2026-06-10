#!/usr/bin/env bash
set -euo pipefail
BASE_URL=${BASE_URL:-http://localhost:8000}
curl --fail "$BASE_URL/health"
printf '\n'
curl --fail -X POST "$BASE_URL/api/v1/transactions" -H 'Content-Type: application/json' --data @samples/review_transaction.json
printf '\n'
curl --fail "$BASE_URL/api/v1/dashboard/summary"
printf '\n'
