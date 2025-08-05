"""
Main API router for v1 endpoints
"""

from fastapi import APIRouter

from app.api.v1 import auth, chat

api_router = APIRouter()

# Include all routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])

# Add more routers as they are created
# api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
# api_router.include_router(teams.router, prefix="/teams", tags=["teams"])
# api_router.include_router(knowledge.router, prefix="/knowledge", tags=["knowledge"]) 