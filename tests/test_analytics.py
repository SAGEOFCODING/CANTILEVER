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
