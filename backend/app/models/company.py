"""
Company model for multi-tenant support
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from pydantic import BaseModel

from app.core.database import Base

class Company(Base):
    """Company model for multi-tenant support"""
    __tablename__ = "companies"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    domain = Column(String(255), unique=True, nullable=True)
    encryption_key = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    industry = Column(String(100), nullable=True)
    size = Column(String(50), nullable=True)  # small, medium, large
    settings = Column(Text, nullable=True)  # JSON settings
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    users = relationship("User", back_populates="company")
    knowledge_bases = relationship("KnowledgeBase", back_populates="company")
    
    def __repr__(self):
        return f"<Company(id={self.id}, name={self.name}, domain={self.domain})>"

# Pydantic models for API
class CompanyBase(BaseModel):
    """Base company model"""
    name: str
    domain: str | None = None
    description: str | None = None
    industry: str | None = None
    size: str | None = None

class CompanyCreate(CompanyBase):
    """Company creation model"""
    encryption_key: str

class CompanyUpdate(BaseModel):
    """Company update model"""
    name: str | None = None
    domain: str | None = None
    description: str | None = None
    industry: str | None = None
    size: str | None = None
    settings: str | None = None

class CompanyResponse(CompanyBase):
    """Company response model"""
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True 