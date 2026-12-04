from app import app

client = app.test_client()

def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.data == b"BROKEN"

def test_home_page_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert b"Version" in response.data

def test_error_page_returns_500():
    assert client.get("/error").status_code == 500

def test_metrics_are_exposed():
    client.get("/")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert b"http_requests_total" in response.data
    assert b"app_info" in response.data