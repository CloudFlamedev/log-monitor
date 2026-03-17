-- Table to store every parsed log entry
CREATE TABLE IF NOT EXISTS log_entries (
    id              SERIAL PRIMARY KEY,
    timestamp       TIMESTAMP NOT NULL,
    level           VARCHAR(10) NOT NULL,   -- INFO, WARN, ERROR
    service         VARCHAR(100) NOT NULL,
    message         TEXT NOT NULL,
    response_time   INTEGER,                -- ms, nullable
    created_at      TIMESTAMP DEFAULT NOW()
);

-- Table to store triggered alerts
CREATE TABLE IF NOT EXISTS incidents (
    id              SERIAL PRIMARY KEY,
    service         VARCHAR(100) NOT NULL,
    error_count     INTEGER NOT NULL,
    triggered_at    TIMESTAMP DEFAULT NOW(),
    summary         TEXT                    -- AI summary goes here later
);

-- Index for fast querying by level and service
CREATE INDEX IF NOT EXISTS idx_level   ON log_entries(level);
CREATE INDEX IF NOT EXISTS idx_service ON log_entries(service);
