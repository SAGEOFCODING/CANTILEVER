"""
Search route blueprint with AJAX live-search support.

Provides a search page with text search across title, description,
and brand, plus dynamic filter controls.
"""

from flask import Blueprint, render_template, request, jsonify

from database.repository import ProductRepository

search_bp = Blueprint("search", __name__)


@search_bp.route("/search")
def search_page():
    """
    Render the search page.

    On initial load (no query), shows an empty search form.
    When a query is provided, returns results inline.
    """
    query = request.args.get("q", "").strip()
    category = request.args.get("category", None)
    brand = request.args.get("brand", None)
    min_price = request.args.get("min_price", None, type=float)
    max_price = request.args.get("max_price", None, type=float)
    min_rating = request.args.get("min_rating", None, type=float)
    sort_by = request.args.get("sort_by", "relevance")
    sort_order = request.args.get("sort_order", "desc")
    page = request.args.get("page", 1, type=int)

    results = None
    total = 0
    total_pages = 1

    if query:
        result = ProductRepository.search_products(
            query_text=query,
            category=category,
            brand=brand,
            min_price=min_price,
            max_price=max_price,
            min_rating=min_rating,
            sort_by=sort_by,
            sort_order=sort_order,
            page=page,
            per_page=12,
        )
        results = result["products"]
        total = result["total"]
        total_pages = result["total_pages"]

    categories = ProductRepository.get_categories()
    brands = ProductRepository.get_brands()

    return render_template(
        "search.html",
        query=query,
        results=results,
        total=total,
        page=page,
        total_pages=total_pages,
        categories=categories,
        brands=brands,
        current_category=category,
        current_brand=brand,
        current_min_price=min_price,
        current_max_price=max_price,
        current_min_rating=min_rating,
        current_sort_by=sort_by,
        current_sort_order=sort_order,
    )


@search_bp.route("/search/ajax")
def search_ajax():
    """
    AJAX endpoint for live search.

    Returns JSON with matching products for real-time search results.
    """
    query = request.args.get("q", "").strip()

    if not query or len(query) < 2:
        return jsonify({"products": [], "total": 0})

    result = ProductRepository.search_products(
        query_text=query,
        page=1,
        per_page=8,
    )

    return jsonify({
        "products": result["products"],
        "total": result["total"],
    })
