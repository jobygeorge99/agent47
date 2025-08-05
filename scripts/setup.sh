#!/bin/bash

# Enterprise AI Bot - Setup Script
echo "🚀 Setting up Enterprise AI Bot..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p backend/storage
mkdir -p backend/vector_db
mkdir -p backend/ai_models
mkdir -p nginx/ssl

# Create environment files
echo "⚙️ Creating environment files..."

# Backend .env
cat > backend/.env << EOF
# Database
DATABASE_URL=postgresql+asyncpg://agent47_user:agent47_password@localhost:5432/agent47
REDIS_URL=redis://localhost:6379

# Security
JWT_SECRET_KEY=your-super-secret-jwt-key-change-in-production
ENCRYPTION_KEY=your-super-secret-encryption-key-change-in-production

# AI Model
AI_MODEL_NAME=microsoft/Phi-3-mini-4k-instruct
AI_DEVICE=cpu

# File Storage
FILE_STORAGE_PATH=./storage
VECTOR_DB_PATH=./vector_db

# Development
DEBUG=true
LOG_LEVEL=INFO
EOF

# Frontend .env
cat > frontend/.env << EOF
REACT_APP_API_URL=http://localhost:8000
REACT_APP_VERSION=1.0.0
EOF

echo "✅ Environment files created"

# Install Python dependencies
echo "🐍 Installing Python dependencies..."
cd backend
pip install -r requirements.txt
cd ..

# Install Node.js dependencies
echo "📦 Installing Node.js dependencies..."
cd frontend
npm install
cd ..

echo "✅ Dependencies installed"

# Create database initialization script
echo "🗄️ Creating database initialization script..."
cat > scripts/init-db.sql << EOF
-- Initialize database for Enterprise AI Bot
CREATE DATABASE IF NOT EXISTS agent47;
\c agent47;

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create tables (these will be created by SQLAlchemy, but we can add any custom setup here)
EOF

echo "✅ Database initialization script created"

# Create Nginx configuration
echo "🌐 Creating Nginx configuration..."
mkdir -p nginx
cat > nginx/nginx.conf << EOF
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }

    upstream frontend {
        server frontend:3000;
    }

    server {
        listen 80;
        server_name localhost;

        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
            proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto \$scheme;
        }

        # Backend API
        location /api/ {
            proxy_pass http://backend;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
            proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto \$scheme;
        }

        # Health check
        location /health {
            proxy_pass http://backend/health;
        }
    }
}
EOF

echo "✅ Nginx configuration created"

# Make setup script executable
chmod +x scripts/setup.sh

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Start the application: docker-compose up -d"
echo "2. Access the frontend: http://localhost:3000"
echo "3. Access the backend API: http://localhost:8000"
echo "4. View API documentation: http://localhost:8000/docs"
echo ""
echo "🔧 Development commands:"
echo "- Start development: docker-compose up"
echo "- Stop services: docker-compose down"
echo "- View logs: docker-compose logs -f"
echo "- Rebuild: docker-compose up --build"
echo ""
echo "⚠️  Remember to change the default secrets in production!" 