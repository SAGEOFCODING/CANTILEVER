"""
Product listing and detail route blueprint.

Provides paginated product browsing with filters and sorting,
plus individual product detail pages with price history.
"""

from flask import Blueprint, render_template, request

from database.repository import ProductRepository

products_bp = Blueprint("products", __name__)


@products_bp.route("/products")
def product_list():
    """
    Render the product listing page with filters and pagination.

    Query params:
        page (int): Page number (default 1)
        category (str): Filter by category
        brand (str): Filter by brand
        min_price (float): Minimum price filter
        max_price (float): Maximum price filter
        min_rating (float): Minimum rating filter
        sort_by (str): Sort field (default "created_at")
        sort_order (str): "asc" or "desc" (default "desc")
    """
    page = request.args.get("page", 1, type=int)
    category = request.args.get("category", None)
    brand = request.args.get("brand", None)
    min_price = request.args.get("min_price", None, type=float)
    max_price = request.args.get("max_price", None, type=float)
    min_rating = request.args.get("min_rating", None, type=float)
    sort_by = request.args.get("sort_by", "created_at")
    sort_order = request.args.get("sort_order", "desc")

    result = ProductRepository.get_all_products(
        page=page,
        per_page=12,
        category=category,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    categories = ProductRepository.get_categories()
    brands = ProductRepository.get_brands()
    price_range = ProductRepository.get_price_range()

    return render_template(
        "products.html",
        products=result["products"],
        total=result["total"],
        page=result["page"],
        total_pages=result["total_pages"],
        categories=categories,
        brands=brands,
        price_range=price_range,
        # Pass current filters back for form state
        current_category=category,
        current_brand=brand,
        current_min_price=min_price,
        current_max_price=max_price,
        current_min_rating=min_rating,
        current_sort_by=sort_by,
        current_sort_order=sort_order,
    )


@products_bp.route("/products/<int:product_id>")
def product_detail(product_id: int):
    """
    Render the product detail page with price history and related products.
    """
    product = ProductRepository.get_product_by_id(product_id)
    if not product:
        return render_template("404.html"), 404

    price_history = ProductRepository.get_price_history(product_id)
    related = ProductRepository.get_related_products(product_id, limit=4)

    return render_template(
        "product_detail.html",
        product=product,
        price_history=price_history,
        related_products=related,
    )
