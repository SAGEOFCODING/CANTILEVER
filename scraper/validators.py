"""
Product data validation and cleaning utilities.

Ensures scraped data is well-formed before it enters the database.
Catches common issues like missing fields, invalid prices, and
malformed URLs.
"""

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)


def validate_product(data: dict[str, Any]) -> tuple[bool, list[str]]:
    """
    Validate a product data dictionary.

    Args:
        data: Product dict with keys like title, price, rating, etc.

    Returns:
        A tuple of (is_valid, list_of_error_messages).
    """
    errors: list[str] = []

    # ── Required Fields ───────────────────────────────────────────────
    if not data.get("title") or not str(data["title"]).strip():
        errors.append("Title is required and cannot be empty.")

    price = data.get("price")
    if price is None:
        errors.append("Price is required.")
    elif not isinstance(price, (int, float)) or price < 0:
        errors.append(f"Price must be a non-negative number, got: {price}")

    # ── Optional Field Constraints ────────────────────────────────────
    rating = data.get("rating")
    if rating is not None:
        if not isinstance(rating, (int, float)) or not (0 <= rating <= 5):
            errors.append(f"Rating must be between 0 and 5, got: {rating}")

    reviews = data.get("reviews")
    if reviews is not None:
        if not isinstance(reviews, int) or reviews < 0:
            errors.append(
                f"Review count must be a non-negative integer, got: {reviews}")

    product_url = data.get("product_url")
    if product_url and not product_url.startswith(
            ("http://", "https://", "/")):
        errors.append(f"Product URL appears malformed: {product_url}")

    is_valid = len(errors) == 0
    if not is_valid:
        logger.warning(
            f"Validation failed for '{data.get('title', 'Unknown')}': "
            f"{'; '.join(errors)}"
        )

    return is_valid, errors


def clean_product_data(data: dict[str, Any]) -> dict[str, Any]:
    """
    Sanitize and normalize product data.

    - Strips whitespace from strings
    - Normalizes price to float
    - Sets defaults for missing optional fields
    - Cleans description text

    Args:
        data: Raw product dict.

    Returns:
        Cleaned product dict.
    """
    cleaned: dict[str, Any] = {}

    # ── Title ─────────────────────────────────────────────────────────
    title = data.get("title", "")
    cleaned["title"] = str(title).strip() if title else ""

    # ── Price ─────────────────────────────────────────────────────────
    price = data.get("price")
    if isinstance(price, str):
        # Remove currency symbols and commas
        price_str = re.sub(r"[^\d.]", "", price)
        try:
            cleaned["price"] = float(price_str)
        except (ValueError, TypeError):
            cleaned["price"] = 0.0
    elif isinstance(price, (int, float)):
        cleaned["price"] = float(price)
    else:
        cleaned["price"] = 0.0

    # ── Original USD Price ────────────────────────────────────────────
    original_usd = data.get("original_price_usd")
    if isinstance(original_usd, (int, float)):
        cleaned["original_price_usd"] = float(original_usd)

    # ── Rating ────────────────────────────────────────────────────────
    rating = data.get("rating")
    if rating is not None:
        try:
            cleaned["rating"] = float(rating)
        except (ValueError, TypeError):
            cleaned["rating"] = None
    else:
        cleaned["rating"] = None

    # ── Reviews ───────────────────────────────────────────────────────
    reviews = data.get("reviews")
    if reviews is not None:
        try:
            cleaned["reviews"] = int(reviews)
        except (ValueError, TypeError):
            cleaned["reviews"] = 0
    else:
        cleaned["reviews"] = 0

    # ── String Fields ─────────────────────────────────────────────────
    for field in (
        "description",
        "category",
        "brand",
        "image_url",
        "product_url",
            "availability"):
        value = data.get(field)
        if value:
            cleaned[field] = str(value).strip()
        elif field == "availability":
            cleaned[field] = "In Stock"
        else:
            cleaned[field] = None

    return cleaned
