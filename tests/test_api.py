"""Tests for API endpoints."""

from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Import all models FIRST so Base.metadata has all tables
from app.models.product import Category, Product, SustainabilityFilter, Tag  # noqa: F401
from app.models.proposal import Proposal, ProposalItem  # noqa: F401
from app.models.ai_log import AILog  # noqa: F401
from app.models.impact import ImpactReport  # noqa: F401
from app.models.conversation import ConversationLog  # noqa: F401

from app.database import Base, get_db

# --- Test DB setup (use StaticPool to share a single in-memory DB across connections) ---
test_engine = create_engine(
    "sqlite:///:memory:",
    echo=False,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSession = sessionmaker(bind=test_engine)

# Create all tables on the test engine
Base.metadata.create_all(bind=test_engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


# Patch database.init_db to use our test engine
import app.database as _db_module

def _test_init_db():
    Base.metadata.create_all(bind=test_engine)

_db_module.init_db = _test_init_db

from app.main import app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


# --- Tests ---


class TestHealthAndRoot:
    def test_health(self):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_root(self):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "modules" in data
        assert "module_1" in data["modules"]
        assert "module_2" in data["modules"]


class TestCategoriesEndpoints:
    def test_list_categories(self):
        response = client.get("/api/v1/categories")
        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0

    @patch("app.services.category_service.chat_completion_json")
    def test_categorize_product(self, mock_ai):
        mock_ai.return_value = {
            "parsed_content": {
                "primary_category": "Personal Care",
                "sub_category": "Oral Hygiene",
                "seo_tags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
                "sustainability_filters": ["plastic-free"],
            },
            "raw_content": "{}",
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "model": "gpt-4o-mini",
            "latency_ms": 100,
        }

        response = client.post(
            "/api/v1/products/categorize",
            json={
                "name": "Bamboo Toothbrush",
                "description": "Eco-friendly bamboo toothbrush with charcoal bristles.",
                "price": 12.99,
                "material": "bamboo",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["product"]["name"] == "Bamboo Toothbrush"
        assert data["ai_output"]["primary_category"] == "Personal Care"

    def test_categorize_validation_error(self):
        response = client.post(
            "/api/v1/products/categorize",
            json={"name": "X", "description": "short"},
        )
        assert response.status_code == 422


class TestProposalEndpoints:
    @patch("app.services.proposal_service.chat_completion_json")
    def test_generate_proposal(self, mock_ai):
        mock_ai.return_value = {
            "parsed_content": {
                "suggested_product_mix": [
                    {
                        "product_name": "Eco Product",
                        "category": "Home & Kitchen",
                        "quantity": 10,
                        "unit_price": 25.00,
                        "total_price": 250.00,
                        "sustainability_tags": ["recycled"],
                        "rationale": "Good for the environment.",
                    }
                ],
                "budget_allocation": {"Home & Kitchen": 250.00},
                "estimated_total_cost": 350.00,
                "cost_breakdown": {
                    "products_total": 250.00,
                    "estimated_shipping": 50.00,
                    "estimated_packaging": 25.00,
                    "contingency": 25.00,
                },
                "impact_positioning_summary": "Great sustainability impact.",
            },
            "raw_content": "{}",
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "model": "gpt-4o-mini",
            "latency_ms": 100,
        }

        response = client.post(
            "/api/v1/proposals/generate",
            json={
                "buyer_name": "Test Buyer",
                "buyer_industry": "Hospitality",
                "budget_limit": 5000.00,
                "sustainability_goals": ["reduce plastic"],
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["proposal"]["buyer_name"] == "Test Buyer"
        assert data["ai_output"]["estimated_total_cost"] <= 5000.00

    def test_generate_proposal_validation_error(self):
        response = client.post(
            "/api/v1/proposals/generate",
            json={"buyer_name": "X"},
        )
        assert response.status_code == 422


class TestOutlinedModules:
    def test_impact_report_returns_501(self):
        response = client.post("/api/v1/orders/1/impact-report")
        assert response.status_code == 501

    def test_whatsapp_returns_501(self):
        response = client.post("/api/v1/whatsapp/webhook")
        assert response.status_code == 501


class TestAILogs:
    def test_list_ai_logs(self):
        response = client.get("/api/v1/ai-logs")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
