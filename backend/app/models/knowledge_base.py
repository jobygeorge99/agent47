"""
KnowledgeBase model for document storage and vector embeddings
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from pydantic import BaseModel

from app.core.database import Base

class KnowledgeBase(Base):
    """KnowledgeBase model for document storage"""
    __tablename__ = "knowledge_base"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    file_type = Column(String(50), nullable=True)  # pdf, text, jira, servicenow
    file_path = Column(String(500), nullable=True)
    embedding_id = Column(String(255), nullable=True)  # Vector DB ID
    chunk_index = Column(String(50), nullable=True)  # For chunked documents
    metadata = Column(Text, nullable=True)  # JSON metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    company = relationship("Company", back_populates="knowledge_bases")
    
    def __repr__(self):
        return f"<KnowledgeBase(id={self.id}, title={self.title}, type={self.file_type})>"

# Pydantic models for API
class KnowledgeBaseBase(BaseModel):
    """Base knowledge base model"""
    title: str
    content: str
    file_type: str | None = None
    file_path: str | None = None
    chunk_index: str | None = None

class KnowledgeBaseCreate(KnowledgeBaseBase):
    """Knowledge base creation model"""
    company_id: uuid.UUID

class KnowledgeBaseUpdate(BaseModel):
    """Knowledge base update model"""
    title: str | None = None
    content: str | None = None
    file_type: str | None = None
    file_path: str | None = None
    embedding_id: str | None = None
    chunk_index: str | None = None
    metadata: str | None = None

class KnowledgeBaseResponse(KnowledgeBaseBase):
    """Knowledge base response model"""
    id: uuid.UUID
    company_id: uuid.UUID
    embedding_id: str | None = None
    metadata: str | None = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class DocumentUpload(BaseModel):
    """Document upload model"""
    title: str
    file_type: str
    content: str | None = None
    metadata: str | None = None 