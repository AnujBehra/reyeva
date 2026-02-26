"""Pydantic schemas for B2B Proposal endpoints."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# --- Request schemas ---


class ProposalGenerateRequest(BaseModel):
    """Request to generate a B2B proposal."""

    buyer_name: str = Field(..., min_length=2, max_length=255)
    buyer_industry: str = Field(..., min_length=2, max_length=255, description="Buyer's industry sector")
    budget_limit: float = Field(..., gt=0, description="Maximum budget in USD")
    sustainability_goals: list[str] = Field(
        default=[],
        description="Buyer's sustainability goals (e.g., 'reduce plastic', 'carbon neutral')",
    )
    requirements: Optional[str] = Field(
        None,
        description="Additional requirements or notes from the buyer",
    )

    model_config = {"json_schema_extra": {
        "examples": [{
            "buyer_name": "GreenLeaf Hotels",
            "buyer_industry": "Hospitality",
            "budget_limit": 5000.00,
            "sustainability_goals": ["reduce single-use plastic", "support local artisans"],
            "requirements": "Looking for bathroom amenities and in-room sustainable products for 50 rooms.",
        }]
    }}


# --- AI Output schema ---


class AIProposalProduct(BaseModel):
    """Single product recommendation within a proposal."""

    product_name: str
    category: str
    quantity: int = Field(..., ge=1)
    unit_price: float = Field(..., ge=0)
    total_price: float = Field(..., ge=0)
    sustainability_tags: list[str] = []
    rationale: str = Field(..., description="Why this product was recommended")


class AIProposalOutput(BaseModel):
    """Structured output expected from the AI proposal generation call."""

    suggested_product_mix: list[AIProposalProduct] = Field(
        ..., description="Recommended sustainable product mix"
    )
    budget_allocation: dict[str, float] = Field(
        ..., description="Budget allocation by category (category -> amount)"
    )
    estimated_total_cost: float = Field(..., ge=0)
    cost_breakdown: dict[str, float] = Field(
        ..., description="Detailed cost breakdown"
    )
    impact_positioning_summary: str = Field(
        ..., description="Summary of sustainability impact for buyer positioning"
    )


# --- Response schemas ---


class ProposalItemResponse(BaseModel):
    id: int
    product_name: str
    category: Optional[str] = None
    quantity: int
    unit_price: float
    total_price: float
    sustainability_tags: Optional[str] = None
    rationale: Optional[str] = None
    model_config = {"from_attributes": True}


class ProposalResponse(BaseModel):
    id: int
    buyer_name: str
    buyer_industry: str
    budget_limit: float
    sustainability_goals: Optional[str] = None
    requirements: Optional[str] = None
    product_mix_json: Optional[str] = None
    budget_allocation_json: Optional[str] = None
    cost_breakdown_json: Optional[str] = None
    impact_summary: Optional[str] = None
    items: list[ProposalItemResponse] = []
    created_at: datetime
    model_config = {"from_attributes": True}


class ProposalGenerateResponse(BaseModel):
    """Full response after AI proposal generation."""

    proposal: ProposalResponse
    ai_output: AIProposalOutput
    message: str = "B2B proposal generated successfully"
