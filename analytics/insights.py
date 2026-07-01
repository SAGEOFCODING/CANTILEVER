"""
Auto-generated text insights from product analytics data.

Produces human-readable insight strings and structured data
for display in the analytics dashboard.
"""

import logging
from typing import Any

from analytics.statistics import (
    get_brand_stats,
    get_dashboard_stats,
    get_price_stats_by_category,
    get_rating_stats_by_category,
    get_top_products,
)

logger = logging.getLogger(__name__)


def generate_insights() -> list[dict[str, Any]]:
    """
    Generate a list of auto-generated text insights.

    Each insight is a dict with:
        - "icon": emoji/icon identifier
        - "title": short heading
        - "description": human-readable insight text
        - "type": "info" | "success" | "warning" | "highlight"

    Returns an empty list if no data is available.
    """
    insights: list[dict[str, Any]] = []

    try:
        stats = get_dashboard_stats()
        if stats["total_products"] == 0:
            return [{
                "icon": "📊",
                "title": "No Data Yet",
                "description": "Scrape some products to see insights here!",
                "type": "info",
            }]

        # ── Total Products Insight ────────────────────────────────────
        insights.append({
            "icon": "📦",
            "title": "Product Database",
            "description": (
                f"Tracking {stats['total_products']:,} products across "
                f"{stats['total_categories']} categories from "
                f"{stats['total_brands']} brands."
            ),
            "type": "info",
        })

        # ── Price Range Insight ───────────────────────────────────────
        price_range = stats.get("price_range", {})
        if price_range.get("min") and price_range.get("max"):
            insights.append({
                "icon": "💰",
                "title": "Price Range",
                "description": (
                    f"Products range from ₹{price_range['min']:,.0f} to "
                    f"₹{price_range['max']:,.0f}, with an average of "
                    f"₹{stats['avg_price']:,.0f}."
                ),
                "type": "info",
            })

        # ── Most Expensive Product ────────────────────────────────────
        top_priced = get_top_products(by="price", n=1, ascending=False)
        if top_priced:
            product = top_priced[0]
            insights.append({
                "icon": "👑",
                "title": "Most Expensive",
                "description": (
                    f"The priciest product is \"{product['title']}\" "
                    f"at ₹{product['price']:,.0f}."
                ),
                "type": "highlight",
            })

        # ── Best Rated Product ────────────────────────────────────────
        top_rated = get_top_products(by="rating", n=1, ascending=False)
        if top_rated:
            product = top_rated[0]
            insights.append({
                "icon": "⭐",
                "title": "Top Rated",
                "description": (
                    f"\"{product['title']}\" leads with a {product['rating']:.0f}-star "
                    f"rating and {product.get('reviews', 0)} reviews."
                ),
                "type": "success",
            })

        # ── Most Reviewed Product ─────────────────────────────────────
        most_reviewed = get_top_products(by="reviews", n=1, ascending=False)
        if most_reviewed:
            product = most_reviewed[0]
            insights.append({
                "icon": "💬",
                "title": "Most Reviewed",
                "description": (
                    f"\"{product['title']}\" has the most reviews "
                    f"({product.get('reviews', 0)} reviews)."
                ),
                "type": "info",
            })

        # ── Category Pricing Insight ──────────────────────────────────
        cat_prices = get_price_stats_by_category()
        if cat_prices:
            most_expensive_cat = cat_prices[0]
            cheapest_cat = cat_prices[-1]
            insights.append({
                "icon": "📊",
                "title": "Category Pricing",
                "description": (
                    f"{most_expensive_cat['category']} is the most expensive "
                    f"category (avg ₹{most_expensive_cat['avg_price']:,.0f}), "
                    f"while {cheapest_cat['category']} is the most affordable "
                    f"(avg ₹{cheapest_cat['avg_price']:,.0f})."
                ),
                "type": "info",
            })

        # ── Category Rating Insight ───────────────────────────────────
        cat_ratings = get_rating_stats_by_category()
        if cat_ratings:
            best_cat = cat_ratings[0]
            insights.append({
                "icon": "🏆",
                "title": "Best Rated Category",
                "description": (
                    f"{best_cat['category']} has the highest average rating "
                    f"of {best_cat['avg_rating']:.1f} stars."
                ),
                "type": "success",
            })

        # ── Top Brand Insight ─────────────────────────────────────────
        brand_stats = get_brand_stats()
        if brand_stats:
            top_brand = brand_stats[0]
            insights.append({
                "icon": "🏷️",
                "title": "Leading Brand",
                "description": (
                    f"{top_brand['brand']} dominates with "
                    f"{top_brand['product_count']} products at an average "
                    f"price of ₹{top_brand['avg_price']:,.0f}."
                ),
                "type": "highlight",
            })

        # ── Best Value Insight ────────────────────────────────────────
        budget_picks = get_top_products(by="price", n=3, ascending=True)
        if budget_picks:
            avg_budget = sum(p["price"]
                             for p in budget_picks) / len(budget_picks)
            avg_rating = sum(
                p.get("rating", 0) or 0 for p in budget_picks
            ) / len(budget_picks)
            insights.append({
                "icon": "🎯",
                "title": "Budget Picks",
                "description": (
                    f"The 3 most affordable products average "
                    f"₹{avg_budget:,.0f} with a {avg_rating:.1f}-star rating."
                ),
                "type": "info",
            })

    except Exception as e:
        logger.error(f"Error generating insights: {e}")
        insights.append({
            "icon": "⚠️",
            "title": "Insights Unavailable",
            "description": "Unable to generate insights. Please try again later.",
            "type": "warning",
        })

    return insights
