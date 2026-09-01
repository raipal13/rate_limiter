from app.config import settings

INTERNAL_HEADERS = {"x-internal-secret": settings.internal_secret}


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "service": "analytics"}


def test_log_request(client):
    resp = client.post(
        "/log",
        json={
            "user_id": 1,
            "api_key": "sk-test123",
            "endpoint": "/ping",
            "status_code": 200,
        },
        headers=INTERNAL_HEADERS,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["user_id"] == 1
    assert body["api_key"] == "sk-test123"
    assert body["endpoint"] == "/ping"
    assert body["status_code"] == 200


def test_log_request_rejects_missing_secret(client):
    resp = client.post(
        "/log",
        json={
            "user_id": 1,
            "api_key": "sk-test123",
            "endpoint": "/ping",
            "status_code": 200,
        },
    )
    assert resp.status_code == 422  


def test_log_request_rejects_wrong_secret(client):
    resp = client.post(
        "/log",
        json={
            "user_id": 1,
            "api_key": "sk-test123",
            "endpoint": "/ping",
            "status_code": 200,
        },
        headers={"x-internal-secret": "wrong-value"},
    )
    assert resp.status_code == 401


def test_summary_filters_by_user_id(client):
    client.post(
        "/log",
        json={"user_id": 1, "api_key": "sk-a", "endpoint": "/ping", "status_code": 200},
        headers=INTERNAL_HEADERS,
    )
    client.post(
        "/log",
        json={"user_id": 2, "api_key": "sk-b", "endpoint": "/ping", "status_code": 200},
        headers=INTERNAL_HEADERS,
    )

    resp = client.get("/summary", headers={"x-user-id": "1"})
    assert resp.status_code == 200
    assert resp.json()["total_requests"] == 1  # only user 1's request, not user 2's


def test_summary_requires_user_id_header(client):
    resp = client.get("/summary")
    assert resp.status_code == 422  