"""
Analytics dashboard route blueprint.

Renders the analytics page with interactive Chart.js charts,
statistics cards, auto-generated insights, and downloadable
Matplotlib charts.
"""

from flask import Blueprint, render_template, jsonify, send_file

from analytics.insights import generate_insights
from analytics.statistics import (
    get_brand_stats,
    get_dashboard_stats,
    get_price_distribution,
    get_price_stats_by_category,
    get_rating_distribution,
    get_rating_stats_by_category,
    get_review_distribution,
    get_top_products,
)
from analytics.visualizations import generate_all_charts
from config import Config

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/analytics")
def analytics_dashboard():
    """Render the analytics dashboard with charts and insights."""
    stats = get_dashboard_stats()
    insights = generate_insights()
    category_prices = get_price_stats_by_category()
    category_ratings = get_rating_stats_by_category()
    brand_stats = get_brand_stats()
    top_rated = get_top_products(by="rating", n=5, ascending=False)
    top_priced = get_top_products(by="price", n=5, ascending=False)
    most_reviewed = get_top_products(by="reviews", n=5, ascending=False)

    return render_template(
        "analytics.html",
        stats=stats,
        insights=insights,
        category_prices=category_prices,
        category_ratings=category_ratings,
        brand_stats=brand_stats,
        top_rated=top_rated,
        top_priced=top_priced,
        most_reviewed=most_reviewed,
    )


@analytics_bp.route("/analytics/chart-data/<chart_type>")
def chart_data(chart_type: str):
    """
    JSON endpoint for Chart.js chart data.

    Supported chart types:
        - price_distribution
        - rating_distribution
        - review_distribution
        - category_prices
        - category_ratings
        - brand_stats
    """
    if chart_type == "price_distribution":
        data = get_price_distribution()
    elif chart_type == "rating_distribution":
        data = get_rating_distribution()
    elif chart_type == "review_distribution":
        data = get_review_distribution()
    elif chart_type == "category_prices":
        cat_data = get_price_stats_by_category()
        data = {
            "labels": [c["category"] for c in cat_data],
            "values": [c["avg_price"] for c in cat_data],
        }
    elif chart_type == "category_ratings":
        cat_data = get_rating_stats_by_category()
        data = {
            "labels": [c["category"] for c in cat_data],
            "values": [c["avg_rating"] for c in cat_data],
        }
    elif chart_type == "brand_stats":
        b_data = get_brand_stats()
        data = {
            "labels": [b["brand"] for b in b_data],
            "counts": [b["product_count"] for b in b_data],
            "prices": [b["avg_price"] for b in b_data],
        }
    else:
        data = {"error": f"Unknown chart type: {chart_type}"}

    return jsonify(data)


@analytics_bp.route("/analytics/generate-charts")
def generate_charts():
    """Generate all Matplotlib charts and return their file paths."""
    charts = generate_all_charts()
    return jsonify({"charts": charts, "status": "success"})


@analytics_bp.route("/analytics/download-chart/<chart_name>")
def download_chart(chart_name: str):
    """Download a Matplotlib chart as a PNG file."""
    allowed = {
        "price_distribution", "category_price", "rating_distribution",
        "brand_comparison", "review_distribution", "price_vs_rating",
    }

    if chart_name not in allowed:
        return jsonify({"error": "Invalid chart name"}), 400

    filepath = Config.CHARTS_DIR / f"{chart_name}.png"

    if not filepath.exists():
        # Try generating the chart first
        generate_all_charts()
        if not filepath.exists():
            return jsonify(
                {"error": "Chart not available. Scrape some data first."}), 404

    return send_file(
        filepath,
        mimetype="image/png",
        as_attachment=True,
        download_name=f"{chart_name}.png",
    )
