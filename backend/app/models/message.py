"""
Message model for chat messages
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from pydantic import BaseModel

from app.core.database import Base

class Message(Base):
    """Message model for chat messages"""
    __tablename__ = "messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False)
    content = Column(Text, nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant
    message_type = Column(String(50), default="text")  # text, image, file, system
    metadata = Column(Text, nullable=True)  # JSON metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    
    def __repr__(self):
        return f"<Message(id={self.id}, role={self.role}, type={self.message_type})>"

# Pydantic models for API
class MessageBase(BaseModel):
    """Base message model"""
    content: str
    role: str
    message_type: str = "text"

class MessageCreate(MessageBase):
    """Message creation model"""
    conversation_id: uuid.UUID

class MessageUpdate(BaseModel):
    """Message update model"""
    content: str | None = None
    message_type: str | None = None
    metadata: str | None = None

class MessageResponse(MessageBase):
    """Message response model"""
    id: uuid.UUID
    conversation_id: uuid.UUID
    metadata: str | None = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class ChatMessage(BaseModel):
    """Chat message for API"""
    content: str
    role: str
    timestamp: datetime
    
    class Config:
        from_attributes = True 