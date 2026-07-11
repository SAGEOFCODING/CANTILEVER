def test_home_page(client):
    from database.repository import ProductRepository
    # Pre-populate some products to test recent products rendering
    ProductRepository.bulk_upsert([
        {"title": "Test Laptop", "price": 1000.0, "category": "Laptops", "brand": "BrandX", "product_url": "http://laptop"}
    ])
    response = client.get("/")
    assert response.status_code == 200
    assert b"Dashboard" in response.data
    assert b"Test Laptop" in response.data
    assert b"\xe2\x82\xb9" in response.data  # verify INR symbol (₹) is in the output


def test_search_page(client):
    from database.repository import ProductRepository
    ProductRepository.bulk_upsert([
        {"title": "UniqueRedPhone", "price": 100.0, "category": "Phones", "brand": "BrandY", "product_url": "http://phone"}
    ])
    response = client.get("/search?q=UniqueRedPhone")
    assert response.status_code == 200
    assert b"1 matches for" in response.data  # verify search result match count works
    assert b"UniqueRedPhone" in response.data


def test_analytics_page(client):
    response = client.get("/analytics")
    assert response.status_code == 200


def test_export_csv(client):
    response = client.get("/export/csv")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "text/csv; charset=utf-8"


def test_export_excel(client):
    response = client.get("/export/excel")
    assert response.status_code == 200
    assert "spreadsheetml" in response.headers["Content-Type"]


def test_products_page(client):
    from database.repository import ProductRepository
    ProductRepository.bulk_upsert([
        {"title": "Test Tablet", "price": 500.0, "category": "Tablets", "brand": "BrandZ", "product_url": "http://tablet"}
    ])
    response = client.get("/products")
    assert response.status_code == 200
    assert b"Tablets" in response.data
    assert b"Test Tablet" in response.data
    assert b"\xe2\x82\xb9" in response.data  # verify INR symbol (₹)


def test_product_detail_page(client):
    from database.repository import ProductRepository
    ProductRepository.bulk_upsert([
        {"title": "Detail Phone", "price": 80.0, "category": "Phones", "brand": "BrandY", "product_url": "http://detail"}
    ])
    with client.application.app_context():
        res = ProductRepository.search_products("Detail")
        product_id = res["products"][0]["id"]
    response = client.get(f"/products/{product_id}")
    assert response.status_code == 200
    assert b"Detail Phone" in response.data


def test_export_center_page(client):
    response = client.get("/export")
    assert response.status_code == 200
    assert b"Export Center" in response.data
    assert b"Export to CSV" in response.data
    assert b"Export to Excel" in response.data
