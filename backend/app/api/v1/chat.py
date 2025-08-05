"""
Chat API endpoints for messaging and conversation management
"""

import uuid
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
import structlog

logger = structlog.get_logger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

class SendMessageRequest(BaseModel):
    """Request model for sending a message"""
    message: str
    session_id: Optional[str] = None

class SendMessageResponse(BaseModel):
    """Response model for sending a message"""
    response: str
    session_id: str

@router.post("/send", response_model=SendMessageResponse)
async def send_message(request: SendMessageRequest):
    """Send a message and get AI response"""
    try:
        # Generate session ID if not provided
        session_id = request.session_id or f"session_{uuid.uuid4()}"
        
        # Simple echo response for now
        response = f"I received your message: '{request.message}'. This is a test response from the backend."
        
        logger.info(f"Message received: {request.message[:50]}...")
        
        return SendMessageResponse(
            response=response,
            session_id=session_id
        )
        
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process message"
        )

@router.get("/health")
async def chat_health():
    """Health check for chat service"""
    return {"status": "healthy", "service": "chat"} 