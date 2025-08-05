"""
Conversation model for chat sessions
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from pydantic import BaseModel

from app.core.database import Base

class Conversation(Base):
    """Conversation model for chat sessions"""
    __tablename__ = "conversations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    session_id = Column(String(255), nullable=False, index=True)
    platform = Column(String(50), nullable=False)  # web, teams, widget
    title = Column(String(255), nullable=True)
    status = Column(String(50), default="active")  # active, closed, archived
    metadata = Column(Text, nullable=True)  # JSON metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    tickets = relationship("Ticket", back_populates="conversation")
    
    def __repr__(self):
        return f"<Conversation(id={self.id}, user_id={self.user_id}, platform={self.platform})>"

# Pydantic models for API
class ConversationBase(BaseModel):
    """Base conversation model"""
    platform: str
    title: str | None = None
    status: str = "active"

class ConversationCreate(ConversationBase):
    """Conversation creation model"""
    user_id: uuid.UUID
    session_id: str

class ConversationUpdate(BaseModel):
    """Conversation update model"""
    title: str | None = None
    status: str | None = None
    metadata: str | None = None

class ConversationResponse(ConversationBase):
    """Conversation response model"""
    id: uuid.UUID
    user_id: uuid.UUID
    session_id: str
    metadata: str | None = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True 