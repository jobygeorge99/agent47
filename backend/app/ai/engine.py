"""
AI Engine for Phi-3 Mini integration
"""

import asyncio
import json
from typing import List, Dict, Any, Optional
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import chromadb
from chromadb.config import Settings
import structlog

from app.core.config import settings
from app.core.logging import LoggerMixin

logger = structlog.get_logger(__name__)

class AIEngine(LoggerMixin):
    """AI Engine for Phi-3 Mini integration"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.vector_db = None
        self.device = settings.AI_DEVICE
        self.max_length = settings.AI_MAX_LENGTH
        self.temperature = settings.AI_TEMPERATURE
        self.is_initialized = False
        
    async def initialize(self):
        """Initialize the AI model and vector database"""
        try:
            self.logger.info("Initializing AI Engine")
            
            # Initialize Phi-3 Mini model
            model_name = settings.AI_MODEL_NAME
            self.logger.info(f"Loading model: {model_name}")
            
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None,
                trust_remote_code=True
            )
            
            if self.device == "cpu":
                self.model = self.model.to("cpu")
            
            # Initialize vector database
            self.vector_db = chromadb.PersistentClient(
                path=settings.VECTOR_DB_PATH,
                settings=Settings(anonymized_telemetry=False)
            )
            
            # Get or create collection
            try:
                self.collection = self.vector_db.get_collection(settings.VECTOR_DB_COLLECTION)
            except:
                self.collection = self.vector_db.create_collection(
                    name=settings.VECTOR_DB_COLLECTION,
                    metadata={"hnsw:space": "cosine"}
                )
            
            self.is_initialized = True
            self.logger.info("AI Engine initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize AI Engine: {e}")
            raise
    
    def is_available(self) -> bool:
        """Check if AI engine is available"""
        return self.is_initialized and self.model is not None
    
    async def generate_response(
        self, 
        user_message: str, 
        context: List[str] = None,
        conversation_history: List[Dict[str, str]] = None,
        company_context: str = None,
        user_role: str = "user",
        platform: str = "web"
    ) -> str:
        """Generate AI response"""
        try:
            if not self.is_available():
                raise RuntimeError("AI Engine not initialized")
            
            # Build prompt
            prompt = self._build_prompt(
                user_message=user_message,
                context=context or [],
                conversation_history=conversation_history or [],
                company_context=company_context,
                user_role=user_role,
                platform=platform
            )
            
            # Generate response
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048)
            
            if self.device == "cuda":
                inputs = {k: v.to("cuda") for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_length=self.max_length,
                    temperature=self.temperature,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode response
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract only the generated part
            response = response[len(prompt):].strip()
            
            self.logger.info("AI response generated successfully")
            return response
            
        except Exception as e:
            self.logger.error(f"Failed to generate AI response: {e}")
            return "I apologize, but I'm experiencing technical difficulties. Please try again later."
    
    def _build_prompt(
        self,
        user_message: str,
        context: List[str],
        conversation_history: List[Dict[str, str]],
        company_context: str,
        user_role: str,
        platform: str
    ) -> str:
        """Build the prompt for AI generation"""
        
        # System prompt
        system_prompt = f"""You are an enterprise AI assistant designed to help users with their queries based on company knowledge base. Your role is to:

1. Understand user queries and provide accurate responses
2. Use company knowledge base to provide relevant information
3. Create tickets when user issues cannot be resolved directly
4. Maintain professional and helpful communication
5. Respect company policies and procedures

IMPORTANT GUIDELINES:
- Always be helpful and professional
- If you don't know something, say so and offer to create a ticket
- Use company knowledge when available
- Be concise but thorough
- Maintain context throughout the conversation
- Never share sensitive information
- Always verify information before providing it

Company Context: {company_context or 'General enterprise context'}
User Role: {user_role}
Platform: {platform}"""

        # Context information
        context_text = ""
        if context:
            context_text = "\n\nRelevant Company Knowledge:\n" + "\n".join(context)
        
        # Conversation history
        history_text = ""
        if conversation_history:
            history_text = "\n\nConversation History:\n"
            for msg in conversation_history[-5:]:  # Last 5 messages
                history_text += f"{msg['role']}: {msg['content']}\n"
        
        # Build final prompt
        prompt = f"{system_prompt}{context_text}{history_text}\n\nUser: {user_message}\n\nAssistant:"
        
        return prompt
    
    async def get_relevant_context(self, user_message: str, company_id: str) -> List[str]:
        """Get relevant context from vector database"""
        try:
            if not self.collection:
                return []
            
            # Search for relevant documents
            results = self.collection.query(
                query_texts=[user_message],
                n_results=5,
                where={"company_id": company_id}
            )
            
            if results and results['documents']:
                return results['documents'][0]
            
            return []
            
        except Exception as e:
            self.logger.error(f"Failed to get relevant context: {e}")
            return []
    
    async def add_to_knowledge_base(
        self, 
        content: str, 
        metadata: Dict[str, Any],
        company_id: str
    ) -> str:
        """Add content to knowledge base"""
        try:
            if not self.collection:
                raise RuntimeError("Vector database not initialized")
            
            # Generate embedding ID
            embedding_id = f"doc_{company_id}_{metadata.get('id', 'unknown')}"
            
            # Add to vector database
            self.collection.add(
                documents=[content],
                metadatas=[metadata],
                ids=[embedding_id]
            )
            
            self.logger.info(f"Added document to knowledge base: {embedding_id}")
            return embedding_id
            
        except Exception as e:
            self.logger.error(f"Failed to add to knowledge base: {e}")
            raise
    
    async def create_ticket_prompt(self, user_query: str, conversation_history: List[Dict[str, str]]) -> Dict[str, Any]:
        """Generate ticket creation prompt"""
        try:
            prompt = f"""You need to create a ticket for the following user issue. Please extract the key information:

User Query: {user_query}
Conversation Context: {json.dumps(conversation_history)}

Please provide:
1. Ticket Title (clear and descriptive)
2. Priority Level (low/medium/high/critical)
3. Category (technical/support/access/other)
4. Description (detailed explanation of the issue)
5. Suggested Assignee (if applicable)

Format your response as JSON:
{{
  "title": "string",
  "priority": "string",
  "category": "string", 
  "description": "string",
  "assignee": "string (optional)"
}}"""

            # Generate response
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
            
            if self.device == "cuda":
                inputs = {k: v.to("cuda") for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_length=512,
                    temperature=0.3,  # Lower temperature for structured output
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            response = response[len(prompt):].strip()
            
            # Parse JSON response
            try:
                ticket_data = json.loads(response)
                return ticket_data
            except json.JSONDecodeError:
                self.logger.error("Failed to parse ticket JSON response")
                return {
                    "title": "Support Request",
                    "priority": "medium",
                    "category": "support",
                    "description": user_query,
                    "assignee": None
                }
                
        except Exception as e:
            self.logger.error(f"Failed to create ticket prompt: {e}")
            return {
                "title": "Support Request",
                "priority": "medium",
                "category": "support",
                "description": user_query,
                "assignee": None
            }

# Global AI engine instance
_ai_engine: Optional[AIEngine] = None

async def get_ai_engine() -> AIEngine:
    """Get AI engine instance"""
    global _ai_engine
    if _ai_engine is None:
        _ai_engine = AIEngine()
        await _ai_engine.initialize()
    return _ai_engine

async def init_ai_model():
    """Initialize AI model"""
    global _ai_engine
    _ai_engine = AIEngine()
    await _ai_engine.initialize()
    logger.info("AI model initialized successfully") 