# AGENT API SECURITY TESTS

# TEST 1: Unauthenticated agent creation blocked
def test_create_agent_without_authentication(client):

    response = client.post(
        "/agents/",
        json={
            "full_name": "Test Agent",
            "email": "test@example.com",
            "phone": "+923001234567",
            "license_number": "LIC-TEST"
        }
    )

    assert response.status_code == 404


# TEST 2: Agent listing blocked
def test_get_all_agents_without_authentication(client):

    response = client.get("/agents/")

    assert response.status_code == 404


# TEST 3: Agent detail access blocked
def test_get_agent_by_id_without_authentication(client):

    response = client.get("/agents/1")

    assert response.status_code == 404


# TEST 4: Agent update blocked
def test_update_agent_without_authentication(client):

    response = client.put(
        "/agents/1",
        json={"full_name": "Updated Agent"}
    )

    assert response.status_code == 404


# TEST 5: Agent deletion blocked
def test_delete_agent_without_authentication(client):

    response = client.delete("/agents/1")

    assert response.status_code == 404
