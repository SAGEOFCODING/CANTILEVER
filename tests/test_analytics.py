from analytics.statistics import get_brand_stats, get_price_stats_by_category
from database.repository import ProductRepository

def test_analytics_aggregations(app):
    products = [
        {"title": "A", "price": 100, "category": "Laptops", "brand": "BrandX", "rating": 4.0, "product_url": "http://a"},
        {"title": "B", "price": 200, "category": "Laptops", "brand": "BrandX", "rating": 5.0, "product_url": "http://b"},
        {"title": "C", "price": 150, "category": "Phones", "brand": "BrandY", "rating": 3.0, "product_url": "http://c"}
    ]
    ProductRepository.bulk_upsert(products)
    
    brand_stats = get_brand_stats()
    assert len(brand_stats) == 2
    
    brand_x = next(b for b in brand_stats if b["brand"] == "BrandX")
    assert brand_x["product_count"] == 2
    assert brand_x["avg_price"] == 150.0
    
    cat_stats = get_price_stats_by_category()
    laptops = next(c for c in cat_stats if c["category"] == "Laptops")
    assert laptops["min_price"] == 100
    assert laptops["max_price"] == 200
    assert laptops["products_count"] == 2

    # Test review distribution (including zero/low reviews)
    from analytics.statistics import get_review_distribution, get_price_distribution
    rev_dist = get_review_distribution()
    assert len(rev_dist["labels"]) == 6
    # Both A and B have default reviews of 0, C has 0, so all 3 products have 0 reviews.
    # Since we set include_lowest=True, all should be classified in the 0-50 bin.
    assert rev_dist["values"][0] == 3

    # Add a product with reviews to verify it works
    ProductRepository.bulk_upsert([
        {"title": "D", "price": 100, "category": "Phones", "brand": "BrandY", "rating": 3.0, "product_url": "http://d", "reviews": 150}
    ])
    rev_dist2 = get_review_distribution()
    # "D" has 150 reviews which goes to "101–500" bin (index 2)
    assert rev_dist2["values"][0] == 3
    assert rev_dist2["values"][2] == 1

    # Test price distribution
    price_dist = get_price_distribution()
    assert len(price_dist["labels"]) == 10

