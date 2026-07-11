"""
Statistical aggregation queries for the analytics dashboard.

Computes summary statistics, group-by breakdowns, and rankings
using data from the ProductRepository. All results are returned
as plain dicts/lists suitable for JSON serialization or chart rendering.
"""

import logging
from typing import Any

import pandas as pd

from database.repository import ProductRepository

logger = logging.getLogger(__name__)


def get_dashboard_stats() -> dict[str, Any]:
    """
    Compute top-level dashboard KPIs.

    Returns:
        {
            "total_products": int,
            "total_categories": int,
            "total_brands": int,
            "avg_price": float,
            "avg_rating": float,
            "total_reviews": int,
            "price_range": {"min": float, "max": float},
        }
    """
    return ProductRepository.get_statistics()


def get_price_stats_by_category() -> list[dict[str, Any]]:
    """Compute min, max, and avg price per category."""
    return ProductRepository.get_price_stats_by_category()


def get_rating_stats_by_category() -> list[dict[str, Any]]:
    """Compute average rating per category."""
    return ProductRepository.get_rating_stats_by_category()


def get_brand_stats() -> list[dict[str, Any]]:
    """Compute product count, average price, and average rating per brand."""
    return ProductRepository.get_brand_stats()


def get_top_products(
    by: str = "rating", n: int = 10, ascending: bool = False
) -> list[dict[str, Any]]:
    """
    Get top N products ranked by a specific field.

    Args:
        by: Column to rank by ("rating", "price", "reviews").
        n: Number of products to return.
        ascending: If True, return lowest instead of highest.
    """
    data = ProductRepository.get_products_dataframe_data()
    if not data:
        return []

    df = pd.DataFrame(data)
    if df.empty or by not in df.columns:
        return []

    # Drop rows where the ranking column is null
    df_valid = df.dropna(subset=[by])

    sorted_df = df_valid.sort_values(by, ascending=ascending).head(n)

    return [{str(k): v for k, v in r.items()} for r in sorted_df.to_dict("records")]


def get_price_distribution() -> dict[str, Any]:
    """
    Compute price distribution histogram data.

    Returns bin edges and counts for Chart.js rendering.
    """
    data = ProductRepository.get_products_dataframe_data()
    if not data:
        return {"labels": [], "values": []}

    df = pd.DataFrame(data)
    if df.empty:
        return {"labels": [], "values": []}

    prices = df["price"].dropna()
    if prices.empty:
        return {"labels": [], "values": []}

    # Create 10 evenly-spaced bins
    counts, bin_edges = pd.cut(prices, bins=10, retbins=True)
    hist = prices.groupby(counts, observed=False).count()

    labels = [
        f"₹{int(bin_edges[i]):,}–₹{int(bin_edges[i + 1]):,}"
        for i in range(len(bin_edges) - 1)
    ]
    values = hist.values.tolist()

    return {"labels": labels, "values": values}


def get_rating_distribution() -> dict[str, Any]:
    """
    Compute rating distribution (count of products per rating value).

    Returns labels (1–5 stars) and counts.
    """
    data = ProductRepository.get_products_dataframe_data()
    if not data:
        return {"labels": [], "values": []}

    df = pd.DataFrame(data)
    if df.empty:
        return {"labels": [], "values": []}

    ratings = df["rating"].dropna()
    if ratings.empty:
        return {"labels": [], "values": []}

    # Count by integer rating
    dist = ratings.astype(int).value_counts().sort_index()

    # Ensure all ratings 1-5 are present
    all_ratings = {i: 0 for i in range(1, 6)}
    for rating_val, count in dist.items():
        r_val = int(rating_val)  # type: ignore
        if 1 <= r_val <= 5:
            all_ratings[r_val] = int(count)

    labels = [f"{r} ★" for r in all_ratings.keys()]
    values = list(all_ratings.values())

    return {"labels": labels, "values": values}


def get_review_distribution() -> dict[str, Any]:
    """Compute review count distribution."""
    data = ProductRepository.get_products_dataframe_data()
    if not data:
        return {"labels": [], "values": []}

    df = pd.DataFrame(data)
    if df.empty or "reviews" not in df.columns:
        return {"labels": [], "values": []}

    reviews = df["reviews"].dropna()
    if reviews.empty:
        return {"labels": [], "values": []}

    # Create meaningful bins (ensure monotonic increase when max reviews is small)
    max_val = max(5001, int(reviews.max()) + 1)
    bins = [0, 50, 100, 500, 1000, 5000, max_val]
    bin_labels = ["0–50", "51–100", "101–500", "501–1000", "1001–5000", "5000+"]

    counts = pd.cut(reviews, bins=bins, labels=bin_labels, right=True, include_lowest=True)
    hist = counts.value_counts().sort_index()

    return {"labels": hist.index.tolist(), "values": hist.values.tolist()}
