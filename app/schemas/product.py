"""Pydantic schemas for Product / Category / Tag endpoints."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# --- Request schemas ---


class ProductCategorizationRequest(BaseModel):
    """Request to auto-categorize a product."""

    name: str = Field(..., min_length=2, max_length=255, description="Product name")
    description: str = Field(..., min_length=10, description="Product description")
    price: Optional[float] = Field(None, ge=0, description="Product price")
    weight_kg: Optional[float] = Field(None, ge=0, description="Weight in kg")
    material: Optional[str] = Field(None, max_length=255, description="Primary material")

    model_config = {"json_schema_extra": {
        "examples": [{
            "name": "Bamboo Toothbrush Set",
            "description": "Pack of 4 biodegradable bamboo toothbrushes with charcoal-infused BPA-free bristles. Eco-friendly packaging.",
            "price": 12.99,
            "weight_kg": 0.15,
            "material": "bamboo",
        }]
    }}


# --- AI Output schema ---


class AICategoryOutput(BaseModel):
    """Structured output expected from the AI categorization call."""

    primary_category: str = Field(..., description="Primary category from predefined list")
    sub_category: str = Field(..., description="Suggested sub-category")
    seo_tags: list[str] = Field(..., min_length=5, max_length=10, description="5-10 SEO tags")
    sustainability_filters: list[str] = Field(
        ..., description="Applicable sustainability filters"
    )


# --- Response schemas ---


class TagResponse(BaseModel):
    id: int
    name: str
    model_config = {"from_attributes": True}


class SustainabilityFilterResponse(BaseModel):
    id: int
    name: str
    model_config = {"from_attributes": True}


class CategoryResponse(BaseModel):
    id: int
    name: str
    parent_id: Optional[int] = None
    model_config = {"from_attributes": True}


class ProductResponse(BaseModel):
    id: int
    name: str
    description: str
    price: Optional[float] = None
    weight_kg: Optional[float] = None
    material: Optional[str] = None
    sub_category: Optional[str] = None
    category: Optional[CategoryResponse] = None
    tags: list[TagResponse] = []
    sustainability_filters: list[SustainabilityFilterResponse] = []
    created_at: datetime
    updated_at: Optional[datetime] = None
    model_config = {"from_attributes": True}


class CategorizationResponse(BaseModel):
    """Full response after AI categorization."""

    product: ProductResponse
    ai_output: AICategoryOutput
    message: str = "Product categorized successfully"
