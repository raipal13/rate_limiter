def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "service": "analytics"}


def test_log_request(client):
    resp = client.post("/log", json={
        "user_id": 1,
        "api_key": "sk-test123",
        "endpoint": "/ping",
        "status_code": 200
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["user_id"] == 1
    assert body["api_key"] == "sk-test123"
    assert body["endpoint"] == "/ping"
    assert body["status_code"] == 200
    
def test_summary_filters_by_user_id(client):
    client.post("/log", json={"user_id": 1, "api_key": "sk-a", "endpoint": "/ping", "status_code": 200})
    client.post("/log", json={"user_id": 2, "api_key": "sk-b", "endpoint": "/ping", "status_code": 200})

    resp = client.get("/summary", params={"user_id": 1})
    assert resp.status_code == 200
    assert resp.json()["total_requests"] == 1  # only user 1's request, not user 2's


# from fastapi.testclient import TestClient
# from unittest.mock import MagicMock, patch
# from app.main import app

# client = TestClient(app)

# def test_health():
#     assert client.get("/health").status_code == 200

# @patch("app.main.get_db")
# def test_log_request(mock_db):
#     mock_session = MagicMock()
#     mock_db.return_value = iter([mock_session])

#     resp = client.post("/log", json={
#         "api_key": "sk-test123",
#         "endpoint": "/ping",
#         "status_code": 200
#     })
#     assert resp.status_code == 200
#     assert resp.json()["api_key"] == "sk-test123"