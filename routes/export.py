"""
Data export route blueprint.

Supports exporting product data as CSV or Excel files,
with optional filtering based on query parameters.
"""

import io
import logging
from datetime import datetime

import pandas as pd
from flask import Blueprint, request, send_file, render_template

from database.repository import ProductRepository

logger = logging.getLogger(__name__)

export_bp = Blueprint("export", __name__)


@export_bp.route("/export")
def export_center():
    """Render the export center page with filter options."""
    categories = ProductRepository.get_categories()
    brands = ProductRepository.get_brands()
    price_range = ProductRepository.get_price_range()

    return render_template(
        "export.html",
        categories=categories,
        brands=brands,
        price_range=price_range,
    )


def _get_filtered_data() -> pd.DataFrame:
    """
    Get product data with optional filters from query params.

    Supports the same filters as the product listing page.
    """
    category = request.args.get("category", None)
    brand = request.args.get("brand", None)
    min_price = request.args.get("min_price", None, type=float)
    max_price = request.args.get("max_price", None, type=float)

    # Get all matching products (no pagination for exports)
    result = ProductRepository.get_all_products(
        page=1,
        per_page=10000,  # Get all products
        category=category,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
    )

    products = result["products"]

    if not products:
        return pd.DataFrame()

    df = pd.DataFrame(products)

    # Clean up columns for export
    export_columns = [
        "id", "title", "price", "original_price_usd", "rating",
        "reviews", "description", "category", "brand",
        "availability", "product_url", "image_url",
        "created_at", "updated_at",
    ]

    # Only keep columns that exist
    available_cols = [c for c in export_columns if c in df.columns]
    df = df[available_cols]

    # Rename for human-readable headers
    column_names = {
        "id": "ID",
        "title": "Product Name",
        "price": "Price (₹)",
        "original_price_usd": "Price (USD)",
        "rating": "Rating",
        "reviews": "Reviews",
        "description": "Description",
        "category": "Category",
        "brand": "Brand",
        "availability": "Availability",
        "product_url": "Product URL",
        "image_url": "Image URL",
        "created_at": "Scraped At",
        "updated_at": "Last Updated",
    }
    df = df.rename(columns=column_names)

    return df


@export_bp.route("/export/csv")
def export_csv():
    """Export product data as a CSV file."""
    df = _get_filtered_data()

    if df.empty:
        return "No data to export.", 404

    # Write CSV to in-memory buffer
    buffer = io.StringIO()
    df.to_csv(buffer, index=False, encoding="utf-8")
    buffer.seek(0)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"products_export_{timestamp}.csv"

    logger.info(f"CSV export: {len(df)} rows -> {filename}")

    return send_file(
        io.BytesIO(buffer.getvalue().encode("utf-8")),
        mimetype="text/csv",
        as_attachment=True,
        download_name=filename,
    )


@export_bp.route("/export/excel")
def export_excel():
    """Export product data as an Excel (.xlsx) file."""
    df = _get_filtered_data()

    if df.empty:
        return "No data to export.", 404

    # Write Excel to in-memory buffer
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Products")

        # Auto-fit column widths
        worksheet = writer.sheets["Products"]
        for col_idx, column in enumerate(df.columns, 1):
            max_length = max(
                df[column].astype(str).map(len).max(),
                len(column),
            )
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[
                worksheet.cell(row=1, column=col_idx).column_letter
            ].width = adjusted_width

    buffer.seek(0)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"products_export_{timestamp}.xlsx"

    logger.info(f"Excel export: {len(df)} rows -> {filename}")

    return send_file(
        buffer,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=filename,
    )
