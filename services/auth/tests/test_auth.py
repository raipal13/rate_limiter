from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").status_code == 200

@patch("app.main.get_db")
def test_register(mock_db):
    mock_session = MagicMock()
    mock_session.query().filter().first.return_value = None
    mock_db.return_value = iter([mock_session])

    resp = client.post("/register", json={
        "company_name": "Test Corp",
        "email": "test@testcorp.com",
        "plan": "free"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "api_key" in data
    assert data["api_key"].startswith("sk-")
    assert data["plan"] == "free"
    assert data["requests_per_minute"] == 10

@patch("app.main.get_db")
def test_validate_invalid_key(mock_db):
    mock_session = MagicMock()
    mock_session.query().filter().filter().first.return_value = None
    mock_db.return_value = iter([mock_session])

    resp = client.get("/validate", headers={"x-api-key": "sk-invalidkey"})
    assert resp.status_code == 200
    assert resp.json()["valid"] == False