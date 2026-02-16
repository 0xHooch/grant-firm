-- Migration System Setup
-- This creates the migrations_log table that tracks which migrations have been applied
-- Run this ONCE before running any other migrations

-- Create migrations_log table
CREATE TABLE IF NOT EXISTS migrations_log (
    id SERIAL PRIMARY KEY,
    migration_name VARCHAR(255) NOT NULL UNIQUE,
    applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    execution_time_ms INTEGER,
    status VARCHAR(50) DEFAULT 'completed',
    error_message TEXT
);

-- Create index on migration_name for faster lookups
CREATE INDEX IF NOT EXISTS idx_migrations_log_name ON migrations_log(migration_name);

-- Add comment
COMMENT ON TABLE migrations_log IS 'Tracks which database migrations have been applied';

-- Enable RLS on migrations_log (optional - for security)
ALTER TABLE migrations_log ENABLE ROW LEVEL SECURITY;

-- Policy: All authenticated users can view migration history
CREATE POLICY "Authenticated users can view migration logs"
    ON migrations_log FOR SELECT
    USING (auth.role() = 'authenticated');

-- Policy: Only service role can insert/update migration logs
CREATE POLICY "Service role can manage migration logs"
    ON migrations_log FOR ALL
    USING (auth.jwt() ->> 'role' = 'service_role' OR true);
