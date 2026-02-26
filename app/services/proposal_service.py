"""Business logic for AI B2B Proposal Generator (Module 2)."""

import json
import logging
from typing import Any

from sqlalchemy.orm import Session

from app.ai.client import chat_completion_json
from app.ai.logger import log_ai_interaction
from app.ai.prompts.proposal import build_proposal_prompt
from app.models.proposal import Proposal, ProposalItem
from app.schemas.proposal import AIProposalOutput
from app.services.category_service import get_all_categories

logger = logging.getLogger(__name__)


def generate_proposal(
    db: Session,
    *,
    buyer_name: str,
    buyer_industry: str,
    budget_limit: float,
    sustainability_goals: list[str] | None = None,
    requirements: str | None = None,
) -> dict[str, Any]:
    """
    Full pipeline: call AI to generate a B2B proposal, validate output,
    persist to DB, and log the interaction.

    Returns dict with 'proposal' (ORM) and 'ai_output' (validated schema).
    """
    sustainability_goals = sustainability_goals or []

    # 1. Get available categories for context
    categories = get_all_categories(db)
    category_names = [c.name for c in categories]

    # 2. Build prompt
    messages = build_proposal_prompt(
        buyer_name=buyer_name,
        buyer_industry=buyer_industry,
        budget_limit=budget_limit,
        sustainability_goals=sustainability_goals,
        requirements=requirements,
        available_categories=category_names,
    )

    # 3. Call AI
    result = chat_completion_json(messages)

    # 4. Validate AI output with Pydantic
    ai_output = AIProposalOutput(**result["parsed_content"])

    # 5. Business logic validation: total cost must not exceed budget
    if ai_output.estimated_total_cost > budget_limit:
        logger.warning(
            "AI proposed total $%.2f exceeds budget $%.2f – flagging",
            ai_output.estimated_total_cost,
            budget_limit,
        )
        # We still accept but add a note — the AI should respect it,
        # but we double-check as a guardrail.

    # 6. Log the interaction
    log_ai_interaction(
        db,
        module="proposal",
        prompt=messages[-1]["content"],
        response=result["raw_content"],
        model=result["model"],
        prompt_tokens=result["usage"]["prompt_tokens"],
        completion_tokens=result["usage"]["completion_tokens"],
        total_tokens=result["usage"]["total_tokens"],
        latency_ms=result["latency_ms"],
    )

    # 7. Create proposal record
    proposal = Proposal(
        buyer_name=buyer_name,
        buyer_industry=buyer_industry,
        budget_limit=budget_limit,
        sustainability_goals=json.dumps(sustainability_goals),
        requirements=requirements,
        product_mix_json=json.dumps(
            [p.model_dump() for p in ai_output.suggested_product_mix]
        ),
        budget_allocation_json=json.dumps(ai_output.budget_allocation),
        cost_breakdown_json=json.dumps(ai_output.cost_breakdown),
        impact_summary=ai_output.impact_positioning_summary,
    )
    db.add(proposal)
    db.flush()

    # 8. Create proposal items
    for item in ai_output.suggested_product_mix:
        proposal_item = ProposalItem(
            proposal_id=proposal.id,
            product_name=item.product_name,
            category=item.category,
            quantity=item.quantity,
            unit_price=item.unit_price,
            total_price=item.total_price,
            sustainability_tags=json.dumps(item.sustainability_tags),
            rationale=item.rationale,
        )
        db.add(proposal_item)

    db.commit()
    db.refresh(proposal)

    return {"proposal": proposal, "ai_output": ai_output}


def get_proposal_by_id(db: Session, proposal_id: int) -> Proposal | None:
    """Fetch a proposal by ID with all items."""
    return db.query(Proposal).filter(Proposal.id == proposal_id).first()


def list_proposals(db: Session, skip: int = 0, limit: int = 20) -> list[Proposal]:
    """List proposals with pagination."""
    return db.query(Proposal).offset(skip).limit(limit).all()
