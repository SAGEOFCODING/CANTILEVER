"""
Scraper control route blueprint.

Provides a web interface to trigger scraping, select categories,
view progress, and review scrape history.
"""

import logging

from flask import Blueprint, flash, redirect, render_template, request, url_for

from config import Config
from database.repository import ProductRepository
from scraper.ecommerce_scraper import WebScraperIOScraper

logger = logging.getLogger(__name__)

scraper_bp = Blueprint("scraper", __name__)


@scraper_bp.route("/scrape", methods=["GET"])
def scrape_page():
    """Render the scraper control page with category selection and history."""
    categories = list(Config.SCRAPER_CATEGORIES.keys())
    recent_logs = ProductRepository.get_recent_scrape_logs(limit=10)

    return render_template(
        "scrape.html",
        categories=categories,
        recent_logs=recent_logs,
    )


@scraper_bp.route("/scrape", methods=["POST"])
def run_scraper():
    """
    Trigger a scrape operation for the selected categories.

    Reads selected categories from the form, runs the scraper,
    stores results in the database, and redirects with a summary.
    """
    selected_categories = request.form.getlist("categories")

    if not selected_categories:
        flash("Please select at least one category to scrape.", "warning")
        return redirect(url_for("scraper.scrape_page"))

    scraper = WebScraperIOScraper()
    total_added = 0
    total_updated = 0
    total_found = 0

    for category in selected_categories:
        # Create a scrape log entry
        log_id = ProductRepository.create_scrape_log(category=category)

        try:
            logger.info(f"Starting scrape for: {category}")

            # Run the scraper
            results = scraper.scrape_selected_categories([category])
            products = results.get(category, [])

            total_found += len(products)

            if products:
                # Bulk insert/update products
                summary = ProductRepository.bulk_upsert(products)
                total_added += summary["added"]
                total_updated += summary["updated"]

                # Update scrape log
                ProductRepository.update_scrape_log(
                    log_id=log_id,
                    status="success",
                    products_found=len(products),
                    products_added=summary["added"],
                    products_updated=summary["updated"],
                )
            else:
                ProductRepository.update_scrape_log(
                    log_id=log_id,
                    status="success",
                    products_found=0,
                )

            logger.info(
                f"Scrape complete for {category}: "
                f"{len(products)} found, {summary.get('added', 0)} added"
            )

        except Exception as e:
            logger.error(f"Scrape failed for {category}: {e}")
            ProductRepository.update_scrape_log(
                log_id=log_id,
                status="failed",
                error_message=str(e),
            )
            flash(f"Error scraping {category}: {str(e)}", "danger")

    # Generate Matplotlib charts after scraping new data
    try:
        from analytics.visualizations import generate_all_charts
        generate_all_charts()
    except Exception as e:
        logger.warning(f"Chart generation failed: {e}")

    flash(
        f"Scraping complete! Found {total_found} products. "
        f"Added {total_added} new, updated {total_updated} existing.",
        "success",
    )

    return redirect(url_for("scraper.scrape_page"))
