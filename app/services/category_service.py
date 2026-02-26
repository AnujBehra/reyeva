"""Business logic for AI Auto-Category & Tag Generator (Module 1)."""

import logging
from typing import Any

from sqlalchemy.orm import Session

from app.ai.client import chat_completion_json
from app.ai.logger import log_ai_interaction
from app.ai.prompts.category import build_categorization_prompt
from app.models.product import Category, Product, SustainabilityFilter, Tag
from app.schemas.product import AICategoryOutput

logger = logging.getLogger(__name__)

# --- Predefined categories ---

DEFAULT_CATEGORIES = [
    "Personal Care",
    "Home & Kitchen",
    "Food & Beverages",
    "Clothing & Apparel",
    "Office & Stationery",
    "Packaging & Bags",
    "Cleaning & Laundry",
    "Garden & Outdoor",
    "Baby & Kids",
    "Pet Care",
    "Health & Wellness",
    "Travel & Accessories",
    "Electronics & Gadgets",
    "Beauty & Cosmetics",
    "Crafts & DIY",
]


def get_or_create_categories(db: Session) -> list[Category]:
    """Ensure all default categories exist; return the full list."""
    existing = {c.name for c in db.query(Category).all()}
    for name in DEFAULT_CATEGORIES:
        if name not in existing:
            db.add(Category(name=name))
    db.commit()
    return db.query(Category).all()


def get_all_categories(db: Session) -> list[Category]:
    """Return all categories from the database."""
    return get_or_create_categories(db)


def _get_or_create_tag(db: Session, name: str) -> Tag:
    """Get existing tag or create a new one."""
    tag = db.query(Tag).filter(Tag.name == name.lower().strip()).first()
    if not tag:
        tag = Tag(name=name.lower().strip())
        db.add(tag)
        db.flush()
    return tag


def _get_or_create_filter(db: Session, name: str) -> SustainabilityFilter:
    """Get existing sustainability filter or create a new one."""
    sf = db.query(SustainabilityFilter).filter(
        SustainabilityFilter.name == name.lower().strip()
    ).first()
    if not sf:
        sf = SustainabilityFilter(name=name.lower().strip())
        db.add(sf)
        db.flush()
    return sf


def categorize_product(
    db: Session,
    *,
    name: str,
    description: str,
    price: float | None = None,
    weight_kg: float | None = None,
    material: str | None = None,
) -> dict[str, Any]:
    """
    Full pipeline: call AI to categorize a product, validate output,
    persist to DB, and log the interaction.

    Returns dict with 'product' (ORM) and 'ai_output' (validated schema).
    """
    # 1. Ensure categories exist
    categories = get_or_create_categories(db)
    category_names = [c.name for c in categories]

    # 2. Build prompt
    messages = build_categorization_prompt(
        product_name=name,
        product_description=description,
        categories=category_names,
        material=material,
        price=price,
    )

    # 3. Call AI
    result = chat_completion_json(messages)

    # 4. Validate AI output with Pydantic
    ai_output = AICategoryOutput(**result["parsed_content"])

    # 5. Log the interaction
    log_ai_interaction(
        db,
        module="category",
        prompt=messages[-1]["content"],
        response=result["raw_content"],
        model=result["model"],
        prompt_tokens=result["usage"]["prompt_tokens"],
        completion_tokens=result["usage"]["completion_tokens"],
        total_tokens=result["usage"]["total_tokens"],
        latency_ms=result["latency_ms"],
    )

    # 6. Resolve category
    category = (
        db.query(Category)
        .filter(Category.name == ai_output.primary_category)
        .first()
    )
    if not category:
        # Fallback: create the category if AI returned a valid-sounding one
        category = Category(name=ai_output.primary_category)
        db.add(category)
        db.flush()

    # 7. Create product
    product = Product(
        name=name,
        description=description,
        price=price,
        weight_kg=weight_kg,
        material=material,
        category_id=category.id,
        sub_category=ai_output.sub_category,
    )
    db.add(product)
    db.flush()

    # 8. Attach tags
    for tag_name in ai_output.seo_tags:
        tag = _get_or_create_tag(db, tag_name)
        product.tags.append(tag)

    # 9. Attach sustainability filters
    for filter_name in ai_output.sustainability_filters:
        sf = _get_or_create_filter(db, filter_name)
        product.sustainability_filters.append(sf)

    db.commit()
    db.refresh(product)

    return {"product": product, "ai_output": ai_output}


def get_product_by_id(db: Session, product_id: int) -> Product | None:
    """Fetch a product by ID with all relationships."""
    return db.query(Product).filter(Product.id == product_id).first()
