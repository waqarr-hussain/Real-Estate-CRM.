
from uuid import uuid4


# HELPER: CREATE AGENT AND GET JWT TOKEN
def create_agent(client):
    unique_id = uuid4().hex[:10]

    email = f"agent_{unique_id}@example.com"
    password = "TestPassword123!"

    register_payload = {
        "full_name": "Test Agent",
        "email": email,
        "password": password,
        "phone": "03001234567",
        "license_number": f"LIC-{unique_id}"
    }

    register_response = client.post(
        "/auth/register",
        json=register_payload
    )

    assert register_response.status_code == 201, register_response.text

    agent_id = register_response.json()["agent"]["id"]

    login_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    assert login_response.status_code == 200, login_response.text

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    return agent_id, headers


# HELPER: LEAD PAYLOAD
def create_lead_payload(status="new"):
    unique_id = uuid4().hex[:10]

    return {
        "full_name": "Test Lead",
        "email": f"lead_{unique_id}@example.com",
        "phone": "03001234567",
        "status": status,
        "source": "Website"
    }


# CREATE LEAD
def test_create_lead(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["id"] is not None
    assert data["full_name"] == payload["full_name"]
    assert data["email"] == payload["email"]
    assert data["phone"] == payload["phone"]
    assert data["status"] == "new"
    assert data["source"] == "Website"
    assert data["agent_id"] == agent_id
    assert data["created_at"] is not None


# GET ALL LEADS
def test_get_all_leads(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    response = client.get(
        "/leads/",
        headers=headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    lead_emails = [
        lead["email"] for lead in response.json()
    ]

    assert payload["email"] in lead_emails


# GET LEAD BY ID
def test_get_lead_by_id(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.get(
        f"/leads/{lead_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == lead_id
    assert response.json()["email"] == payload["email"]
    assert response.json()["agent_id"] == agent_id


# UPDATE LEAD INFORMATION
def test_update_lead(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    update_payload = {
        "full_name": "Updated Lead",
        "phone": "03009876543"
    }

    response = client.put(
        f"/leads/{lead_id}",
        json=update_payload,
        headers=headers
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["full_name"] == "Updated Lead"
    assert data["phone"] == "03009876543"
    assert data["status"] == "new"
    assert data["email"] == payload["email"]
    assert data["agent_id"] == agent_id


# UPDATE LEAD STATUS
def test_update_lead_status(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.patch(
        f"/leads/{lead_id}/status",
        json={"status": "contacted"},
        headers=headers
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["id"] == lead_id
    assert data["status"] == "contacted"
    assert data["agent_id"] == agent_id


# REJECT INVALID STATUS TRANSITION
def test_update_lead_status_rejects_invalid_transition(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.patch(
        f"/leads/{lead_id}/status",
        json={"status": "qualified"},
        headers=headers
    )

    assert response.status_code == 409

    assert response.json()["detail"] == (
        "Cannot change lead status from 'new' to 'qualified'"
    )

    get_response = client.get(
        f"/leads/{lead_id}",
        headers=headers
    )

    assert get_response.status_code == 200
    assert get_response.json()["status"] == "new"


# REJECT INVALID STATUS VALUE
def test_update_lead_status_with_invalid_status(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.patch(
        f"/leads/{lead_id}/status",
        json={"status": "pending"},
        headers=headers
    )

    assert response.status_code == 422


# UPDATE STATUS OF NON-EXISTING LEAD
def test_update_status_of_non_existing_lead(client):
    agent_id, headers = create_agent(client)

    response = client.patch(
        "/leads/999999999/status",
        json={"status": "contacted"},
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Lead not found"


# CONVERTED LEAD CANNOT CHANGE STATUS
def test_converted_lead_cannot_change_status(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload(status="qualified")

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text
    lead_id = create_response.json()["id"]

    convert_response = client.post(
        f"/leads/{lead_id}/convert",
        headers=headers
    )

    assert convert_response.status_code == 201, convert_response.text

    response = client.patch(
        f"/leads/{lead_id}/status",
        json={"status": "contacted"},
        headers=headers
    )

    assert response.status_code == 409

    get_response = client.get(
        f"/leads/{lead_id}",
        headers=headers
    )

    assert get_response.status_code == 200
    assert get_response.json()["status"] == "converted"

# DELETE LEAD
def test_delete_lead(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.delete(
        f"/leads/{lead_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Lead deleted successfully"

    get_response = client.get(
        f"/leads/{lead_id}",
        headers=headers
    )

    assert get_response.status_code == 404


# GET NON-EXISTING LEAD
def test_get_non_existing_lead(client):
    agent_id, headers = create_agent(client)

    response = client.get(
        "/leads/999999999",
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Lead not found"


# CREATE WITH INVALID EMAIL
def test_create_lead_with_invalid_email(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()
    payload["email"] = "invalid-email"

    response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 422


# CLIENT CANNOT PROVIDE AGENT ID
def test_create_lead_rejects_agent_id_from_request(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    payload["agent_id"] = 999999999

    response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 422


# CREATE WITH INVALID STATUS
def test_create_lead_with_invalid_status(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()
    payload["status"] = "pending"

    response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert response.status_code == 422


# UPDATE WITH EMPTY PAYLOAD
def test_update_lead_with_empty_payload(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.put(
        f"/leads/{lead_id}",
        json={},
        headers=headers
    )

    assert response.status_code == 422


# UPDATE WITH NULL REQUIRED FIELD
def test_update_lead_with_null_required_field(client):
    agent_id, headers = create_agent(client)
    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.put(
        f"/leads/{lead_id}",
        json={"full_name": None},
        headers=headers
    )

    assert response.status_code == 422


# UPDATE NON-EXISTING LEAD
def test_update_non_existing_lead(client):
    agent_id, headers = create_agent(client)

    response = client.put(
        "/leads/999999999",
        json={"full_name": "Updated Lead"},
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Lead not found"


# DELETE NON-EXISTING LEAD
def test_delete_non_existing_lead(client):
    agent_id, headers = create_agent(client)

    response = client.delete(
        "/leads/999999999",
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Lead not found"


# PROTECTED ROUTE REQUIRES AUTHENTICATION
def test_get_leads_without_authentication(client):
    response = client.get("/leads/")

    assert response.status_code == 401


# AGENT CANNOT SEE ANOTHER AGENT'S LEADS
def test_agent_can_only_see_own_leads(client):
    agent_a_id, headers_a = create_agent(client)
    agent_b_id, headers_b = create_agent(client)

    payload_b = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload_b,
        headers=headers_b
    )

    assert create_response.status_code == 201, create_response.text

    response = client.get(
        "/leads/",
        headers=headers_a
    )

    assert response.status_code == 200

    lead_ids = [
        lead["id"] for lead in response.json()
    ]

    assert create_response.json()["id"] not in lead_ids


# AGENT CANNOT ACCESS ANOTHER AGENT'S LEAD
def test_agent_cannot_get_another_agents_lead(client):
    agent_a_id, headers_a = create_agent(client)
    agent_b_id, headers_b = create_agent(client)

    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers_b
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.get(
        f"/leads/{lead_id}",
        headers=headers_a
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Lead not found"


# AGENT CANNOT UPDATE ANOTHER AGENT'S LEAD
def test_agent_cannot_update_another_agents_lead(client):
    agent_a_id, headers_a = create_agent(client)
    agent_b_id, headers_b = create_agent(client)

    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers_b
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.put(
        f"/leads/{lead_id}",
        json={"full_name": "Unauthorized Update"},
        headers=headers_a
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Lead not found"


# AGENT CANNOT DELETE ANOTHER AGENT'S LEAD
def test_agent_cannot_delete_another_agents_lead(client):
    agent_a_id, headers_a = create_agent(client)
    agent_b_id, headers_b = create_agent(client)

    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers_b
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.delete(
        f"/leads/{lead_id}",
        headers=headers_a
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Lead not found"

    # Owner must still be able to access the lead
    owner_response = client.get(
        f"/leads/{lead_id}",
        headers=headers_b
    )

    assert owner_response.status_code == 200


# AGENT CANNOT CHANGE ANOTHER AGENT'S LEAD STATUS
def test_agent_cannot_update_another_agents_lead_status(client):

    agent_a_id, headers_a = create_agent(client)
    agent_b_id, headers_b = create_agent(client)

    payload = create_lead_payload()

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers_b
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.patch(
        f"/leads/{lead_id}/status",
        json={"status": "contacted"},
        headers=headers_a
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Lead not found"

    # Verify owner can still access lead and status is unchanged
    owner_response = client.get(
        f"/leads/{lead_id}",
        headers=headers_b
    )

    assert owner_response.status_code == 200
    assert owner_response.json()["status"] == "new"


# ALLOWED LEAD STATUS TRANSITIONS
import pytest


@pytest.mark.parametrize(
    ("initial_status", "new_status"),
    [
        ("new", "lost"),
        ("contacted", "qualified"),
        ("contacted", "lost"),
        ("qualified", "lost"),
        ("lost", "contacted"),
    ]
)
def test_allowed_lead_status_transitions(
    client,
    initial_status,
    new_status
):
    agent_id, headers = create_agent(client)

    payload = create_lead_payload(status=initial_status)

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.patch(
        f"/leads/{lead_id}/status",
        json={"status": new_status},
        headers=headers
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == new_status
    assert response.json()["agent_id"] == agent_id


# LOST LEAD CANNOT DIRECTLY BECOME QUALIFIED
def test_lost_lead_cannot_directly_become_qualified(client):

    agent_id, headers = create_agent(client)

    payload = create_lead_payload(status="lost")

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text

    lead_id = create_response.json()["id"]

    response = client.patch(
        f"/leads/{lead_id}/status",
        json={"status": "qualified"},
        headers=headers
    )

    assert response.status_code == 409

    get_response = client.get(
        f"/leads/{lead_id}",
        headers=headers
    )

    assert get_response.json()["status"] == "lost"


# CONVERTED LEAD CANNOT BECOME LOST
def test_converted_lead_cannot_become_lost(client):

    agent_id, headers = create_agent(client)
    payload = create_lead_payload(status="qualified")

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text
    lead_id = create_response.json()["id"]

    convert_response = client.post(
        f"/leads/{lead_id}/convert",
        headers=headers
    )

    assert convert_response.status_code == 201, convert_response.text

    response = client.patch(
        f"/leads/{lead_id}/status",
        json={"status": "lost"},
        headers=headers
    )

    assert response.status_code == 409

    get_response = client.get(
        f"/leads/{lead_id}",
        headers=headers
    )

    assert get_response.status_code == 200
    assert get_response.json()["status"] == "converted"


# CONVERSION: ONLY QUALIFIED LEADS CAN BE CONVERTED
def test_non_qualified_lead_cannot_be_converted(client):

    agent_id, headers = create_agent(client)
    payload = create_lead_payload(status="new")

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text
    lead_id = create_response.json()["id"]

    response = client.post(
        f"/leads/{lead_id}/convert",
        headers=headers
    )

    assert response.status_code == 409

    get_response = client.get(
        f"/leads/{lead_id}",
        headers=headers
    )

    assert get_response.status_code == 200
    assert get_response.json()["status"] == "new"


# CONVERSION: SAME LEAD CANNOT BE CONVERTED TWICE
def test_lead_cannot_be_converted_twice(client):

    agent_id, headers = create_agent(client)
    payload = create_lead_payload(status="qualified")

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers
    )

    assert create_response.status_code == 201, create_response.text
    lead_id = create_response.json()["id"]

    first_response = client.post(
        f"/leads/{lead_id}/convert",
        headers=headers
    )

    assert first_response.status_code == 201, first_response.text

    second_response = client.post(
        f"/leads/{lead_id}/convert",
        headers=headers
    )

    assert second_response.status_code == 409


# CONVERSION: AGENT CANNOT CONVERT ANOTHER AGENT'S LEAD
def test_agent_cannot_convert_another_agents_lead(client):

    agent_a_id, headers_a = create_agent(client)
    agent_b_id, headers_b = create_agent(client)

    payload = create_lead_payload(status="qualified")

    create_response = client.post(
        "/leads/",
        json=payload,
        headers=headers_b
    )

    assert create_response.status_code == 201, create_response.text
    lead_id = create_response.json()["id"]

    response = client.post(
        f"/leads/{lead_id}/convert",
        headers=headers_a
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Lead not found"

    owner_response = client.get(
        f"/leads/{lead_id}",
        headers=headers_b
    )

    assert owner_response.status_code == 200
    assert owner_response.json()["status"] == "qualified"

# CONVERSION TRANSACTION ROLLBACK TEST
def test_lead_conversion_rolls_back_when_customer_creation_fails(client):

    agent_id, headers = create_agent(client)

    customer_payload = {
        "full_name": "Existing Customer",
        "email": "duplicate_conversion@example.com",
        "phone": "03001234567",
        "address": "Test Address"
    }

    customer_response = client.post(
        "/customers/",
        json=customer_payload,
        headers=headers
    )

    assert customer_response.status_code == 201, customer_response.text

    lead_payload = create_lead_payload(status="qualified")
    lead_payload["email"] = customer_payload["email"]

    lead_response = client.post(
        "/leads/",
        json=lead_payload,
        headers=headers
    )

    assert lead_response.status_code == 201, lead_response.text

    lead_id = lead_response.json()["id"]

    conversion_response = client.post(
        f"/leads/{lead_id}/convert",
        headers=headers
    )

    assert conversion_response.status_code == 409, conversion_response.text

    get_response = client.get(
        f"/leads/{lead_id}",
        headers=headers
    )

    assert get_response.status_code == 200
    assert get_response.json()["status"] == "qualified"
