"""Prompt + response logger – stores every AI interaction in the database."""

import logging

from sqlalchemy.orm import Session

from app.models.ai_log import AILog

logger = logging.getLogger(__name__)


def log_ai_interaction(
    db: Session,
    *,
    module: str,
    prompt: str,
    response: str,
    model: str | None = None,
    prompt_tokens: int | None = None,
    completion_tokens: int | None = None,
    total_tokens: int | None = None,
    latency_ms: float | None = None,
) -> AILog:
    """Persist an AI interaction log entry."""
    entry = AILog(
        module=module,
        prompt=prompt,
        response=response,
        model=model,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=total_tokens,
        latency_ms=latency_ms,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    logger.info(
        "AI log [%s] model=%s tokens=%s latency=%.1fms",
        module,
        model,
        total_tokens,
        latency_ms or 0,
    )
    return entry
