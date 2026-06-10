# Capacity Planning Notes

## Inputs to Measure

- peak transactions per second
- average and p99 payload sizes
- acceptable replay window
- number of active accounts in velocity state
- maximum Kafka consumer lag
- Flink checkpoint duration and state size
- CDC WAL retention during connector outages

## Partition Strategy

Partition normalized transaction events by `account_id`. This preserves per-account event ordering for velocity rules while permitting horizontal scale across accounts.

## Scaling Guidance

- Increase Kafka partitions before scaling consumers beyond available partitions.
- Align Flink parallelism with partition count and state-backend capacity.
- Set Redis memory policy only after understanding state-loss implications.
- Track PostgreSQL write latency and outbox backlog independently.
- Load test the ingestion API and worker chain separately.

## Non-Goals

The repository does not publish synthetic throughput claims. Validate capacity using representative, non-sensitive test data in the target environment.
