"""Product, Category, and Tag ORM models."""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    Float,
)
from sqlalchemy.orm import relationship

from app.database import Base

# --- Association tables ---

product_tags = Table(
    "product_tags",
    Base.metadata,
    Column("product_id", Integer, ForeignKey("products.id"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
)

product_sustainability_filters = Table(
    "product_sustainability_filters",
    Base.metadata,
    Column("product_id", Integer, ForeignKey("products.id"), primary_key=True),
    Column("filter_id", Integer, ForeignKey("sustainability_filters.id"), primary_key=True),
)


# --- Models ---


class Category(Base):
    """Predefined product category."""

    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    parent_id = Column(Integer, ForeignKey("categories.id"), nullable=True)

    parent = relationship("Category", remote_side=[id], backref="subcategories")
    products = relationship("Product", back_populates="category")

    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name='{self.name}')>"


class Tag(Base):
    """SEO tag for a product."""

    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)

    products = relationship("Product", secondary=product_tags, back_populates="tags")

    def __repr__(self) -> str:
        return f"<Tag(id={self.id}, name='{self.name}')>"


class SustainabilityFilter(Base):
    """Sustainability filter (e.g., plastic-free, compostable)."""

    __tablename__ = "sustainability_filters"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)

    products = relationship(
        "Product",
        secondary=product_sustainability_filters,
        back_populates="sustainability_filters",
    )

    def __repr__(self) -> str:
        return f"<SustainabilityFilter(id={self.id}, name='{self.name}')>"


class Product(Base):
    """Product with AI-generated categories, tags, and sustainability info."""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    price = Column(Float, nullable=True)
    weight_kg = Column(Float, nullable=True)
    material = Column(String(255), nullable=True)

    # AI-assigned fields
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    sub_category = Column(String(255), nullable=True)

    category = relationship("Category", back_populates="products")
    tags = relationship("Tag", secondary=product_tags, back_populates="products")
    sustainability_filters = relationship(
        "SustainabilityFilter",
        secondary=product_sustainability_filters,
        back_populates="products",
    )

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self) -> str:
        return f"<Product(id={self.id}, name='{self.name}')>"
