"""
Ticket model for issue tracking and external integrations
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from pydantic import BaseModel

from app.core.database import Base

class Ticket(Base):
    """Ticket model for issue tracking"""
    __tablename__ = "tickets"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False)
    external_id = Column(String(255), nullable=True)  # External system ID
    platform = Column(String(50), nullable=False)  # jira, servicenow
    status = Column(String(50), default="open")  # open, in_progress, resolved, closed
    priority = Column(String(20), default="medium")  # low, medium, high, critical
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    assignee = Column(String(255), nullable=True)
    reporter = Column(String(255), nullable=True)
    metadata = Column(Text, nullable=True)  # JSON metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    conversation = relationship("Conversation", back_populates="tickets")
    
    def __repr__(self):
        return f"<Ticket(id={self.id}, title={self.title}, platform={self.platform})>"

# Pydantic models for API
class TicketBase(BaseModel):
    """Base ticket model"""
    platform: str
    title: str
    description: str | None = None
    priority: str = "medium"
    assignee: str | None = None

class TicketCreate(TicketBase):
    """Ticket creation model"""
    conversation_id: uuid.UUID

class TicketUpdate(BaseModel):
    """Ticket update model"""
    title: str | None = None
    description: str | None = None
    status: str | None = None
    priority: str | None = None
    assignee: str | None = None
    metadata: str | None = None

class TicketResponse(TicketBase):
    """Ticket response model"""
    id: uuid.UUID
    conversation_id: uuid.UUID
    external_id: str | None = None
    status: str
    reporter: str | None = None
    metadata: str | None = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class TicketCreateRequest(BaseModel):
    """Ticket creation request from AI"""
    title: str
    priority: str
    category: str
    description: str
    assignee: str | None = None 