-- Initialize database for Enterprise AI Bot
CREATE DATABASE IF NOT EXISTS agent47;
\c agent47;

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create tables (these will be created by SQLAlchemy, but we can add any custom setup here)
