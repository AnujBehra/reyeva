"""Pydantic schemas for WhatsApp bot endpoints (Module 4 – outlined)."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class WhatsAppMessageRequest(BaseModel):
    """Incoming WhatsApp message."""
    session_id: str = Field(..., min_length=1)
    user_phone: Optional[str] = None
    message: str = Field(..., min_length=1)


class WhatsAppMessageResponse(BaseModel):
    session_id: str
    ai_response: str
    detected_intent: Optional[str] = None
    escalated: bool = False


class ConversationLogResponse(BaseModel):
    id: int
    session_id: str
    user_phone: Optional[str] = None
    user_message: str
    ai_response: str
    detected_intent: Optional[str] = None
    escalated: bool
    created_at: datetime
    model_config = {"from_attributes": True}
