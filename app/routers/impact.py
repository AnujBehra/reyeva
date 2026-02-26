"""API routes for AI Impact Reporting (Module 3 – outlined)."""

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/v1", tags=["Impact Reports (Outlined)"])


@router.post("/orders/{order_id}/impact-report")
def api_generate_impact_report(order_id: int):
    """
    Generate an AI impact report for an order.

    **Module 3 – Architecture Outlined**

    This endpoint would:
    1. Fetch the order and its products from the database
    2. Calculate: plastic saved (kg), carbon avoided (kg), local sourcing score
    3. Call AI to generate a human-readable impact statement
    4. Store the ImpactReport and return it

    Estimation logic:
    - Plastic saved = weight × material_factor for each eco-product
    - Carbon avoided = (conventional_distance - actual_distance) × carbon_per_km × weight
    - Local sourcing = % of products from within 500km

    See README.md for full architecture details.
    """
    raise HTTPException(
        status_code=501,
        detail={
            "message": "Module 3 (Impact Reporting) is architecturally outlined but not fully implemented.",
            "architecture": {
                "model": "ImpactReport (order_id, plastic_saved_kg, carbon_avoided_kg, local_sourcing_score, human_readable_statement)",
                "service": "impact_service.py with estimation functions",
                "ai_prompt": "Generates human-readable statement from calculated metrics",
                "endpoint": f"POST /api/v1/orders/{order_id}/impact-report",
            },
        },
    )
