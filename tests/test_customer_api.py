
from uuid import uuid4


PASSWORD = "TestPassword123"


def create_agent(client):
    """Register and authenticate an agent."""

    unique_id = uuid4().hex[:10]

    payload = {
        "full_name": "Test Agent",
        "email": f"agent_{unique_id}@example.com",
        "password": PASSWORD,
        "phone": "03001234567",
        "license_number": f"LIC-{unique_id}"
    }

    register_response = client.post(
        "/auth/register",
        json=payload
    )

    assert register_response.status_code == 201, register_response.text

    login_response = client.post(
        "/auth/login",
        json={
            "email": payload["email"],
            "password": PASSWORD
        }
    )

    assert login_response.status_code == 200, login_response.text

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    return register_response.json()["agent"]["id"] if "agent" in register_response.json() else register_response.json()["id"], headers


def create_customer_payload():
    unique_id = uuid4().hex[:10]

    return {
        "full_name": "Test Customer",
        "email": f"customer_{unique_id}@example.com",
        "phone": "03001234567",
        "address": "Test Address"
    }


# CREATE CUSTOMER

def test_create_customer(client):
    agent_id, headers = create_agent(client)
    payload = create_customer_payload()

    response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["id"] is not None
    assert data["full_name"] == payload["full_name"]
    assert data["email"] == payload["email"]
    assert data["phone"] == payload["phone"]
    assert data["agent_id"] == agent_id
    assert data["created_at"] is not None


def test_create_customer_without_authentication(client):
    response = client.post(
        "/customers/",
        json=create_customer_payload()
    )

    assert response.status_code == 401


def test_create_customer_with_agent_id_in_payload(client):
    agent_id, headers = create_agent(client)

    payload = create_customer_payload()
    payload["agent_id"] = agent_id

    response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 422


# GET ALL CUSTOMERS

def test_get_all_customers(client):
    agent_id, headers = create_agent(client)
    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    response = client.get(
        "/customers/",
        headers=headers
    )

    assert response.status_code == 200

    customer_emails = [
        customer["email"] for customer in response.json()
    ]

    assert payload["email"] in customer_emails

    assert all(
        customer["agent_id"] == agent_id
        for customer in response.json()
    )


def test_get_all_customers_without_authentication(client):
    response = client.get("/customers/")

    assert response.status_code == 401


def test_agent_can_only_see_own_customers(client):
    agent1_id, headers1 = create_agent(client)
    agent2_id, headers2 = create_agent(client)

    payload1 = create_customer_payload()
    payload2 = create_customer_payload()

    response1 = client.post(
        "/customers/",
        json=payload1,
        headers=headers1
    )

    response2 = client.post(
        "/customers/",
        json=payload2,
        headers=headers2
    )

    assert response1.status_code == 201, response1.text
    assert response2.status_code == 201, response2.text

    agent1_customers = client.get(
        "/customers/",
        headers=headers1
    )

    agent2_customers = client.get(
        "/customers/",
        headers=headers2
    )

    assert payload1["email"] in [
        c["email"] for c in agent1_customers.json()
    ]

    assert payload2["email"] not in [
        c["email"] for c in agent1_customers.json()
    ]

    assert payload2["email"] in [
        c["email"] for c in agent2_customers.json()
    ]

    assert all(
        c["agent_id"] == agent1_id
        for c in agent1_customers.json()
    )

    assert all(
        c["agent_id"] == agent2_id
        for c in agent2_customers.json()
    )


# GET CUSTOMER BY ID

def test_get_customer_by_id(client):
    agent_id, headers = create_agent(client)
    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    customer_id = create_response.json()["id"]

    response = client.get(
        f"/customers/{customer_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == customer_id
    assert response.json()["email"] == payload["email"]
    assert response.json()["agent_id"] == agent_id


def test_get_customer_without_authentication(client):
    response = client.get("/customers/1")

    assert response.status_code == 401


def test_agent_cannot_get_another_agents_customer(client):
    _, headers1 = create_agent(client)
    _, headers2 = create_agent(client)

    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers1
    )

    assert create_response.status_code == 201, create_response.text

    customer_id = create_response.json()["id"]

    response = client.get(
        f"/customers/{customer_id}",
        headers=headers2
    )

    assert response.status_code == 404


# UPDATE CUSTOMER

def test_update_customer(client):
    agent_id, headers = create_agent(client)
    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    customer_id = create_response.json()["id"]

    update_payload = {
        "full_name": "Updated Customer",
        "phone": "03009876543"
    }

    response = client.put(
        f"/customers/{customer_id}",
        json=update_payload,
        headers=headers
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["full_name"] == "Updated Customer"
    assert data["phone"] == "03009876543"
    assert data["email"] == payload["email"]
    assert data["agent_id"] == agent_id


def test_update_customer_without_authentication(client):
    response = client.put(
        "/customers/1",
        json={"full_name": "Updated Customer"}
    )

    assert response.status_code == 401


def test_agent_cannot_update_another_agents_customer(client):
    _, headers1 = create_agent(client)
    _, headers2 = create_agent(client)

    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers1
    )

    assert create_response.status_code == 201, create_response.text

    customer_id = create_response.json()["id"]

    response = client.put(
        f"/customers/{customer_id}",
        json={"full_name": "Unauthorized Update"},
        headers=headers2
    )

    assert response.status_code == 404


def test_update_customer_agent_id_is_rejected(client):
    _, headers = create_agent(client)
    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    customer_id = create_response.json()["id"]

    response = client.put(
        f"/customers/{customer_id}",
        json={"agent_id": 999999999},
        headers=headers
    )

    assert response.status_code == 422


def test_update_customer_with_empty_payload(client):
    _, headers = create_agent(client)
    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    customer_id = create_response.json()["id"]

    response = client.put(
        f"/customers/{customer_id}",
        json={},
        headers=headers
    )

    assert response.status_code == 422


def test_update_customer_with_null_required_field(client):
    _, headers = create_agent(client)
    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    customer_id = create_response.json()["id"]

    response = client.put(
        f"/customers/{customer_id}",
        json={"full_name": None},
        headers=headers
    )

    assert response.status_code == 422


# DELETE CUSTOMER

def test_delete_customer(client):
    _, headers = create_agent(client)
    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    customer_id = create_response.json()["id"]

    response = client.delete(
        f"/customers/{customer_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Customer deleted successfully"

    get_response = client.get(
        f"/customers/{customer_id}",
        headers=headers
    )

    assert get_response.status_code == 404


def test_delete_customer_without_authentication(client):
    response = client.delete("/customers/1")

    assert response.status_code == 401


def test_agent_cannot_delete_another_agents_customer(client):
    _, headers1 = create_agent(client)
    _, headers2 = create_agent(client)

    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers1
    )

    assert create_response.status_code == 201, create_response.text

    customer_id = create_response.json()["id"]

    response = client.delete(
        f"/customers/{customer_id}",
        headers=headers2
    )

    assert response.status_code == 404

    owner_check = client.get(
        f"/customers/{customer_id}",
        headers=headers1
    )

    assert owner_check.status_code == 200


# VALIDATION TESTS

def test_create_customer_with_invalid_email(client):
    _, headers = create_agent(client)

    payload = create_customer_payload()
    payload["email"] = "invalid-email"

    response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 422


def test_create_customer_with_duplicate_email(client):
    _, headers = create_agent(client)
    payload = create_customer_payload()

    first_response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert first_response.status_code == 201, first_response.text

    second_payload = payload.copy()
    second_payload["full_name"] = "Another Customer"

    response = client.post(
        "/customers/",
        json=second_payload,
        headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Customer email already exists"


def test_create_customer_with_invalid_agent_id(client):
    _, headers = create_agent(client)

    payload = create_customer_payload()
    payload["agent_id"] = 999999999

    response = client.post(
        "/customers/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 422


def test_get_non_existing_customer(client):
    _, headers = create_agent(client)

    response = client.get(
        "/customers/999999999",
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found"


def test_update_non_existing_customer(client):
    _, headers = create_agent(client)

    response = client.put(
        "/customers/999999999",
        json={"full_name": "Updated Name"},
        headers=headers
    )

    assert response.status_code == 404


def test_delete_non_existing_customer(client):
    _, headers = create_agent(client)

    response = client.delete(
        "/customers/999999999",
        headers=headers
    )

    assert response.status_code == 404


# VERIFY UNAUTHORIZED UPDATE DOES NOT CHANGE CUSTOMER
def test_agent_cannot_modify_another_agents_customer_data(client):

    _, headers_a = create_agent(client)
    _, headers_b = create_agent(client)

    payload = create_customer_payload()

    create_response = client.post(
        "/customers/",
        json=payload,
        headers=headers_b
    )

    assert create_response.status_code == 201, create_response.text

    customer_id = create_response.json()["id"]

    unauthorized_response = client.put(
        f"/customers/{customer_id}",
        json={
            "full_name": "Unauthorized Modification",
            "phone": "03009999999"
        },
        headers=headers_a
    )

    assert unauthorized_response.status_code == 404

    owner_response = client.get(
        f"/customers/{customer_id}",
        headers=headers_b
    )

    assert owner_response.status_code == 200

    data = owner_response.json()

    assert data["full_name"] == payload["full_name"]
    assert data["phone"] == payload["phone"]
    assert data["email"] == payload["email"]
