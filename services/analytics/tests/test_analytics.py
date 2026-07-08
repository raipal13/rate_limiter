from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").status_code == 200

@patch("app.main.get_db")
def test_log_request(mock_db):
    mock_session = MagicMock()
    mock_db.return_value = iter([mock_session])

    resp = client.post("/log", json={
        "api_key": "sk-test123",
        "endpoint": "/ping",
        "status_code": 200
    })
    assert resp.status_code == 200
    assert resp.json()["api_key"] == "sk-test123"