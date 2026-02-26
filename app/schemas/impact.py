"""Pydantic schemas for Impact Report endpoints (Module 3 – outlined)."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ImpactReportRequest(BaseModel):
    """Request to generate an impact report for an order."""
    order_id: int = Field(..., gt=0)


class ImpactReportResponse(BaseModel):
    id: int
    order_id: int
    plastic_saved_kg: Optional[float] = None
    carbon_avoided_kg: Optional[float] = None
    local_sourcing_score: Optional[float] = None
    human_readable_statement: Optional[str] = None
    created_at: datetime
    model_config = {"from_attributes": True}
