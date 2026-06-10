# API Reference

## Submit transaction

`POST /api/v1/transactions`

Accepts a transaction payload and returns the stored transaction, explainable risk decision, and optional review case.

## List transactions

`GET /api/v1/transactions`

## Get transaction package

`GET /api/v1/transactions/{external_id}`

## List risk decisions

`GET /api/v1/risk-decisions`

## List cases

`GET /api/v1/cases`

## Update case

`PATCH /api/v1/cases/{case_id}`

## Dashboard summary

`GET /api/v1/dashboard/summary`

## Replay request

`POST /api/v1/admin/replay/{external_id}`

The quick-start endpoint records a replay request. A production implementation should require authorization and publish an audited replay command with bounded offsets.
