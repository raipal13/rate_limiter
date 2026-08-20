from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch, MagicMock
from app.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_health():
    assert client.get("/health").status_code == 200


def test_missing_api_key():
    resp = client.get("/ping")
    assert resp.status_code == 401


@patch("app.main.httpx.AsyncClient.get", new_callable=AsyncMock)
def test_invalid_api_key(mock_get):
    mock_response = MagicMock()
    mock_response.json.return_value = {"valid": False}
    mock_get.return_value = mock_response

    resp = client.get("/ping", headers={"x-api-key": "sk-invalid"})
    assert resp.status_code == 401