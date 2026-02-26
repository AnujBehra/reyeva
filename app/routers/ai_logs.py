"""API routes for viewing AI interaction logs."""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.ai_log import AILog

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["AI Logs"])


class AILogResponse(BaseModel):
    id: int
    module: str
    prompt: str
    response: str
    model: Optional[str] = None
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    latency_ms: Optional[float] = None
    created_at: datetime
    model_config = {"from_attributes": True}


@router.get("/ai-logs", response_model=list[AILogResponse])
def api_list_ai_logs(
    module: Optional[str] = Query(None, description="Filter by module (category, proposal)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List AI interaction logs with optional module filter."""
    query = db.query(AILog)
    if module:
        query = query.filter(AILog.module == module)
    logs = query.order_by(AILog.created_at.desc()).offset(skip).limit(limit).all()
    return [AILogResponse.model_validate(log) for log in logs]
