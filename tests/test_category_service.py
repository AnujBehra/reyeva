"""Tests for Category Service (Module 1) – business logic tests."""

import json
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.product import Category, Product, SustainabilityFilter, Tag
from app.schemas.product import AICategoryOutput
from app.services.category_service import (
    DEFAULT_CATEGORIES,
    categorize_product,
    get_all_categories,
    get_or_create_categories,
    get_product_by_id,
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


# --- Tests ---


class TestGetOrCreateCategories:
    def test_creates_default_categories(self, test_db):
        categories = get_or_create_categories(test_db)
        assert len(categories) == len(DEFAULT_CATEGORIES)
        names = {c.name for c in categories}
        for expected in DEFAULT_CATEGORIES:
            assert expected in names

    def test_idempotent(self, test_db):
        """Calling twice should not duplicate categories."""
        get_or_create_categories(test_db)
        categories = get_or_create_categories(test_db)
        assert len(categories) == len(DEFAULT_CATEGORIES)


class TestGetAllCategories:
    def test_returns_all(self, test_db):
        categories = get_all_categories(test_db)
        assert len(categories) == len(DEFAULT_CATEGORIES)


class TestCategorizeProduct:
    @patch("app.services.category_service.chat_completion_json")
    def test_categorize_success(self, mock_ai, test_db):
        """Test full categorization pipeline with mocked AI."""
        mock_ai.return_value = {
            "parsed_content": {
                "primary_category": "Personal Care",
                "sub_category": "Oral Hygiene",
                "seo_tags": [
                    "bamboo toothbrush",
                    "eco toothbrush",
                    "sustainable oral care",
                    "plastic free toothbrush",
                    "biodegradable toothbrush",
                ],
                "sustainability_filters": [
                    "plastic-free",
                    "biodegradable",
                    "vegan",
                ],
            },
            "raw_content": json.dumps({
                "primary_category": "Personal Care",
                "sub_category": "Oral Hygiene",
                "seo_tags": [
                    "bamboo toothbrush",
                    "eco toothbrush",
                    "sustainable oral care",
                    "plastic free toothbrush",
                    "biodegradable toothbrush",
                ],
                "sustainability_filters": [
                    "plastic-free",
                    "biodegradable",
                    "vegan",
                ],
            }),
            "usage": {
                "prompt_tokens": 200,
                "completion_tokens": 100,
                "total_tokens": 300,
            },
            "model": "gpt-4o-mini",
            "latency_ms": 850.5,
        }

        result = categorize_product(
            test_db,
            name="Bamboo Toothbrush Set",
            description="Pack of 4 biodegradable bamboo toothbrushes with charcoal bristles.",
            price=12.99,
            material="bamboo",
        )

        # Check product was created
        product = result["product"]
        assert product.id is not None
        assert product.name == "Bamboo Toothbrush Set"
        assert product.category.name == "Personal Care"
        assert product.sub_category == "Oral Hygiene"
        assert len(product.tags) == 5
        assert len(product.sustainability_filters) == 3

        # Check AI output validation
        ai_output = result["ai_output"]
        assert isinstance(ai_output, AICategoryOutput)
        assert ai_output.primary_category == "Personal Care"

    @patch("app.services.category_service.chat_completion_json")
    def test_categorize_creates_new_category_if_needed(self, mock_ai, test_db):
        """If AI returns a category not in the default list, it should be created."""
        mock_ai.return_value = {
            "parsed_content": {
                "primary_category": "New Eco Category",
                "sub_category": "Sub",
                "seo_tags": ["a", "b", "c", "d", "e"],
                "sustainability_filters": ["organic"],
            },
            "raw_content": "{}",
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "model": "gpt-4o-mini",
            "latency_ms": 100,
        }

        result = categorize_product(
            test_db,
            name="Test Product",
            description="A test product for category creation.",
        )

        assert result["product"].category.name == "New Eco Category"


class TestGetProductById:
    def test_returns_none_for_missing(self, test_db):
        assert get_product_by_id(test_db, 9999) is None

    @patch("app.services.category_service.chat_completion_json")
    def test_returns_product(self, mock_ai, test_db):
        mock_ai.return_value = {
            "parsed_content": {
                "primary_category": "Home & Kitchen",
                "sub_category": "Containers",
                "seo_tags": ["a", "b", "c", "d", "e"],
                "sustainability_filters": ["reusable"],
            },
            "raw_content": "{}",
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "model": "gpt-4o-mini",
            "latency_ms": 100,
        }

        result = categorize_product(
            test_db,
            name="Glass Container",
            description="Reusable glass food container with bamboo lid.",
        )

        fetched = get_product_by_id(test_db, result["product"].id)
        assert fetched is not None
        assert fetched.name == "Glass Container"
