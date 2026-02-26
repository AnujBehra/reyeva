"""API routes for AI B2B Proposal Generator (Module 2)."""

import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.proposal import (
    ProposalGenerateRequest,
    ProposalGenerateResponse,
    ProposalResponse,
)
from app.services.proposal_service import (
    generate_proposal,
    get_proposal_by_id,
    list_proposals,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["B2B Proposals"])


@router.post("/proposals/generate", response_model=ProposalGenerateResponse)
def api_generate_proposal(
    request: ProposalGenerateRequest,
    db: Session = Depends(get_db),
):
    """
    Generate a B2B sustainable product proposal using AI.

    Creates a tailored product mix, budget allocation, cost breakdown,
    and impact positioning summary based on buyer requirements.
    """
    try:
        result = generate_proposal(
            db,
            buyer_name=request.buyer_name,
            buyer_industry=request.buyer_industry,
            budget_limit=request.budget_limit,
            sustainability_goals=request.sustainability_goals,
            requirements=request.requirements,
        )
        return ProposalGenerateResponse(
            proposal=ProposalResponse.model_validate(result["proposal"]),
            ai_output=result["ai_output"],
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error("Proposal generation failed: %s", e, exc_info=True)
        raise HTTPException(
            status_code=500, detail=f"AI proposal generation failed: {str(e)}"
        )


@router.get("/proposals/{proposal_id}", response_model=ProposalResponse)
def api_get_proposal(proposal_id: int, db: Session = Depends(get_db)):
    """Get a proposal by ID with all items."""
    proposal = get_proposal_by_id(db, proposal_id)
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    return ProposalResponse.model_validate(proposal)


@router.get("/proposals", response_model=list[ProposalResponse])
def api_list_proposals(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List all proposals with pagination."""
    proposals = list_proposals(db, skip=skip, limit=limit)
    return [ProposalResponse.model_validate(p) for p in proposals]
