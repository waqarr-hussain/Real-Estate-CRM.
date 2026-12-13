
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.lead.lead_schema import (
    LeadCreate,
    LeadUpdate,
    LeadStatusUpdate,
    LeadResponse
)


VALID_STATUSES = [
    "new",
    "contacted",
    "qualified",
    "lost"
]


# ==========================
# LEAD CREATE TESTS
# ==========================

def test_lead_create_valid_data():

    lead = LeadCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890",
        status="new",
        source="Website"
    )

    assert lead.full_name == "John Smith"
    assert lead.email == "john@example.com"
    assert lead.phone == "1234567890"
    assert lead.status == "new"
    assert lead.source == "Website"


def test_lead_create_rejects_invalid_email():

    with pytest.raises(ValidationError):
        LeadCreate(
            full_name="John Smith",
            email="invalid-email",
            phone="1234567890"
        )


def test_lead_create_rejects_short_name():

    with pytest.raises(ValidationError):
        LeadCreate(
            full_name="J",
            email="john@example.com",
            phone="1234567890"
        )


def test_lead_create_rejects_short_phone():

    with pytest.raises(ValidationError):
        LeadCreate(
            full_name="John Smith",
            email="john@example.com",
            phone="123"
        )


def test_lead_create_rejects_agent_id():

    with pytest.raises(ValidationError):
        LeadCreate(
            full_name="John Smith",
            email="john@example.com",
            phone="1234567890",
            agent_id=1
        )


@pytest.mark.parametrize("status", VALID_STATUSES)
def test_lead_create_accepts_all_valid_statuses(status):

    lead = LeadCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890",
        status=status
    )

    assert lead.status == status



def test_lead_create_rejects_converted_status():

    with pytest.raises(ValidationError):
        LeadCreate(
            full_name="John Smith",
            email="john@example.com",
            phone="1234567890",
            status="converted"
        )

def test_lead_create_rejects_invalid_status():

    with pytest.raises(ValidationError):
        LeadCreate(
            full_name="John Smith",
            email="john@example.com",
            phone="1234567890",
            status="pending"
        )


def test_lead_create_default_status():

    lead = LeadCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890"
    )

    assert lead.status == "new"


def test_lead_create_strips_whitespace():

    lead = LeadCreate(
        full_name="  John Smith  ",
        email="john@example.com",
        phone=" 1234567890 "
    )

    assert lead.full_name == "John Smith"
    assert lead.phone == "1234567890"


def test_lead_create_empty_source_becomes_none():

    lead = LeadCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890",
        source="   "
    )

    assert lead.source is None


def test_lead_create_source_is_optional():

    lead = LeadCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890"
    )

    assert lead.source is None


# ==========================
# LEAD UPDATE TESTS
# ==========================

def test_lead_update_valid_data():

    lead = LeadUpdate(full_name="Updated Name")

    assert lead.full_name == "Updated Name"


def test_lead_update_rejects_empty_update():

    with pytest.raises(ValidationError):
        LeadUpdate()


@pytest.mark.parametrize(
    "field",
    ["full_name", "email", "phone"]
)
def test_lead_update_rejects_null_required_fields(field):

    with pytest.raises(ValidationError):
        LeadUpdate(**{field: None})


def test_lead_update_allows_null_source():

    lead = LeadUpdate(source=None)

    assert lead.source is None


def test_lead_update_rejects_agent_id():

    with pytest.raises(ValidationError):
        LeadUpdate(agent_id=1)


def test_lead_update_empty_source_becomes_none():

    lead = LeadUpdate(source="   ")

    assert lead.source is None


def test_lead_update_strips_whitespace():

    lead = LeadUpdate(
        full_name="  Updated Name  ",
        phone=" 1234567890 "
    )

    assert lead.full_name == "Updated Name"
    assert lead.phone == "1234567890"


# ==========================
# LEAD STATUS UPDATE TESTS
# ==========================

@pytest.mark.parametrize("status", VALID_STATUSES)
def test_lead_status_update_accepts_all_valid_statuses(status):

    lead = LeadStatusUpdate(status=status)

    assert lead.status == status



def test_lead_status_update_rejects_converted_status():

    with pytest.raises(ValidationError):
        LeadStatusUpdate(status="converted")

def test_lead_status_update_rejects_invalid_status():

    with pytest.raises(ValidationError):
        LeadStatusUpdate(status="pending")


def test_lead_status_update_requires_status():

    with pytest.raises(ValidationError):
        LeadStatusUpdate()


# ==========================
# LEAD RESPONSE TEST
# ==========================

def test_lead_response_from_attributes():

    lead_data = SimpleNamespace(
        id=1,
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890",
        status="new",
        source="Website",
        agent_id=1,
        created_at=datetime.now(timezone.utc)
    )

    response = LeadResponse.model_validate(lead_data)

    assert response.id == 1
    assert response.full_name == "John Smith"
    assert response.email == "john@example.com"
    assert response.phone == "1234567890"
    assert response.status == "new"
    assert response.source == "Website"
    assert response.agent_id == 1


# ==========================
# WHITESPACE EDGE CASE TESTS
# ==========================

def test_lead_create_rejects_name_too_short_after_stripping():

    with pytest.raises(ValidationError):
        LeadCreate(
            full_name=" a ",
            email="john@example.com",
            phone="1234567890"
        )


def test_lead_create_rejects_phone_too_short_after_stripping():

    with pytest.raises(ValidationError):
        LeadCreate(
            full_name="John Smith",
            email="john@example.com",
            phone=" 123456 "
        )


def test_lead_update_rejects_name_too_short_after_stripping():

    with pytest.raises(ValidationError):
        LeadUpdate(full_name=" a ")


def test_lead_update_rejects_phone_too_short_after_stripping():

    with pytest.raises(ValidationError):
        LeadUpdate(phone=" 123456 ")


def test_lead_update_rejects_status_field():

    with pytest.raises(ValidationError):
        LeadUpdate(status="converted")
