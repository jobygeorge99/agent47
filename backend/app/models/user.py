"""
User model for authentication and user management
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from pydantic import BaseModel, EmailStr

from app.core.database import Base

class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="user")
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=True)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    department = Column(String(100), nullable=True)
    location = Column(String(100), nullable=True)
    timezone = Column(String(50), nullable=True, default="UTC")
    language = Column(String(10), nullable=True, default="en")
    technical_level = Column(String(20), nullable=True, default="intermediate")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    company = relationship("Company", back_populates="users")
    conversations = relationship("Conversation", back_populates="user")
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"

# Pydantic models for API
class UserBase(BaseModel):
    """Base user model"""
    email: EmailStr
    first_name: str | None = None
    last_name: str | None = None
    department: str | None = None
    location: str | None = None
    timezone: str = "UTC"
    language: str = "en"
    technical_level: str = "intermediate"
    role: str = "user"

class UserCreate(UserBase):
    """User creation model"""
    password: str

class UserUpdate(BaseModel):
    """User update model"""
    email: EmailStr | None = None
    first_name: str | None = None
    last_name: str | None = None
    department: str | None = None
    location: str | None = None
    timezone: str | None = None
    language: str | None = None
    technical_level: str | None = None
    role: str | None = None
    is_active: bool | None = None

class UserResponse(UserBase):
    """User response model"""
    id: uuid.UUID
    company_id: uuid.UUID | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    """User login model"""
    email: EmailStr
    password: str

class UserPasswordChange(BaseModel):
    """User password change model"""
    current_password: str
    new_password: str 