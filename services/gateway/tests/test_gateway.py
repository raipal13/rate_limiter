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


def test_analytics_path_missing_session_token(client):
    # /analytics/* now requires a session, same as before only /top-users did
    resp = client.get("/analytics/summary")
    assert resp.status_code == 401


@patch("app.main.httpx.AsyncClient.get", new_callable=AsyncMock)
def test_analytics_path_invalid_session(mock_get, client):
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.json.return_value = {"detail": "Invalid or expired session"}
    mock_get.return_value = mock_response

    resp = client.get("/analytics/summary", headers={"authorization": "Bearer bad-token"})
    assert resp.status_code == 401


@patch("app.main.httpx.AsyncClient.get", new_callable=AsyncMock)
def test_top_users_rejects_non_admin(mock_get, client):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"user_id": 1, "email": "a@b.com", "is_admin": False}
    mock_get.return_value = mock_response

    resp = client.get("/analytics/top-users", headers={"authorization": "Bearer valid-token"})
    assert resp.status_code == 403


@patch("app.main.httpx.AsyncClient.get", new_callable=AsyncMock)
def test_summary_allows_non_admin_with_valid_session(mock_get, client):
    # /summary is session-authed but NOT admin-only — a regular user should pass the
    # gateway's check (whatever analytics itself does with the forwarded request is
    # out of scope for this test, since we're only asserting gateway doesn't 401/403 here)
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"user_id": 1, "email": "a@b.com", "is_admin": False}
    mock_get.return_value = mock_response

    resp = client.get("/analytics/summary", headers={"authorization": "Bearer valid-token"})
    assert resp.status_code != 401
    assert resp.status_code != 403
# from unittest.mock import AsyncMock, patch, MagicMock


# def test_health(client):
#     assert client.get("/health").status_code == 200


# def test_missing_api_key(client):
#     resp = client.get("/ping")
#     assert resp.status_code == 401


# @patch("app.main.httpx.AsyncClient.get", new_callable=AsyncMock)
# def test_invalid_api_key(mock_get, client):
#     mock_response = MagicMock()
#     mock_response.json.return_value = {"valid": False}
#     mock_get.return_value = mock_response

#     resp = client.get("/ping", headers={"x-api-key": "sk-invalid"})
#     assert resp.status_code == 401