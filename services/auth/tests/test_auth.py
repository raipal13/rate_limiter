def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "service": "auth"}


def test_signup(client):
    resp = client.post("/signup", json={
        "email": "test@testcorp.com",
        "password": "testpass123",
        "company_name": "Test Corp"
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "test@testcorp.com"
    assert data["company_name"] == "Test Corp"
    assert "id" in data


def test_signup_duplicate_email_fails(client):
    payload = {"email": "dupe@testcorp.com", "password": "testpass123", "company_name": "Test Corp"}
    client.post("/signup", json=payload)
    resp = client.post("/signup", json=payload)
    assert resp.status_code == 400


def test_login_wrong_password_fails(client):
    client.post("/signup", json={
        "email": "user@testcorp.com", "password": "correctpass", "company_name": "Test Corp"
    })
    resp = client.post("/login", json={"email": "user@testcorp.com", "password": "wrongpass"})
    assert resp.status_code == 401


def test_login_nonexistent_user_fails(client):
    resp = client.post("/login", json={"email": "ghost@testcorp.com", "password": "whatever"})
    assert resp.status_code == 401


def test_register_without_session_fails(client):
    resp = client.post("/register", json={"label": "staging", "plan": "free"})
    assert resp.status_code in (401, 422)


def test_validate_invalid_key(client):
    resp = client.get("/validate", headers={"x-api-key": "sk-invalidkey"})
    assert resp.status_code == 200
    assert resp.json()["valid"] == False


def test_full_signup_login_register_flow(client):
    # Create account
    signup_resp = client.post("/signup", json={
        "email": "flow@testcorp.com",
        "password": "testpass123",
        "company_name": "Flow Co"
    })
    assert signup_resp.status_code == 201

    # Log in, get a real session token (backed by real Redis in CI)
    login_resp = client.post("/login", json={
        "email": "flow@testcorp.com",
        "password": "testpass123"
    })
    assert login_resp.status_code == 200
    token = login_resp.json()["session_token"]

    # Use the session to register an API key
    register_resp = client.post(
        "/register",
        json={"label": "staging", "plan": "free"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert register_resp.status_code == 201
    data = register_resp.json()
    assert data["api_key"].startswith("sk-")
    assert data["label"] == "staging"
    assert data["plan"] == "free"

    # Confirm the key validates and resolves back to the right user
    validate_resp = client.get("/validate", headers={"x-api-key": data["api_key"]})
    assert validate_resp.status_code == 200
    validate_data = validate_resp.json()
    assert validate_data["valid"] is True
    assert validate_data["company_name"] == "Flow Co"


def test_logout_invalidates_session(client):
    client.post("/signup", json={
        "email": "logout@testcorp.com", "password": "testpass123", "company_name": "Logout Co"
    })
    login_resp = client.post("/login", json={"email": "logout@testcorp.com", "password": "testpass123"})
    token = login_resp.json()["session_token"]

    logout_resp = client.post("/logout", headers={"Authorization": f"Bearer {token}"})
    assert logout_resp.status_code == 200

    # Same token should no longer work
    register_resp = client.post(
        "/register",
        json={"label": "staging", "plan": "free"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert register_resp.status_code == 401