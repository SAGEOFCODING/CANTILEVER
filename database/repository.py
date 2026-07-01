"""
Data access layer for product operations.

Provides a clean interface for CRUD operations, search, filtering,
pagination, and aggregate statistics — isolating the database logic
from the rest of the application.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import func, or_

from database.db import get_session
from database.models import PriceHistory, Product, ScrapeLog

logger = logging.getLogger(__name__)


class ProductRepository:
    """
    Repository for Product CRUD and query operations.

    All public methods manage their own sessions via the get_session()
    context manager, so callers don't need to worry about transactions.
    """

    # ─── Create / Update ──────────────────────────────────────────────────

    @staticmethod
    def add_product(data: dict[str, Any]) -> Optional[Product]:
        """
        Insert a new product, skipping if a duplicate product_url exists.

        Returns the Product instance if inserted, None if duplicate.
        """
        with get_session() as session:
            existing = (
                session.query(Product)
                .filter(Product.product_url == data.get("product_url"))
                .first()
            )
            if existing:
                logger.debug(
                    f"Duplicate skipped: {
                        data.get(
                            'title',
                            'Unknown')}")
                return None

            product = Product(**data)
            session.add(product)
            session.flush()

            # Record initial price in history
            if product.price:
                history = PriceHistory(
                    product_id=product.id,
                    price=product.price,
                )
                session.add(history)

            logger.info(f"Added product: {product.title[:50]}")
            return product

    @staticmethod
    def update_product(
            product_id: int, data: dict[str, Any]) -> Optional[Product]:
        """
        Update an existing product and log price changes.

        Returns the updated Product or None if not found.
        """
        with get_session() as session:
            product = session.query(Product).get(product_id)
            if not product:
                return None

            old_price = product.price

            for key, value in data.items():
                if hasattr(product, key):
                    setattr(product, key, value)

            # Track price change in history
            new_price = data.get("price", old_price)
            if new_price and new_price != old_price:
                history = PriceHistory(
                    product_id=product.id,
                    price=new_price,
                )
                session.add(history)
                logger.info(
                    f"Price change for '{product.title[:30]}': "
                    f"₹{old_price:.2f} → ₹{new_price:.2f}"
                )

            return product

    @staticmethod
    def bulk_upsert(products: list[dict[str, Any]]) -> dict[str, int]:
        """
        Batch insert/update products with duplicate handling.

        Returns a summary dict: {"added": N, "updated": M, "skipped": K}
        """
        added, updated, skipped = 0, 0, 0

        with get_session() as session:
            for data in products:
                product_url = data.get("product_url")
                if not product_url:
                    skipped += 1
                    continue

                existing = (
                    session.query(Product)
                    .filter(Product.product_url == product_url)
                    .first()
                )

                if existing:
                    # Update if price changed
                    old_price = existing.price
                    for key, value in data.items():
                        if hasattr(
                                existing, key) and key not in (
                                "id", "created_at"):
                            setattr(existing, key, value)

                    new_price = data.get("price", old_price)
                    if new_price and abs(new_price - old_price) > 0.01:
                        history = PriceHistory(
                            product_id=existing.id,
                            price=new_price,
                        )
                        session.add(history)
                    updated += 1
                else:
                    product = Product(**data)
                    session.add(product)
                    session.flush()

                    if product.price:
                        history = PriceHistory(
                            product_id=product.id,
                            price=product.price,
                        )
                        session.add(history)
                    added += 1

        summary = {"added": added, "updated": updated, "skipped": skipped}
        logger.info(f"Bulk upsert complete: {summary}")
        return summary

    # ─── Read / Query ─────────────────────────────────────────────────────

    @staticmethod
    def get_product_by_id(product_id: int) -> Optional[dict]:
        """Fetch a single product by ID. Returns dict or None."""
        with get_session() as session:
            product = session.query(Product).get(product_id)
            return product.to_dict() if product else None

    @staticmethod
    def get_all_products(
        page: int = 1,
        per_page: int = 12,
        category: Optional[str] = None,
        brand: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        min_rating: Optional[float] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> dict[str, Any]:
        """
        Paginated product listing with filters and sorting.

        Returns:
            {
                "products": [...],
                "total": N,
                "page": P,
                "per_page": PP,
                "total_pages": TP
            }
        """
        with get_session() as session:
            query = session.query(Product)

            # Apply filters
            if category:
                query = query.filter(Product.category == category)
            if brand:
                query = query.filter(Product.brand == brand)
            if min_price is not None:
                query = query.filter(Product.price >= min_price)
            if max_price is not None:
                query = query.filter(Product.price <= max_price)
            if min_rating is not None:
                query = query.filter(Product.rating >= min_rating)

            # Count total before pagination
            total = query.count()

            # Apply sorting
            sort_column = getattr(Product, sort_by, Product.created_at)
            if sort_order == "asc":
                query = query.order_by(sort_column.asc())
            else:
                query = query.order_by(sort_column.desc())

            # Apply pagination
            offset = (page - 1) * per_page
            products = query.offset(offset).limit(per_page).all()

            total_pages = max(1, (total + per_page - 1) // per_page)

            return {
                "products": [p.to_dict() for p in products],
                "total": total,
                "page": page,
                "per_page": per_page,
                "total_pages": total_pages,
            }

    @staticmethod
    def search_products(
        query_text: str,
        category: Optional[str] = None,
        brand: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        min_rating: Optional[float] = None,
        sort_by: str = "relevance",
        sort_order: str = "desc",
        page: int = 1,
        per_page: int = 12,
    ) -> dict[str, Any]:
        """
        Search products by keyword across title, description, and brand.

        Returns paginated results with relevance sorting.
        """
        with get_session() as session:
            search_pattern = f"%{query_text}%"

            query = session.query(Product).filter(
                or_(
                    Product.title.ilike(search_pattern),
                    Product.description.ilike(search_pattern),
                    Product.brand.ilike(search_pattern),
                )
            )

            # Apply additional filters
            if category:
                query = query.filter(Product.category == category)
            if brand:
                query = query.filter(Product.brand == brand)
            if min_price is not None:
                query = query.filter(Product.price >= min_price)
            if max_price is not None:
                query = query.filter(Product.price <= max_price)
            if min_rating is not None:
                query = query.filter(Product.rating >= min_rating)

            total = query.count()

            # Apply sorting
            if sort_by == "relevance":
                # For relevance, prioritize title matches
                query = query.order_by(Product.title.asc())
            else:
                sort_column = getattr(Product, sort_by, Product.created_at)
                if sort_order == "asc":
                    query = query.order_by(sort_column.asc())
                else:
                    query = query.order_by(sort_column.desc())

            offset = (page - 1) * per_page
            products = query.offset(offset).limit(per_page).all()
            total_pages = max(1, (total + per_page - 1) // per_page)

            return {
                "products": [p.to_dict() for p in products],
                "total": total,
                "page": page,
                "per_page": per_page,
                "total_pages": total_pages,
            }

    # ─── Aggregations / Lookups ───────────────────────────────────────────

    @staticmethod
    def get_categories() -> list[str]:
        """Return a sorted list of distinct product categories."""
        with get_session() as session:
            rows = (
                session.query(Product.category)
                .filter(Product.category.isnot(None))
                .distinct()
                .order_by(Product.category.asc())
                .all()
            )
            return [r[0] for r in rows]

    @staticmethod
    def get_price_stats_by_category() -> list[dict[str, Any]]:
        with get_session() as session:
            rows = session.query(
                Product.category,
                func.avg(Product.price).label("avg_price"),
                func.min(Product.price).label("min_price"),
                func.max(Product.price).label("max_price"),
                func.count(Product.id).label("products_count")
            ).filter(Product.category.isnot(None)).group_by(Product.category).order_by(func.avg(Product.price).desc()).all()
            
            return [{
                "category": r[0],
                "avg_price": round(r[1] or 0.0, 2),
                "min_price": round(r[2] or 0.0, 2),
                "max_price": round(r[3] or 0.0, 2),
                "products_count": r[4]
            } for r in rows]

    @staticmethod
    def get_rating_stats_by_category() -> list[dict[str, Any]]:
        with get_session() as session:
            rows = session.query(
                Product.category,
                func.avg(Product.rating).label("avg_rating"),
                func.count(Product.id).label("rated_products")
            ).filter(Product.category.isnot(None), Product.rating.isnot(None)).group_by(Product.category).order_by(func.avg(Product.rating).desc()).all()
            
            return [{
                "category": r[0],
                "avg_rating": round(r[1] or 0.0, 1),
                "rated_products": r[2]
            } for r in rows]

    @staticmethod
    def get_brand_stats() -> list[dict[str, Any]]:
        with get_session() as session:
            rows = session.query(
                Product.brand,
                func.count(Product.id).label("product_count"),
                func.avg(Product.price).label("avg_price"),
                func.avg(Product.rating).label("avg_rating")
            ).filter(Product.brand.isnot(None)).group_by(Product.brand).order_by(func.count(Product.id).desc()).limit(10).all()
            
            return [{
                "brand": r[0],
                "product_count": r[1],
                "avg_price": round(r[2] or 0.0, 2),
                "avg_rating": round(r[3] or 0.0, 1)
            } for r in rows]
            rows = (
                session.query(Product.category)
                .filter(Product.category.isnot(None))
                .distinct()
                .order_by(Product.category.asc())
                .all()
            )
            return [r[0] for r in rows]

    @staticmethod
    def get_brands() -> list[str]:
        """Return a sorted list of distinct product brands."""
        with get_session() as session:
            rows = (
                session.query(Product.brand)
                .filter(Product.brand.isnot(None))
                .distinct()
                .order_by(Product.brand.asc())
                .all()
            )
            return [r[0] for r in rows]

    @staticmethod
    def get_price_range() -> dict[str, float]:
        """Return the min and max product prices."""
        with get_session() as session:
            result = session.query(
                func.min(Product.price),
                func.max(Product.price),
            ).first()
            if result:
                return {
                    "min": result[0] or 0.0,
                    "max": result[1] or 0.0,
                }
            return {"min": 0.0, "max": 0.0}

    @staticmethod
    def get_statistics() -> dict[str, Any]:
        """
        Return aggregate dashboard statistics.

        Returns:
            {
                "total_products": N,
                "total_categories": N,
                "total_brands": N,
                "avg_price": F,
                "avg_rating": F,
                "total_reviews": N,
                "price_range": {"min": F, "max": F},
            }
        """
        with get_session() as session:
            stats = session.query(
                func.count(Product.id),
                func.count(func.distinct(Product.category)),
                func.count(func.distinct(Product.brand)),
                func.avg(Product.price),
                func.avg(Product.rating),
                func.sum(Product.reviews),
            ).first()

            price_range = session.query(
                func.min(Product.price),
                func.max(Product.price),
            ).first()

            if stats and price_range:
                return {
                    "total_products": stats[0] or 0,
                    "total_categories": stats[1] or 0,
                    "total_brands": stats[2] or 0,
                    "avg_price": round(stats[3] or 0.0, 2),
                    "avg_rating": round(stats[4] or 0.0, 1),
                    "total_reviews": stats[5] or 0,
                    "price_range": {
                        "min": round(price_range[0] or 0.0, 2),
                        "max": round(price_range[1] or 0.0, 2),
                    },
                }
            return {
                "total_products": 0,
                "total_categories": 0,
                "total_brands": 0,
                "avg_price": 0.0,
                "avg_rating": 0.0,
                "total_reviews": 0,
                "price_range": {"min": 0.0, "max": 0.0},
            }

    @staticmethod
    def get_price_history(product_id: int) -> list[dict]:
        """Fetch price history for a product, ordered by date."""
        with get_session() as session:
            records = (
                session.query(PriceHistory)
                .filter(PriceHistory.product_id == product_id)
                .order_by(PriceHistory.recorded_at.asc())
                .all()
            )
            return [{"price": r.price, "recorded_at": r.recorded_at.isoformat(
            ) if r.recorded_at else None, } for r in records]

    @staticmethod
    def get_related_products(product_id: int, limit: int = 4) -> list[dict]:
        """Fetch products in the same category, excluding the given product."""
        with get_session() as session:
            product = session.query(Product).get(product_id)
            if not product:
                return []

            related = (
                session.query(Product)
                .filter(
                    Product.category == product.category,
                    Product.id != product_id,
                )
                .order_by(func.random())
                .limit(limit)
                .all()
            )
            return [p.to_dict() for p in related]

    # ─── Scrape Log Operations ────────────────────────────────────────────

    @staticmethod
    def create_scrape_log(category: str) -> int:
        """Create a new scrape log entry and return its ID."""
        with get_session() as session:
            log = ScrapeLog(category=category)
            session.add(log)
            session.flush()
            return int(log.id) if log.id else 0

    @staticmethod
    def update_scrape_log(
        log_id: int,
        status: str,
        products_found: int = 0,
        products_added: int = 0,
        products_updated: int = 0,
        error_message: Optional[str] = None,
    ) -> None:
        """Update a scrape log with results."""
        with get_session() as session:
            log = session.query(ScrapeLog).get(log_id)
            if log:
                log.status = status
                log.products_found = products_found
                log.products_added = products_added
                log.products_updated = products_updated
                log.error_message = error_message
                log.completed_at = datetime.now(timezone.utc)

    @staticmethod
    def get_recent_scrape_logs(limit: int = 10) -> list[dict]:
        """Fetch recent scrape logs, newest first."""
        with get_session() as session:
            logs = (
                session.query(ScrapeLog)
                .order_by(ScrapeLog.started_at.desc())
                .limit(limit)
                .all()
            )
            return [log.to_dict() for log in logs]

    # ─── Data for Analytics ───────────────────────────────────────────────

    @staticmethod
    def get_products_dataframe_data() -> list[dict]:
        """
        Return all products as a list of dicts for Pandas DataFrame creation.

        Used by the analytics module for chart generation.
        """
        with get_session() as session:
            products = session.query(Product).all()
            return [p.to_dict() for p in products]
