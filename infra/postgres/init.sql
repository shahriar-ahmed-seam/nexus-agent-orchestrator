-- Initialised once on first container start. Adding the extension here means
-- Alembic migrations and application code can assume `vector` types exist.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
