"""Business logic for AI Impact Reporting Generator (Module 3 – outlined).

This module provides the architecture outline for impact reporting.
Full implementation would calculate metrics from order data and generate
human-readable impact statements via AI.
"""

import logging
from typing import Any

from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


# --- Estimation constants (would be configurable in production) ---

PLASTIC_EQUIVALENT_KG_PER_PRODUCT = 0.15  # avg plastic saved per eco-product
CARBON_KG_PER_KM = 0.00021  # CO2 per km for freight
AVG_CONVENTIONAL_DISTANCE_KM = 5000  # avg distance for conventional supply chain
LOCAL_RADIUS_KM = 500


def estimate_plastic_saved(order_products: list[dict]) -> float:
    """Estimate plastic saved by using sustainable alternatives.

    Logic: sum of (product weight * material_factor) for each eco-product.
    """
    total = 0.0
    for product in order_products:
        weight = product.get("weight_kg", 0.1)
        material = product.get("material", "").lower()
        # Higher savings for materials that directly replace plastic
        if material in ("bamboo", "glass", "metal", "cloth", "paper"):
            total += weight * 1.2
        else:
            total += weight * PLASTIC_EQUIVALENT_KG_PER_PRODUCT
    return round(total, 3)


def estimate_carbon_avoided(order_products: list[dict]) -> float:
    """Estimate carbon avoided using distance-based logic.

    Logic: (conventional_distance - actual_distance) * carbon_per_km * weight
    """
    total = 0.0
    for product in order_products:
        weight = product.get("weight_kg", 0.5)
        origin_distance_km = product.get("origin_distance_km", 1000)
        distance_saved = max(0, AVG_CONVENTIONAL_DISTANCE_KM - origin_distance_km)
        total += distance_saved * CARBON_KG_PER_KM * weight
    return round(total, 3)


def calculate_local_sourcing_score(order_products: list[dict]) -> float:
    """Percentage of products sourced within LOCAL_RADIUS_KM."""
    if not order_products:
        return 0.0
    local_count = sum(
        1 for p in order_products
        if p.get("origin_distance_km", 9999) <= LOCAL_RADIUS_KM
    )
    return round((local_count / len(order_products)) * 100, 1)


def generate_impact_report(db: Session, order_id: int) -> dict[str, Any]:
    """
    Architecture outline for generating an impact report.

    Full implementation would:
    1. Fetch order and its products from DB
    2. Calculate metrics using the estimation functions above
    3. Call AI to generate human-readable impact statement
    4. Store ImpactReport in database
    5. Return the report

    Raises NotImplementedError for now.
    """
    raise NotImplementedError(
        "Module 3 is architecturally outlined. "
        "See README.md for full architecture and estimation logic."
    )
