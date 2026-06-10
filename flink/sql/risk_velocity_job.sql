-- Sliding-window velocity signal job for Apache Flink SQL.
-- Run in a Flink environment with the Kafka SQL connector installed.
CREATE TABLE transactions (
  external_id STRING,
  account_id STRING,
  amount DECIMAL(18,2),
  currency STRING,
  merchant_id STRING,
  merchant_category STRING,
  country STRING,
  device_id STRING,
  ip_country STRING,
  channel STRING,
  event_time TIMESTAMP(3),
  WATERMARK FOR event_time AS event_time - INTERVAL '10' SECOND
) WITH (
  'connector' = 'kafka',
  'topic' = 'transactions.v1',
  'properties.bootstrap.servers' = 'kafka:29092',
  'properties.group.id' = 'flink-risk-velocity-v1',
  'scan.startup.mode' = 'earliest-offset',
  'format' = 'json'
);

CREATE TABLE risk_velocity_signals (
  account_id STRING,
  window_start TIMESTAMP(3),
  window_end TIMESTAMP(3),
  transaction_count BIGINT,
  total_amount DECIMAL(18,2),
  signal STRING
) WITH (
  'connector' = 'kafka',
  'topic' = 'risk-velocity-signals.v1',
  'properties.bootstrap.servers' = 'kafka:29092',
  'format' = 'json'
);

INSERT INTO risk_velocity_signals
SELECT account_id, window_start, window_end, COUNT(*) AS transaction_count,
       SUM(amount) AS total_amount, 'VELOCITY_SPIKE' AS signal
FROM TABLE(
  HOP(TABLE transactions, DESCRIPTOR(event_time), INTERVAL '1' MINUTE, INTERVAL '5' MINUTE)
)
GROUP BY account_id, window_start, window_end
HAVING COUNT(*) > 4 OR SUM(amount) > 10000;
