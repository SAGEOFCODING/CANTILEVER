def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Dashboard" in response.data

def test_search_page(client):
    response = client.get("/search?q=test")
    assert response.status_code == 200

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
