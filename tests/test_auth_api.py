from datetime import timedelta
from uuid import uuid4

from app.auth.security import create_access_token


def create_register_payload():
    unique_id = uuid4().hex[:10]

    return {
        "full_name": "Auth Test Agent",
        "email": f"auth_{unique_id}@example.com",
        "password": "TestPassword2026!",
        "phone": "+923001234567",
        "license_number": f"AUTH-{unique_id}"
    }


# TEST 1: SUCCESSFUL REGISTRATION
def test_register_agent(client):
    payload = create_register_payload()

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 201

    data = response.json()

    assert data["message"] == "Agent registered successfully"
    assert data["agent"]["email"] == payload["email"]
    assert data["agent"]["full_name"] == payload["full_name"]
    assert "id" in data["agent"]


# TEST 2: DUPLICATE EMAIL REGISTRATION
def test_register_duplicate_email(client):
    payload = create_register_payload()

    first_response = client.post("/auth/register", json=payload)

    assert first_response.status_code == 201

    duplicate_payload = payload.copy()
    duplicate_payload["license_number"] = f"AUTH-{uuid4().hex[:10]}"

    response = client.post("/auth/register", json=duplicate_payload)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


# TEST 3: SUCCESSFUL LOGIN
def test_login_agent(client):
    payload = create_register_payload()

    register_response = client.post("/auth/register", json=payload)

    assert register_response.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"]
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


# TEST 4: LOGIN WITH WRONG PASSWORD
def test_login_wrong_password(client):
    payload = create_register_payload()

    register_response = client.post("/auth/register", json=payload)

    assert register_response.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "email": payload["email"],
            "password": "WrongPassword2026!"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


# TEST 5: INVALID JWT TOKEN
def test_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid.jwt.token"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


# TEST 6: EXPIRED JWT TOKEN
def test_expired_token(client):
    payload = create_register_payload()

    register_response = client.post("/auth/register", json=payload)

    assert register_response.status_code == 201

    agent_id = register_response.json()["agent"]["id"]

    expired_token = create_access_token(
        data={"sub": str(agent_id)},
        expires_delta=timedelta(minutes=-1)
    )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


# TEST 7: MISSING JWT TOKEN
def test_missing_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


# TEST 8: SUCCESSFUL PROTECTED ROUTE ACCESS
def test_authenticated_agent_profile(client):
    payload = create_register_payload()

    register_response = client.post("/auth/register", json=payload)

    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"]
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Authentication successful"
    assert data["agent"]["email"] == payload["email"]
    assert data["agent"]["full_name"] == payload["full_name"]


# TEST 9: TOKEN WITH NON-EXISTENT AGENT ID
def test_token_with_non_existing_agent(client):
    token = create_access_token(data={"sub": "999999999"})

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Agent not found"


# TEST 10: INVALID BEARER SCHEME
def test_invalid_bearer_scheme(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Basic invalid-token"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication credentials required"
    assert response.headers["www-authenticate"] == "Bearer"


# TEST 11: TOKEN WITH NON-NUMERIC AGENT ID
def test_token_with_invalid_agent_id(client):
    token = create_access_token(data={"sub": "invalid-agent-id"})

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


# TEST 12: PASSWORD AND HASH NOT EXPOSED
def test_register_does_not_expose_password_or_hash(client):
    payload = create_register_payload()

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 201

    agent_data = response.json()["agent"]

    assert "password" not in agent_data
    assert "hashed_password" not in agent_data
    assert payload["password"] not in response.text


# TEST 13: LOGIN WITH UNKNOWN EMAIL
def test_login_unknown_email(client):
    response = client.post(
        "/auth/login",
        json={
            "email": f"unknown_{uuid4().hex[:10]}@example.com",
            "password": "TestPassword2026!"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


# TEST 14: INVALID REGISTRATION EMAIL
def test_register_invalid_email(client):
    payload = create_register_payload()
    payload["email"] = "invalid-email"

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 422


# TEST 15: JWT WITHOUT SUBJECT
def test_token_without_subject(client):
    token = create_access_token(data={})

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"
