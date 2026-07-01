"""
Home / Dashboard route blueprint.

Renders the main dashboard with KPI stats, recent scrape logs,
and a quick action to trigger scraping.
"""

from flask import Blueprint, render_template

from analytics.statistics import get_dashboard_stats
from database.repository import ProductRepository

home_bp = Blueprint("home", __name__)


@home_bp.route("/")
def index():
    """Render the dashboard home page with aggregate statistics."""
    stats = get_dashboard_stats()
    recent_logs = ProductRepository.get_recent_scrape_logs(limit=5)

    return render_template(
        "home.html",
        stats=stats,
        recent_logs=recent_logs,
    )
