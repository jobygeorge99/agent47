"""
Chat API endpoints for messaging and conversation management
"""

import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
import structlog

from app.core.database import get_db_session
from app.models.user import User
from app.models.conversation import Conversation, ConversationCreate, ConversationResponse
from app.models.message import Message, MessageCreate, MessageResponse, ChatMessage
from app.models.ticket import Ticket, TicketCreate, TicketCreateRequest
from app.ai.engine import get_ai_engine
from app.core.cache import cache_manager, session_manager
from app.api.v1.auth import get_current_user_dependency
from app.core.logging import log_async_function_call

logger = structlog.get_logger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

class SendMessageRequest(BaseModel):
    """Request model for sending a message"""
    content: str
    conversation_id: Optional[uuid.UUID] = None
    platform: str = "web"

class SendMessageResponse(BaseModel):
    """Response model for sending a message"""
    message_id: uuid.UUID
    content: str
    role: str
    conversation_id: uuid.UUID
    timestamp: str

class ConversationHistoryResponse(BaseModel):
    """Response model for conversation history"""
    conversation_id: uuid.UUID
    messages: List[ChatMessage]
    title: Optional[str] = None

@router.post("/send", response_model=SendMessageResponse)
@log_async_function_call
async def send_message(
    request: SendMessageRequest,
    current_user: User = Depends(get_current_user_dependency),
    db: AsyncSession = Depends(get_db_session)
):
    """Send a message and get AI response"""
    try:
        # Get or create conversation
        conversation = None
        if request.conversation_id:
            result = await db.execute(
                select(Conversation).where(Conversation.id == request.conversation_id)
            )
            conversation = result.scalar_one_or_none()
        
        if not conversation:
            # Create new conversation
            conversation = Conversation(
                user_id=current_user.id,
                session_id=str(uuid.uuid4()),
                platform=request.platform
            )
            db.add(conversation)
            await db.commit()
            await db.refresh(conversation)
        
        # Save user message
        user_message = Message(
            conversation_id=conversation.id,
            content=request.content,
            role="user",
            message_type="text"
        )
        db.add(user_message)
        await db.commit()
        await db.refresh(user_message)
        
        # Get conversation history for context
        result = await db.execute(
            select(Message).where(Message.conversation_id == conversation.id)
        )
        messages = result.scalars().all()
        
        # Convert to format expected by AI
        conversation_history = []
        for msg in messages[-10:]:  # Last 10 messages for context
            conversation_history.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # Get AI engine
        ai_engine = await get_ai_engine()
        
        # Get relevant context from knowledge base
        context = []
        if current_user.company_id:
            context = await ai_engine.get_relevant_context(
                user_message=request.content,
                company_id=str(current_user.company_id)
            )
        
        # Generate AI response
        ai_response = await ai_engine.generate_response(
            user_message=request.content,
            context=context,
            conversation_history=conversation_history,
            company_context=f"Company: {current_user.company.name if current_user.company else 'General'}",
            user_role=current_user.role,
            platform=request.platform
        )
        
        # Save AI response
        ai_message = Message(
            conversation_id=conversation.id,
            content=ai_response,
            role="assistant",
            message_type="text"
        )
        db.add(ai_message)
        await db.commit()
        await db.refresh(ai_message)
        
        # Cache conversation for quick access
        await cache_manager.set(
            f"conversation:{conversation.id}",
            {
                "id": str(conversation.id),
                "user_id": str(conversation.user_id),
                "platform": conversation.platform,
                "last_message": ai_response[:100]
            },
            ttl=3600
        )
        
        logger.info(f"Message sent successfully. Conversation: {conversation.id}")
        
        return SendMessageResponse(
            message_id=ai_message.id,
            content=ai_response,
            role="assistant",
            conversation_id=conversation.id,
            timestamp=ai_message.created_at.isoformat()
        )
        
    except Exception as e:
        await db.rollback()
        logger.error(f"Send message failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send message"
        )

@router.get("/history/{conversation_id}", response_model=ConversationHistoryResponse)
@log_async_function_call
async def get_conversation_history(
    conversation_id: uuid.UUID,
    current_user: User = Depends(get_current_user_dependency),
    db: AsyncSession = Depends(get_db_session)
):
    """Get conversation history"""
    try:
        # Verify conversation belongs to user
        result = await db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == current_user.id
            )
        )
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        
        # Get messages
        result = await db.execute(
            select(Message).where(Message.conversation_id == conversation_id)
        )
        messages = result.scalars().all()
        
        # Convert to response format
        chat_messages = []
        for msg in messages:
            chat_messages.append(ChatMessage(
                content=msg.content,
                role=msg.role,
                timestamp=msg.created_at
            ))
        
        return ConversationHistoryResponse(
            conversation_id=conversation.id,
            messages=chat_messages,
            title=conversation.title
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get conversation history failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get conversation history"
        )

@router.post("/create-ticket")
@log_async_function_call
async def create_ticket(
    request: TicketCreateRequest,
    conversation_id: uuid.UUID,
    current_user: User = Depends(get_current_user_dependency),
    db: AsyncSession = Depends(get_db_session)
):
    """Create a ticket from conversation"""
    try:
        # Verify conversation belongs to user
        result = await db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == current_user.id
            )
        )
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        
        # Get conversation history for context
        result = await db.execute(
            select(Message).where(Message.conversation_id == conversation_id)
        )
        messages = result.scalars().all()
        
        conversation_history = []
        for msg in messages:
            conversation_history.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # Create ticket
        ticket = Ticket(
            conversation_id=conversation.id,
            platform="jira",  # Default to Jira, can be made configurable
            title=request.title,
            description=request.description,
            priority=request.priority,
            assignee=request.assignee
        )
        
        db.add(ticket)
        await db.commit()
        await db.refresh(ticket)
        
        # TODO: Integrate with external ticket system (Jira, ServiceNow)
        # For now, just save to database
        
        logger.info(f"Ticket created successfully: {ticket.id}")
        
        return {
            "ticket_id": ticket.id,
            "title": ticket.title,
            "status": ticket.status,
            "external_id": ticket.external_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Create ticket failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create ticket"
        )

@router.get("/conversations", response_model=List[ConversationResponse])
@log_async_function_call
async def get_user_conversations(
    current_user: User = Depends(get_current_user_dependency),
    db: AsyncSession = Depends(get_db_session)
):
    """Get all conversations for current user"""
    try:
        result = await db.execute(
            select(Conversation).where(Conversation.user_id == current_user.id)
        )
        conversations = result.scalars().all()
        
        return [ConversationResponse.from_orm(conv) for conv in conversations]
        
    except Exception as e:
        logger.error(f"Get user conversations failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get conversations"
        )

@router.get("/suggestions")
@log_async_function_call
async def get_suggestions(
    current_user: User = Depends(get_current_user_dependency)
):
    """Get suggested questions based on user context"""
    try:
        # Get suggestions based on user role and company
        suggestions = [
            "How do I reset my password?",
            "I need access to the shared drive",
            "My computer is running slowly",
            "How do I submit a vacation request?",
            "I can't access the VPN"
        ]
        
        # Add role-specific suggestions
        if current_user.role == "admin":
            suggestions.extend([
                "How do I add a new user?",
                "I need to update system permissions",
                "How do I generate user reports?"
            ])
        
        return {"suggestions": suggestions}
        
    except Exception as e:
        logger.error(f"Get suggestions failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get suggestions"
        ) 