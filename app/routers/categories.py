"""API routes for AI Auto-Category & Tag Generator (Module 1)."""

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.product import (
    CategorizationResponse,
    CategoryResponse,
    ProductCategorizationRequest,
    ProductResponse,
)
from app.services.category_service import (
    categorize_product,
    get_all_categories,
    get_product_by_id,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["Products & Categories"])


@router.post("/products/categorize", response_model=CategorizationResponse)
def api_categorize_product(
    request: ProductCategorizationRequest,
    db: Session = Depends(get_db),
):
    """
    Auto-categorize a product using AI.

    Assigns primary category, sub-category, SEO tags, and sustainability filters.
    Stores the product with all metadata in the database.
    """
    try:
        result = categorize_product(
            db,
            name=request.name,
            description=request.description,
            price=request.price,
            weight_kg=request.weight_kg,
            material=request.material,
        )
        return CategorizationResponse(
            product=ProductResponse.model_validate(result["product"]),
            ai_output=result["ai_output"],
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error("Categorization failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"AI categorization failed: {str(e)}")


@router.get("/products/{product_id}", response_model=ProductResponse)
def api_get_product(product_id: int, db: Session = Depends(get_db)):
    """Get a product by ID with all categories, tags, and sustainability filters."""
    product = get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductResponse.model_validate(product)


@router.get("/categories", response_model=list[CategoryResponse])
def api_list_categories(db: Session = Depends(get_db)):
    """List all predefined product categories."""
    categories = get_all_categories(db)
    return [CategoryResponse.model_validate(c) for c in categories]
