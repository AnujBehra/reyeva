"""B2B Proposal ORM models."""

import json
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Proposal(Base):
    """AI-generated B2B proposal."""

    __tablename__ = "proposals"

    id = Column(Integer, primary_key=True, index=True)

    # Buyer info
    buyer_name = Column(String(255), nullable=False)
    buyer_industry = Column(String(255), nullable=False)
    budget_limit = Column(Float, nullable=False)
    sustainability_goals = Column(Text, nullable=True)  # JSON list
    requirements = Column(Text, nullable=True)

    # AI-generated fields
    product_mix_json = Column(Text, nullable=True)  # JSON: list of product recommendations
    budget_allocation_json = Column(Text, nullable=True)  # JSON: allocation breakdown
    cost_breakdown_json = Column(Text, nullable=True)  # JSON: estimated costs
    impact_summary = Column(Text, nullable=True)  # Impact positioning summary

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    items = relationship("ProposalItem", back_populates="proposal", cascade="all, delete-orphan")

    @property
    def product_mix(self) -> list:
        return json.loads(self.product_mix_json) if self.product_mix_json else []

    @property
    def budget_allocation(self) -> dict:
        return json.loads(self.budget_allocation_json) if self.budget_allocation_json else {}

    @property
    def cost_breakdown(self) -> dict:
        return json.loads(self.cost_breakdown_json) if self.cost_breakdown_json else {}

    def __repr__(self) -> str:
        return f"<Proposal(id={self.id}, buyer='{self.buyer_name}')>"


class ProposalItem(Base):
    """Individual product recommendation within a proposal."""

    __tablename__ = "proposal_items"

    id = Column(Integer, primary_key=True, index=True)
    proposal_id = Column(Integer, ForeignKey("proposals.id"), nullable=False)

    product_name = Column(String(255), nullable=False)
    category = Column(String(255), nullable=True)
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    sustainability_tags = Column(Text, nullable=True)  # JSON list
    rationale = Column(Text, nullable=True)

    proposal = relationship("Proposal", back_populates="items")

    def __repr__(self) -> str:
        return f"<ProposalItem(id={self.id}, product='{self.product_name}')>"
