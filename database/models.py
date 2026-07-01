"""
SQLAlchemy ORM models for the E-Commerce Product Intelligence Platform.

Models:
    - Product: Core product data scraped from e-commerce sites.
    - PriceHistory: Historical price records for trend analysis.
    - ScrapeLog: Audit trail of scraping operations.
"""

from datetime import datetime, timezone

from sqlalchemy import (
    Column, DateTime, Float, ForeignKey, Index, Integer,
    String, Text
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    """Base class for all ORM models."""


class Product(Base):
    """
    Represents a product scraped from an e-commerce website.

    The product_url field serves as a natural key for duplicate detection.
    Prices are stored in INR (converted from USD at scrape time).
    """

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False, index=True)
    price = Column(Float, nullable=False)  # Price in INR
    original_price_usd = Column(Float, nullable=True)  # Original USD price
    rating = Column(Float, nullable=True)
    reviews = Column(Integer, default=0)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True, index=True)
    brand = Column(String(100), nullable=True, index=True)
    image_url = Column(String(500), nullable=True)
    product_url = Column(String(500), nullable=True, unique=True)
    availability = Column(String(50), default="In Stock")
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # ── Relationships ─────────────────────────────────────────────────────
    price_history = relationship(
        "PriceHistory", back_populates="product", cascade="all, delete-orphan"
    )

    # ── Composite Indexes ─────────────────────────────────────────────────
    __table_args__ = (
        Index("ix_products_category_brand", "category", "brand"),
        Index("ix_products_price", "price"),
        Index("ix_products_rating", "rating"),
    )

    def __repr__(self) -> str:
        return f"<Product(id={self.id}, title='{self.title[:30]}...', price=₹{self.price:.2f})>"

    def to_dict(self) -> dict:
        """Serialize product to a dictionary for JSON/export."""
        return {
            "id": self.id,
            "title": self.title,
            "price": self.price,
            "original_price_usd": self.original_price_usd,
            "rating": self.rating,
            "reviews": self.reviews,
            "description": self.description,
            "category": self.category,
            "brand": self.brand,
            "image_url": self.image_url,
            "product_url": self.product_url,
            "availability": self.availability,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class PriceHistory(Base):
    """
    Tracks historical prices for a product.

    Each time a product's price changes during a scrape, a new record
    is inserted to enable trend analysis and price tracking charts.
    """

    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(
        Integer,
        ForeignKey(
            "products.id",
            ondelete="CASCADE"),
        nullable=False,
        index=True)
    price = Column(Float, nullable=False)
    recorded_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # ── Relationships ─────────────────────────────────────────────────────
    product = relationship("Product", back_populates="price_history")

    def __repr__(self) -> str:
        return f"<PriceHistory(product_id={
            self.product_id}, price=₹{
            self.price:.2f})>"


class ScrapeLog(Base):
    """
    Audit log for scraping operations.

    Records the outcome of each scrape run including success/failure
    status, product counts, and any error messages.
    """

    __tablename__ = "scrape_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category = Column(String(100), nullable=False)
    products_found = Column(Integer, default=0)
    products_added = Column(Integer, default=0)
    products_updated = Column(Integer, default=0)
    status = Column(String(20), default="pending")  # pending, success, failed
    error_message = Column(Text, nullable=True)
    started_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    completed_at = Column(DateTime, nullable=True)

    def __repr__(self) -> str:
        return (
            f"<ScrapeLog(category='{self.category}', status='{self.status}', "
            f"found={self.products_found})>"
        )

    def to_dict(self) -> dict:
        """Serialize scrape log to a dictionary."""
        return {
            "id": self.id,
            "category": self.category,
            "products_found": self.products_found,
            "products_added": self.products_added,
            "products_updated": self.products_updated,
            "status": self.status,
            "error_message": self.error_message,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }
