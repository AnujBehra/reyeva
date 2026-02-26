"""Conversation log ORM model for WhatsApp bot (architecture outline)."""

from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

from app.database import Base


class ConversationLog(Base):
    """WhatsApp conversation log entry (Module 4 – outlined)."""

    __tablename__ = "conversation_logs"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), nullable=False, index=True)
    user_phone = Column(String(50), nullable=True)

    user_message = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    detected_intent = Column(String(100), nullable=True)  # order_status, return_policy, refund, general
    escalated = Column(Boolean, default=False)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self) -> str:
        return f"<ConversationLog(id={self.id}, session='{self.session_id}')>"
