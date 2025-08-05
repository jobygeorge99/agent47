# Enterprise AI Bot - Agent47

A comprehensive enterprise-grade AI bot solution with local processing, multi-platform support, and enterprise security features.

## 🚀 Features

- **Multi-platform Access**: Web interface, Microsoft Teams integration, and embeddable widget
- **Local AI Processing**: Phi-3 Mini model running locally for privacy and security
- **Enterprise Security**: Full encryption at rest and in transit, JWT authentication
- **Knowledge Base Integration**: Support for PDF, text, Jira, and ServiceNow documents
- **Ticket Creation**: Automatic ticket creation via external APIs
- **Scalable Architecture**: Designed for 100 users/day with 20 interactions max
- **Real-time Chat**: Context-aware conversations with conversation history

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Frontend  │    │   Teams Bot     │    │   Widget        │
│   (React)       │    │   (Bot SDK)     │    │   (Iframe)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   API Gateway   │
                    │   (Nginx)       │
                    └─────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Backend API   │
                    │   (FastAPI)     │
                    └─────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   AI Engine     │    │   Knowledge     │    │   Ticket        │
│   (Phi-3 Mini)  │    │   Base          │    │   System        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Database      │
                    │   (PostgreSQL)  │
                    └─────────────────┘
```

## 🛠️ Tech Stack

### Backend
- **Python 3.11** with FastAPI
- **PostgreSQL** for primary data storage
- **Redis** for caching and sessions
- **ChromaDB** for vector embeddings
- **Phi-3 Mini** for local AI processing
- **JWT** for authentication
- **AES-256** for encryption

### Frontend
- **React 18** with TypeScript
- **Tailwind CSS** for styling
- **React Query** for state management
- **React Router** for navigation
- **Lucide React** for icons

### Infrastructure
- **Docker** and **Docker Compose**
- **Nginx** reverse proxy
- **Prometheus** for monitoring

## 📋 Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for development)
- Python 3.11+ (for development)
- 8GB+ RAM (for AI model)
- 20GB+ disk space

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd agent47
```

### 2. Run Setup Script
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### 3. Start the Application
```bash
docker-compose up -d
```

### 4. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### 5. Login with Demo Credentials
- **Email**: demo@example.com
- **Password**: password123

## 🔧 Development

### Local Development Setup

1. **Backend Development**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

2. **Frontend Development**
```bash
cd frontend
npm install
npm start
```

3. **Database Setup**
```bash
# Start PostgreSQL and Redis
docker-compose up postgres redis -d

# Run migrations (when implemented)
alembic upgrade head
```

### Environment Variables

Create `.env` files in the respective directories:

**Backend (.env)**
```bash
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/agent47
REDIS_URL=redis://localhost:6379
JWT_SECRET_KEY=your-secret-key
ENCRYPTION_KEY=your-encryption-key
AI_MODEL_NAME=microsoft/Phi-3-mini-4k-instruct
AI_DEVICE=cpu
DEBUG=true
```

**Frontend (.env)**
```bash
REACT_APP_API_URL=http://localhost:8000
```

## 📚 API Documentation

### Authentication Endpoints
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/me` - Get current user

### Chat Endpoints
- `POST /api/v1/chat/send` - Send message
- `GET /api/v1/chat/history/{id}` - Get conversation history
- `GET /api/v1/chat/conversations` - Get user conversations
- `POST /api/v1/chat/create-ticket` - Create ticket

### Admin Endpoints
- `GET /api/v1/admin/users` - Get all users
- `POST /api/v1/admin/knowledge/upload` - Upload document
- `GET /api/v1/admin/analytics` - Get analytics

## 🔒 Security Features

- **Data Encryption**: AES-256 encryption at rest
- **Transport Security**: TLS 1.3 for data in transit
- **Authentication**: JWT with refresh tokens
- **Authorization**: Role-based access control
- **Local AI Processing**: No data sent to external AI services
- **Rate Limiting**: API rate limiting and abuse prevention

## 📊 Performance

- **Target Load**: 100 users/day, 20 interactions max
- **Response Time**: < 2 seconds average
- **Uptime**: 99.9% availability
- **Scalability**: Horizontal scaling support

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

### Integration Tests
```bash
docker-compose -f docker-compose.test.yml up --build
```

## 📦 Deployment

### Production Deployment

1. **Update Environment Variables**
```bash
# Update secrets in docker-compose.yml
JWT_SECRET_KEY=your-production-secret
ENCRYPTION_KEY=your-production-encryption-key
```

2. **Build and Deploy**
```bash
docker-compose -f docker-compose.prod.yml up -d
```

3. **SSL Configuration**
```bash
# Add SSL certificates to nginx/ssl/
# Update nginx configuration
```

### Kubernetes Deployment

```bash
kubectl apply -f k8s/
```

## 🔍 Monitoring

### Health Checks
- `GET /health` - Basic health check
- `GET /health/detailed` - Detailed system health

### Metrics
- Prometheus metrics available at `/metrics`
- Application logs with structured logging
- Performance monitoring with custom metrics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)

## 🗺️ Roadmap

### Phase 1 (Current)
- ✅ Basic chat functionality
- ✅ Authentication system
- ✅ Local AI processing
- ✅ Knowledge base integration

### Phase 2 (Next)
- 🔄 Teams integration
- 🔄 Widget deployment
- 🔄 Advanced analytics
- 🔄 Multi-language support

### Phase 3 (Future)
- 📋 Voice integration
- 📋 Mobile applications
- 📋 Advanced AI features
- 📋 Enterprise integrations

---

**Built with ❤️ for enterprise AI solutions** 