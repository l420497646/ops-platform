#!/bin/bash
# PostgreSQL Initialization Script for TimescaleDB
# This script runs when the PostgreSQL container is first started

set -e
set -u

echo "Initializing PostgreSQL with TimescaleDB extension..."

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    -- Enable TimescaleDB extension
    CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

    -- Verify TimescaleDB is installed
    SELECT extname, extversion FROM pg_extension WHERE extname = 'timescaledb';

    -- Create custom types for the ops platform if they don't exist
    DO \$\$
    BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'alert_severity') THEN
            CREATE TYPE alert_severity AS ENUM ('critical', 'warning', 'info', 'unknown');
        END IF;

        IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'alert_status') THEN
            CREATE TYPE alert_status AS ENUM ('firing', 'pending', 'resolved', 'acknowledged');
        END IF;

        IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'alert_source') THEN
            CREATE TYPE alert_source AS ENUM ('prometheus', 'grafana', 'huawei_cloud');
        END IF;
    END
    \$\$;

    -- Create custom domains for validation
    CREATE DOMAIN severity_level AS alert_severity CHECK (VALUE IN ('critical', 'warning', 'info', 'unknown'));
    CREATE DOMAIN alert_status_type AS alert_status CHECK (VALUE IN ('firing', 'pending', 'resolved', 'acknowledged'));
    CREATE DOMAIN source_platform AS alert_source CHECK (VALUE IN ('prometheus', 'grafana', 'huawei_cloud'));

    -- Create hypertable for time-series alerts (will be used after alerts table is created)
    -- This is a placeholder - actual hypertable creation should be done by Django migrations

    -- Create indexes for better query performance
    CREATE INDEX IF NOT EXISTS idx_alerts_created_at ON alerts (created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts (severity);
    CREATE INDEX IF NOT EXISTS idx_alerts_status ON alerts (status);
    CREATE INDEX IF NOT EXISTS idx_alerts_source ON alerts (source);
    CREATE INDEX IF NOT EXISTS idx_alerts_fingerprint ON alerts (fingerprint);

    -- Create composite index for common query patterns
    CREATE INDEX IF NOT EXISTS idx_alerts_status_severity ON alerts (status, severity DESC, created_at DESC);

    -- Enable automatic data retention policies (optional - adjust as needed)
    -- SELECT add_retention_policy('alerts', INTERVAL '30 days');

    -- Enable compression for older data
    -- SELECT add_compression_policy('alerts', INTERVAL '7 days');

    echo "PostgreSQL initialization complete with TimescaleDB.";
EOSQL

echo "Done."
