-- Database initialization script for AI Agent Orchestration Platform

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create extensions for UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO orchestration;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO orchestration;
