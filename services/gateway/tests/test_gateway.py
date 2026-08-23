from unittest.mock import AsyncMock, patch, MagicMock


def test_health(client):
    assert client.get("/health").status_code == 200


def test_missing_api_key(client):
    resp = client.get("/ping")
    assert resp.status_code == 401


@patch("app.main.httpx.AsyncClient.get", new_callable=AsyncMock)
def test_invalid_api_key(mock_get, client):
    mock_response = MagicMock()
    mock_response.json.return_value = {"valid": False}
    mock_get.return_value = mock_response

    resp = client.get("/ping", headers={"x-api-key": "sk-invalid"})
    assert resp.status_code == 401