# Low-Level Design (LLD) - Enterprise AI Bot

## 1. Database Schema

### 1.1 Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'user',
    company_id UUID REFERENCES companies(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);
```

### 1.2 Companies Table
```sql
CREATE TABLE companies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    domain VARCHAR(255) UNIQUE,
    encryption_key VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 1.3 Conversations Table
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    session_id VARCHAR(255) NOT NULL,
    platform VARCHAR(50) NOT NULL, -- 'web', 'teams', 'widget'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 1.4 Messages Table
```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id),
    content TEXT NOT NULL,
    role VARCHAR(20) NOT NULL, -- 'user', 'assistant'
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 1.5 Knowledge Base Table
```sql
CREATE TABLE knowledge_base (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID REFERENCES companies(id),
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    file_type VARCHAR(50), -- 'pdf', 'text', 'jira', 'servicenow'
    file_path VARCHAR(500),
    embedding_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 1.6 Tickets Table
```sql
CREATE TABLE tickets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id),
    external_id VARCHAR(255),
    platform VARCHAR(50), -- 'jira', 'servicenow'
    status VARCHAR(50) DEFAULT 'open',
    priority VARCHAR(20) DEFAULT 'medium',
    title VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 2. API Endpoints

### 2.1 Authentication Endpoints
```python
# POST /api/auth/login
# POST /api/auth/logout
# POST /api/auth/refresh
# POST /api/auth/register
# GET /api/auth/me
```

### 2.2 Chat Endpoints
```python
# POST /api/chat/send
# GET /api/chat/history/{conversation_id}
# POST /api/chat/create-ticket
# GET /api/chat/suggestions
```

### 2.3 Admin Endpoints
```python
# POST /api/admin/knowledge/upload
# GET /api/admin/knowledge/list
# DELETE /api/admin/knowledge/{id}
# POST /api/admin/companies
# GET /api/admin/analytics
```

### 2.4 Teams Integration
```python
# POST /api/teams/messages
# GET /api/teams/auth
# POST /api/teams/webhook
```

## 3. AI Engine Implementation

### 3.1 Phi-3 Mini Integration
```python
class AIEngine:
    def __init__(self):
        self.model = AutoModelForCausalLM.from_pretrained("microsoft/Phi-3-mini-4k-instruct")
        self.tokenizer = AutoTokenizer.from_pretrained("microsoft/Phi-3-mini-4k-instruct")
        self.vector_db = ChromaDB()
    
    async def generate_response(self, user_message: str, context: List[str]) -> str:
        # Combine context and user message
        prompt = self.build_prompt(user_message, context)
        
        # Generate response
        inputs = self.tokenizer(prompt, return_tensors="pt")
        outputs = self.model.generate(**inputs, max_length=512)
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        return response
```

### 3.2 Context Management
```python
class ContextManager:
    def __init__(self):
        self.redis_client = redis.Redis()
    
    async def get_relevant_context(self, user_message: str, company_id: str) -> List[str]:
        # Get embeddings for user message
        user_embedding = self.get_embedding(user_message)
        
        # Search vector database
        results = self.vector_db.similarity_search(
            query_embedding=user_embedding,
            k=5,
            filter={"company_id": company_id}
        )
        
        return [result.content for result in results]
```

## 4. Security Implementation

### 4.1 Encryption Service
```python
class EncryptionService:
    def __init__(self, key: str):
        self.key = hashlib.sha256(key.encode()).digest()
    
    def encrypt(self, data: str) -> str:
        cipher = AES.new(self.key, AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(data.encode())
        return base64.b64encode(cipher.nonce + tag + ciphertext).decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        data = base64.b64decode(encrypted_data.encode())
        nonce = data[:12]
        tag = data[12:28]
        ciphertext = data[28:]
        
        cipher = AES.new(self.key, AES.MODE_GCM, nonce=nonce)
        plaintext = cipher.decrypt_and_verify(ciphertext, tag)
        return plaintext.decode()
```

### 4.2 JWT Authentication
```python
class JWTAuth:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
    
    def create_token(self, user_id: str, role: str) -> str:
        payload = {
            "user_id": user_id,
            "role": role,
            "exp": datetime.utcnow() + timedelta(hours=1)
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def verify_token(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")
```

## 5. File Processing

### 5.1 Document Parser
```python
class DocumentParser:
    def __init__(self):
        self.pdf_parser = PyPDF2.PdfReader
        self.text_extractor = TextExtractor()
    
    async def process_document(self, file_path: str, file_type: str) -> List[str]:
        if file_type == "pdf":
            return await self.parse_pdf(file_path)
        elif file_type == "text":
            return await self.parse_text(file_path)
        elif file_type == "jira":
            return await self.parse_jira(file_path)
        elif file_type == "servicenow":
            return await self.parse_servicenow(file_path)
    
    async def parse_pdf(self, file_path: str) -> List[str]:
        chunks = []
        with open(file_path, 'rb') as file:
            pdf = self.pdf_parser(file)
            for page in pdf.pages:
                text = page.extract_text()
                chunks.extend(self.chunk_text(text))
        return chunks
```

## 6. Frontend Components

### 6.1 Chat Interface
```typescript
interface ChatMessage {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
}

interface ChatProps {
  conversationId?: string;
  platform: 'web' | 'teams' | 'widget';
}

const ChatInterface: React.FC<ChatProps> = ({ conversationId, platform }) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const sendMessage = async (content: string) => {
    setIsLoading(true);
    try {
      const response = await api.post('/chat/send', {
        content,
        conversationId,
        platform
      });
      
      setMessages(prev => [...prev, 
        { id: Date.now().toString(), content, role: 'user', timestamp: new Date() },
        { id: response.data.id, content: response.data.content, role: 'assistant', timestamp: new Date() }
      ]);
    } catch (error) {
      console.error('Failed to send message:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="chat-container">
      <div className="messages">
        {messages.map(message => (
          <Message key={message.id} message={message} />
        ))}
      </div>
      <div className="input-area">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your message..."
          disabled={isLoading}
        />
        <button onClick={() => sendMessage(input)} disabled={isLoading}>
          Send
        </button>
      </div>
    </div>
  );
};
```

## 7. Configuration Management

### 7.1 Environment Variables
```bash
# Database
DATABASE_URL=postgresql://user:password@localhost/agent47
REDIS_URL=redis://localhost:6379

# Security
JWT_SECRET_KEY=your-secret-key
ENCRYPTION_KEY=your-encryption-key

# AI Model
AI_MODEL_PATH=/path/to/phi3-mini
AI_DEVICE=cpu  # or gpu

# External APIs
TEAMS_APP_ID=your-teams-app-id
TEAMS_APP_PASSWORD=your-teams-app-password
JIRA_BASE_URL=https://your-domain.atlassian.net
JIRA_API_TOKEN=your-jira-api-token
SERVICENOW_BASE_URL=https://your-instance.service-now.com
SERVICENOW_CLIENT_ID=your-servicenow-client-id
SERVICENOW_CLIENT_SECRET=your-servicenow-client-secret

# File Storage
FILE_STORAGE_PATH=/path/to/encrypted/storage
MAX_FILE_SIZE=10485760  # 10MB
```

## 8. Performance Optimization

### 8.1 Caching Strategy
```python
class CacheManager:
    def __init__(self):
        self.redis_client = redis.Redis()
    
    async def cache_conversation(self, conversation_id: str, messages: List[dict]):
        key = f"conversation:{conversation_id}"
        await self.redis_client.setex(key, 3600, json.dumps(messages))
    
    async def get_cached_conversation(self, conversation_id: str) -> Optional[List[dict]]:
        key = f"conversation:{conversation_id}"
        data = await self.redis_client.get(key)
        return json.loads(data) if data else None
```

### 8.2 Connection Pooling
```python
# Database connection pool
engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
    pool_recycle=3600
)

# Redis connection pool
redis_pool = redis.ConnectionPool(
    host='localhost',
    port=6379,
    db=0,
    max_connections=50
)
```

## 9. Error Handling

### 9.1 Global Exception Handler
```python
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )
```

### 9.2 Retry Logic
```python
class RetryManager:
    def __init__(self, max_retries: int = 3, delay: float = 1.0):
        self.max_retries = max_retries
        self.delay = delay
    
    async def execute_with_retry(self, func, *args, **kwargs):
        for attempt in range(self.max_retries):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise e
                await asyncio.sleep(self.delay * (2 ** attempt))
```

## 10. Monitoring and Logging

### 10.1 Structured Logging
```python
import structlog

logger = structlog.get_logger()

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)
```

### 10.2 Health Check Endpoints
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/health/detailed")
async def detailed_health_check():
    checks = {
        "database": await check_database_connection(),
        "redis": await check_redis_connection(),
        "ai_model": await check_ai_model_availability(),
        "vector_db": await check_vector_db_connection()
    }
    
    overall_status = "healthy" if all(checks.values()) else "unhealthy"
    
    return {
        "status": overall_status,
        "checks": checks,
        "timestamp": datetime.utcnow().isoformat()
    }
``` 