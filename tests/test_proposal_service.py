"""Tests for Proposal Service (Module 2) – business logic tests."""

import json
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.proposal import Proposal, ProposalItem
from app.schemas.proposal import AIProposalOutput
from app.services.proposal_service import (
    generate_proposal,
    get_proposal_by_id,
    list_proposals,
)

# --- Test fixtures ---


@pytest.fixture
def test_db():
    """Create a fresh in-memory SQLite database for each test."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine)
    session = TestSession()
    yield session
    session.close()


MOCK_AI_RESPONSE = {
    "parsed_content": {
        "suggested_product_mix": [
            {
                "product_name": "Bamboo Bathroom Amenity Set",
                "category": "Personal Care",
                "quantity": 50,
                "unit_price": 15.00,
                "total_price": 750.00,
                "sustainability_tags": ["plastic-free", "biodegradable"],
                "rationale": "Replaces single-use plastic amenities in guest bathrooms.",
            },
            {
                "product_name": "Organic Cotton Towels",
                "category": "Home & Kitchen",
                "quantity": 100,
                "unit_price": 22.00,
                "total_price": 2200.00,
                "sustainability_tags": ["organic", "fair-trade"],
                "rationale": "Durable, eco-friendly towels that reduce replacement frequency.",
            },
            {
                "product_name": "Refillable Soap Dispensers",
                "category": "Personal Care",
                "quantity": 50,
                "unit_price": 18.00,
                "total_price": 900.00,
                "sustainability_tags": ["reusable", "zero-waste"],
                "rationale": "Eliminates single-use soap bottles, reducing plastic waste.",
            },
        ],
        "budget_allocation": {
            "Personal Care": 1650.00,
            "Home & Kitchen": 2200.00,
        },
        "estimated_total_cost": 4350.00,
        "cost_breakdown": {
            "products_total": 3850.00,
            "estimated_shipping": 300.00,
            "estimated_packaging": 100.00,
            "contingency": 100.00,
        },
        "impact_positioning_summary": (
            "By transitioning to sustainable alternatives, GreenLeaf Hotels will "
            "eliminate approximately 2,500 single-use plastic items per month. "
            "This positions the brand as a leader in eco-hospitality."
        ),
    },
    "raw_content": "{}",
    "usage": {"prompt_tokens": 300, "completion_tokens": 250, "total_tokens": 550},
    "model": "gpt-4o-mini",
    "latency_ms": 1200.3,
}


# --- Tests ---


class TestGenerateProposal:
    @patch("app.services.proposal_service.chat_completion_json")
    def test_generate_success(self, mock_ai, test_db):
        """Test full proposal generation pipeline with mocked AI."""
        mock_ai.return_value = MOCK_AI_RESPONSE

        result = generate_proposal(
            test_db,
            buyer_name="GreenLeaf Hotels",
            buyer_industry="Hospitality",
            budget_limit=5000.00,
            sustainability_goals=["reduce single-use plastic"],
            requirements="Bathroom amenities for 50 rooms.",
        )

        proposal = result["proposal"]
        assert proposal.id is not None
        assert proposal.buyer_name == "GreenLeaf Hotels"
        assert proposal.budget_limit == 5000.00
        assert len(proposal.items) == 3
        assert proposal.impact_summary is not None

        ai_output = result["ai_output"]
        assert isinstance(ai_output, AIProposalOutput)
        assert ai_output.estimated_total_cost <= 5000.00
        assert len(ai_output.suggested_product_mix) == 3

    @patch("app.services.proposal_service.chat_completion_json")
    def test_proposal_items_created(self, mock_ai, test_db):
        """Check that ProposalItem records are created correctly."""
        mock_ai.return_value = MOCK_AI_RESPONSE

        result = generate_proposal(
            test_db,
            buyer_name="EcoRetail",
            buyer_industry="Retail",
            budget_limit=10000.00,
        )

        items = result["proposal"].items
        assert items[0].product_name == "Bamboo Bathroom Amenity Set"
        assert items[0].quantity == 50
        assert items[0].unit_price == 15.00
        assert items[0].total_price == 750.00

    @patch("app.services.proposal_service.chat_completion_json")
    def test_budget_allocation_stored(self, mock_ai, test_db):
        """Check that budget allocation JSON is stored."""
        mock_ai.return_value = MOCK_AI_RESPONSE

        result = generate_proposal(
            test_db,
            buyer_name="Test Corp",
            buyer_industry="Tech",
            budget_limit=5000.00,
        )

        proposal = result["proposal"]
        allocation = json.loads(proposal.budget_allocation_json)
        assert "Personal Care" in allocation
        assert "Home & Kitchen" in allocation


class TestGetProposalById:
    def test_returns_none_for_missing(self, test_db):
        assert get_proposal_by_id(test_db, 9999) is None

    @patch("app.services.proposal_service.chat_completion_json")
    def test_returns_proposal(self, mock_ai, test_db):
        mock_ai.return_value = MOCK_AI_RESPONSE

        result = generate_proposal(
            test_db,
            buyer_name="Fetch Test",
            buyer_industry="Retail",
            budget_limit=5000.00,
        )

        fetched = get_proposal_by_id(test_db, result["proposal"].id)
        assert fetched is not None
        assert fetched.buyer_name == "Fetch Test"


class TestListProposals:
    @patch("app.services.proposal_service.chat_completion_json")
    def test_list_returns_all(self, mock_ai, test_db):
        mock_ai.return_value = MOCK_AI_RESPONSE

        for name in ["A", "B", "C"]:
            generate_proposal(
                test_db,
                buyer_name=name,
                buyer_industry="Test",
                budget_limit=1000.00,
            )

        proposals = list_proposals(test_db)
        assert len(proposals) == 3
