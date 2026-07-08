from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app
from unittest.mock import AsyncMock, patch, MagicMock

client = TestClient(app, raise_server_exceptions=False)

def test_health():
    assert client.get("/health").status_code == 200

def test_missing_api_key():
    resp = client.get("/ping")
    assert resp.status_code == 401

@patch("app.main.httpx.AsyncClient")
def test_invalid_api_key(mock_client):
    mock_response = MagicMock()
    mock_response.json.return_value = {"valid": False}
    mock_instance = MagicMock()
    mock_instance.__aenter__ = AsyncMock(return_value=mock_instance)
    mock_instance.__aexit__ = AsyncMock(return_value=None)
    mock_instance.get = AsyncMock(return_value=mock_response)
    mock_client.return_value = mock_instance

    resp = client.get("/ping", headers={"x-api-key": "sk-invalid"})
    assert resp.status_code == 401