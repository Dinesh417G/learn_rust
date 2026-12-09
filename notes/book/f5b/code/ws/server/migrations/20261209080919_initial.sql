-- 2.5.7: one table of readings. SQL is not the best store for time series (InfluxDB, or a time-series
-- extension of Postgres); good enough on our own PC.
CREATE TABLE IF NOT EXISTS timeseries
(
    id           INTEGER PRIMARY KEY AUTOINCREMENT, -- a synthetic key: it means nothing
    collector_id VARCHAR(255),                      -- the UUID, as text
    received     TIMESTAMP,                         -- Unix seconds
    total_memory UNSIGNED BIG INT,
    used_memory  UNSIGNED BIG INT,
    average_cpu  FLOAT
);
