# Flink Risk Job

`flink/sql/risk_velocity_job.sql` contains a sliding-window job.

## Behavior

- Read transactions from Kafka.
- Assign event-time watermarks.
- Build five-minute hopping windows every minute.
- Aggregate event count and amount by account.
- Publish a velocity signal when configured limits are crossed.

## Production Enhancements

- Use checkpoint storage outside the JobManager.
- Configure savepoints for controlled upgrades.
- Add late-event handling.
- Add state TTL.
- Monitor watermark delay, checkpoint duration, and backpressure.
