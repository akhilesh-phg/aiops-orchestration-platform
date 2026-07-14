-- Demo database — isolated from production aiops DB
CREATE USER aiops_demo WITH PASSWORD 'aiops_demo_password';
CREATE DATABASE aiops_demo OWNER aiops_demo;
GRANT ALL PRIVILEGES ON DATABASE aiops_demo TO aiops_demo;

-- Connect to demo DB and ensure extensions are available
\c aiops_demo
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
