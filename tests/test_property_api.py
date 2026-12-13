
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

    response_data = register_response.json()

    agent_id = (
        response_data["agent"]["id"]
        if "agent" in response_data
        else response_data["id"]
    )

    return agent_id, headers


def create_property_payload():

    unique_id = uuid4().hex[:10]

    return {
        "title": f"Test House {unique_id}",
        "description": "Test property description",
        "property_type": "house",
        "price": 5000000,
        "location": "Sargodha",
        "status": "available"
    }


# CREATE PROPERTY

def test_create_property(client):

    agent_id, headers = create_agent(client)
    payload = create_property_payload()

    response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["id"] is not None
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["property_type"] == "house"
    assert data["price"] == 5000000
    assert data["location"] == "Sargodha"
    assert data["status"] == "available"
    assert data["agent_id"] == agent_id
    assert data["created_at"] is not None


def test_create_property_without_authentication(client):

    response = client.post(
        "/properties/",
        json=create_property_payload()
    )

    assert response.status_code == 401


def test_create_property_with_agent_id_in_payload(client):

    agent_id, headers = create_agent(client)

    payload = create_property_payload()
    payload["agent_id"] = agent_id

    response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 422


# GET ALL PROPERTIES

def test_get_all_properties(client):

    agent_id, headers = create_agent(client)
    payload = create_property_payload()

    create_response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    response = client.get(
        "/properties/",
        headers=headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    property_titles = [
        item["title"] for item in response.json()
    ]

    assert payload["title"] in property_titles

    assert all(
        item["agent_id"] == agent_id
        for item in response.json()
    )


def test_get_all_properties_without_authentication(client):

    response = client.get("/properties/")

    assert response.status_code == 401


def test_agent_can_only_see_own_properties(client):

    agent1_id, headers1 = create_agent(client)
    agent2_id, headers2 = create_agent(client)

    payload1 = create_property_payload()
    payload2 = create_property_payload()

    response1 = client.post(
        "/properties/",
        json=payload1,
        headers=headers1
    )

    response2 = client.post(
        "/properties/",
        json=payload2,
        headers=headers2
    )

    assert response1.status_code == 201, response1.text
    assert response2.status_code == 201, response2.text

    agent1_properties = client.get(
        "/properties/",
        headers=headers1
    )

    agent2_properties = client.get(
        "/properties/",
        headers=headers2
    )

    assert payload1["title"] in [
        p["title"] for p in agent1_properties.json()
    ]

    assert payload2["title"] not in [
        p["title"] for p in agent1_properties.json()
    ]

    assert payload2["title"] in [
        p["title"] for p in agent2_properties.json()
    ]

    assert all(
        p["agent_id"] == agent1_id
        for p in agent1_properties.json()
    )

    assert all(
        p["agent_id"] == agent2_id
        for p in agent2_properties.json()
    )


# GET PROPERTY BY ID

def test_get_property_by_id(client):

    agent_id, headers = create_agent(client)
    payload = create_property_payload()

    create_response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    property_id = create_response.json()["id"]

    response = client.get(
        f"/properties/{property_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == property_id
    assert response.json()["title"] == payload["title"]
    assert response.json()["agent_id"] == agent_id


def test_get_property_without_authentication(client):

    response = client.get("/properties/1")

    assert response.status_code == 401


def test_agent_cannot_get_another_agents_property(client):

    _, headers1 = create_agent(client)
    _, headers2 = create_agent(client)

    payload = create_property_payload()

    create_response = client.post(
        "/properties/",
        json=payload,
        headers=headers1
    )

    assert create_response.status_code == 201, create_response.text

    property_id = create_response.json()["id"]

    response = client.get(
        f"/properties/{property_id}",
        headers=headers2
    )

    assert response.status_code == 404


# UPDATE PROPERTY

def test_update_property(client):

    agent_id, headers = create_agent(client)
    payload = create_property_payload()

    create_response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    property_id = create_response.json()["id"]

    update_payload = {
        "title": "Updated Property",
        "price": 7500000,
        "status": "sold"
    }

    response = client.put(
        f"/properties/{property_id}",
        json=update_payload,
        headers=headers
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["title"] == "Updated Property"
    assert data["price"] == 7500000
    assert data["status"] == "sold"
    assert data["agent_id"] == agent_id
    assert data["property_type"] == "house"


def test_update_property_without_authentication(client):

    response = client.put(
        "/properties/1",
        json={"title": "Updated Property"}
    )

    assert response.status_code == 401


def test_agent_cannot_update_another_agents_property(client):

    _, headers1 = create_agent(client)
    _, headers2 = create_agent(client)

    payload = create_property_payload()

    create_response = client.post(
        "/properties/",
        json=payload,
        headers=headers1
    )

    assert create_response.status_code == 201, create_response.text

    property_id = create_response.json()["id"]
    original_data = create_response.json()

    response = client.put(
        f"/properties/{property_id}",
        json={
            "title": "Unauthorized Update",
            "price": 1
        },
        headers=headers2
    )

    assert response.status_code == 404

    owner_check = client.get(
        f"/properties/{property_id}",
        headers=headers1
    )

    assert owner_check.status_code == 200

    owner_data = owner_check.json()

    assert owner_data["title"] == original_data["title"]
    assert owner_data["price"] == original_data["price"]

def test_update_property_agent_id_is_rejected(client):

    _, headers = create_agent(client)
    payload = create_property_payload()

    create_response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    property_id = create_response.json()["id"]

    response = client.put(
        f"/properties/{property_id}",
        json={"agent_id": 999999999},
        headers=headers
    )

    assert response.status_code == 422


def test_update_property_with_empty_payload(client):

    _, headers = create_agent(client)
    payload = create_property_payload()

    create_response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    property_id = create_response.json()["id"]

    response = client.put(
        f"/properties/{property_id}",
        json={},
        headers=headers
    )

    assert response.status_code == 422


def test_update_property_with_null_required_field(client):

    _, headers = create_agent(client)
    payload = create_property_payload()

    create_response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    property_id = create_response.json()["id"]

    response = client.put(
        f"/properties/{property_id}",
        json={"price": None},
        headers=headers
    )

    assert response.status_code == 422


# DELETE PROPERTY

def test_delete_property(client):

    _, headers = create_agent(client)
    payload = create_property_payload()

    create_response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    property_id = create_response.json()["id"]

    response = client.delete(
        f"/properties/{property_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Property deleted successfully"

    get_response = client.get(
        f"/properties/{property_id}",
        headers=headers
    )

    assert get_response.status_code == 404


def test_delete_property_without_authentication(client):

    response = client.delete("/properties/1")

    assert response.status_code == 401


def test_agent_cannot_delete_another_agents_property(client):

    _, headers1 = create_agent(client)
    _, headers2 = create_agent(client)

    payload = create_property_payload()

    create_response = client.post(
        "/properties/",
        json=payload,
        headers=headers1
    )

    assert create_response.status_code == 201, create_response.text

    property_id = create_response.json()["id"]
    original_data = create_response.json()

    response = client.delete(
        f"/properties/{property_id}",
        headers=headers2
    )

    assert response.status_code == 404

    owner_check = client.get(
        f"/properties/{property_id}",
        headers=headers1
    )

    assert owner_check.status_code == 200

    owner_data = owner_check.json()

    assert owner_data["id"] == property_id
    assert owner_data["title"] == original_data["title"]
    assert owner_data["price"] == original_data["price"]

# VALIDATION TESTS

def test_create_property_with_invalid_price(client):

    _, headers = create_agent(client)

    payload = create_property_payload()
    payload["price"] = -100

    response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 422


def test_create_property_with_invalid_type(client):

    _, headers = create_agent(client)

    payload = create_property_payload()
    payload["property_type"] = "villa"

    response = client.post(
        "/properties/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 422


def test_get_non_existing_property(client):

    _, headers = create_agent(client)

    response = client.get(
        "/properties/999999999",
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Property not found"


def test_update_non_existing_property(client):

    _, headers = create_agent(client)

    response = client.put(
        "/properties/999999999",
        json={"title": "Updated Property"},
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Property not found"


def test_delete_non_existing_property(client):

    _, headers = create_agent(client)

    response = client.delete(
        "/properties/999999999",
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Property not found"
