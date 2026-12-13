from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.agent.agent_schema import (
    AgentCreate,
    AgentUpdate,
    AgentResponse
)


# ==========================
# AGENT CREATE TESTS
# ==========================

def test_agent_create_valid_data():

    agent = AgentCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890",
        license_number="LIC123"
    )

    assert agent.full_name == "John Smith"
    assert agent.email == "john@example.com"
    assert agent.phone == "1234567890"
    assert agent.license_number == "LIC123"


def test_agent_create_rejects_invalid_email():

    with pytest.raises(ValidationError):

        AgentCreate(
            full_name="John Smith",
            email="invalid-email",
            phone="1234567890"
        )


def test_agent_create_rejects_short_name():

    with pytest.raises(ValidationError):

        AgentCreate(
            full_name="J",
            email="john@example.com",
            phone="1234567890"
        )


def test_agent_create_rejects_short_phone():

    with pytest.raises(ValidationError):

        AgentCreate(
            full_name="John Smith",
            email="john@example.com",
            phone="123"
        )


def test_agent_create_strips_whitespace():

    agent = AgentCreate(
        full_name="  John Smith  ",
        email="john@example.com",
        phone=" 1234567890 "
    )

    assert agent.full_name == "John Smith"
    assert agent.phone == "1234567890"


def test_agent_create_empty_license_becomes_none():

    agent = AgentCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890",
        license_number="   "
    )

    assert agent.license_number is None


def test_agent_create_license_is_optional():

    agent = AgentCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890"
    )

    assert agent.license_number is None


# ==========================
# AGENT UPDATE TESTS
# ==========================

def test_agent_update_valid_data():

    agent = AgentUpdate(
        full_name="Updated Name"
    )

    assert agent.full_name == "Updated Name"


def test_agent_update_rejects_empty_update():

    with pytest.raises(ValidationError):

        AgentUpdate()


def test_agent_update_rejects_null_name():

    with pytest.raises(ValidationError):

        AgentUpdate(full_name=None)


def test_agent_update_allows_null_license():

    agent = AgentUpdate(
        license_number=None
    )

    assert agent.license_number is None


def test_agent_update_empty_license_becomes_none():

    agent = AgentUpdate(
        license_number="   "
    )

    assert agent.license_number is None


# ==========================
# AGENT RESPONSE TEST
# ==========================

def test_agent_response_from_attributes():

    agent_data = SimpleNamespace(
        id=1,
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890",
        license_number="LIC123",
        created_at=datetime.now(timezone.utc)
    )

    response = AgentResponse.model_validate(agent_data)

    assert response.id == 1
    assert response.full_name == "John Smith"
    assert response.email == "john@example.com"
    assert response.license_number == "LIC123"


# ==========================
# KNOWN VALIDATION GAP TEST
# ==========================

def test_agent_create_rejects_name_too_short_after_stripping():

    with pytest.raises(ValidationError):

        AgentCreate(
            full_name=" a ",
            email="john@example.com",
            phone="1234567890"
        )


def test_agent_create_rejects_phone_too_short_after_stripping():

    with pytest.raises(ValidationError):

        AgentCreate(
            full_name="John Smith",
            email="john@example.com",
            phone=" 123456 "
        )
