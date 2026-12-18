CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS client_profiles (
    user_id TEXT PRIMARY KEY,
    background_summary TEXT NOT NULL DEFAULT '',
    confirmed_facts JSONB NOT NULL DEFAULT '{}'::jsonb,
    pending_conflicts JSONB NOT NULL DEFAULT '[]'::jsonb,
    unknown_gaps JSONB NOT NULL DEFAULT '[]'::jsonb,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
