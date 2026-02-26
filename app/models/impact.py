"""Impact Report ORM model (architecture outline)."""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text

from app.database import Base


class ImpactReport(Base):
    """AI-generated impact report for an order (Module 3 – outlined)."""

    __tablename__ = "impact_reports"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, nullable=False, index=True)

    # Calculated metrics
    plastic_saved_kg = Column(Float, nullable=True)
    carbon_avoided_kg = Column(Float, nullable=True)
    local_sourcing_score = Column(Float, nullable=True)  # 0-100

    # AI-generated
    human_readable_statement = Column(Text, nullable=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self) -> str:
        return f"<ImpactReport(id={self.id}, order_id={self.order_id})>"
