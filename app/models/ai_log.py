"""AI interaction log ORM model."""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from app.database import Base


class AILog(Base):
    """Log of every AI (LLM) interaction for auditability."""

    __tablename__ = "ai_logs"

    id = Column(Integer, primary_key=True, index=True)
    module = Column(String(100), nullable=False, index=True)  # e.g. "category", "proposal"
    prompt = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    model = Column(String(100), nullable=True)
    prompt_tokens = Column(Integer, nullable=True)
    completion_tokens = Column(Integer, nullable=True)
    total_tokens = Column(Integer, nullable=True)
    latency_ms = Column(Float, nullable=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self) -> str:
        return f"<AILog(id={self.id}, module='{self.module}')>"
