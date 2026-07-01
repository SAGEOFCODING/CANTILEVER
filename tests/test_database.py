from database.models import Product
from database.repository import ProductRepository
from database.db import get_session

def test_product_bulk_upsert(app):
    products = [
        {
            "title": "Test Laptop",
            "price": 999.99,
            "category": "Laptops",
            "brand": "TestBrand",
            "product_url": "http://test.com/1"
        },
        {
            "title": "Test Tablet",
            "price": 299.99,
            "category": "Tablets",
            "brand": "TestBrand2",
            "product_url": "http://test.com/2"
        }
    ]
    summary = ProductRepository.bulk_upsert(products)
    assert summary["added"] == 2
    
    # Test update existing
    products[0]["price"] = 899.99
    summary2 = ProductRepository.bulk_upsert([products[0]])
    assert summary2["added"] == 0
    assert summary2["updated"] == 1
    
    # Verify price history was recorded
    with get_session() as session:
        p = session.query(Product).filter_by(product_url="http://test.com/1").first()
        assert len(p.price_history) == 2  # One initial, one update

def test_search_products(app):
    products = [
        {"title": "Red Phone", "price": 100, "product_url": "http://test.com/r"},
        {"title": "Blue Phone", "price": 150, "product_url": "http://test.com/b"}
    ]
    ProductRepository.bulk_upsert(products)
    
    res = ProductRepository.search_products("Red")
    assert res["total"] == 1
    assert res["products"][0]["title"] == "Red Phone"
