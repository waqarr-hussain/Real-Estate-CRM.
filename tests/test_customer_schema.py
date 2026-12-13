
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.customer.customer_schema import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse
)


# ==========================
# CUSTOMER CREATE TESTS
# ==========================

def test_customer_create_valid_data():
    customer = CustomerCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890",
        address="New York"
    )

    assert customer.full_name == "John Smith"
    assert customer.email == "john@example.com"
    assert customer.phone == "1234567890"
    assert customer.address == "New York"


def test_customer_create_rejects_client_supplied_agent_id():
    with pytest.raises(ValidationError):
        CustomerCreate(
            full_name="John Smith",
            email="john@example.com",
            phone="1234567890",
            agent_id=1
        )


def test_customer_create_rejects_invalid_email():
    with pytest.raises(ValidationError):
        CustomerCreate(
            full_name="John Smith",
            email="invalid-email",
            phone="1234567890"
        )


def test_customer_create_rejects_short_name():
    with pytest.raises(ValidationError):
        CustomerCreate(
            full_name="J",
            email="john@example.com",
            phone="1234567890"
        )


def test_customer_create_rejects_short_phone():
    with pytest.raises(ValidationError):
        CustomerCreate(
            full_name="John Smith",
            email="john@example.com",
            phone="123"
        )


def test_customer_create_strips_whitespace():
    customer = CustomerCreate(
        full_name="  John Smith  ",
        email="john@example.com",
        phone=" 1234567890 "
    )

    assert customer.full_name == "John Smith"
    assert customer.phone == "1234567890"


def test_customer_create_empty_address_becomes_none():
    customer = CustomerCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890",
        address="   "
    )

    assert customer.address is None


def test_customer_create_optional_address():
    customer = CustomerCreate(
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890"
    )

    assert customer.address is None


# ==========================
# CUSTOMER UPDATE TESTS
# ==========================

def test_customer_update_valid_data():
    customer = CustomerUpdate(full_name="Updated Name")

    assert customer.full_name == "Updated Name"


def test_customer_update_rejects_empty_update():
    with pytest.raises(ValidationError):
        CustomerUpdate()


def test_customer_update_rejects_client_supplied_agent_id():
    with pytest.raises(ValidationError):
        CustomerUpdate(agent_id=1)


@pytest.mark.parametrize(
    "field",
    ["full_name", "email", "phone"]
)
def test_customer_update_rejects_null_required_fields(field):
    with pytest.raises(ValidationError):
        CustomerUpdate(**{field: None})


def test_customer_update_allows_null_address():
    customer = CustomerUpdate(address=None)

    assert customer.address is None


def test_customer_update_empty_address_becomes_none():
    customer = CustomerUpdate(address="   ")

    assert customer.address is None


def test_customer_update_strips_whitespace():
    customer = CustomerUpdate(
        full_name="  Updated Name  ",
        phone=" 1234567890 "
    )

    assert customer.full_name == "Updated Name"
    assert customer.phone == "1234567890"


# ==========================
# CUSTOMER RESPONSE TEST
# ==========================

def test_customer_response_from_attributes():
    customer_data = SimpleNamespace(
        id=1,
        full_name="John Smith",
        email="john@example.com",
        phone="1234567890",
        address="New York",
        agent_id=1,
        created_at=datetime.now(timezone.utc)
    )

    response = CustomerResponse.model_validate(customer_data)

    assert response.id == 1
    assert response.full_name == "John Smith"
    assert response.email == "john@example.com"
    assert response.phone == "1234567890"
    assert response.address == "New York"
    assert response.agent_id == 1


# ==========================
# WHITESPACE EDGE CASE TESTS
# ==========================

def test_customer_create_rejects_name_too_short_after_stripping():
    with pytest.raises(ValidationError):
        CustomerCreate(
            full_name=" a ",
            email="john@example.com",
            phone="1234567890"
        )


def test_customer_create_rejects_phone_too_short_after_stripping():
    with pytest.raises(ValidationError):
        CustomerCreate(
            full_name="John Smith",
            phone=" 123456 "
        )


def test_customer_update_rejects_name_too_short_after_stripping():
    with pytest.raises(ValidationError):
        CustomerUpdate(full_name=" a ")


def test_customer_update_rejects_phone_too_short_after_stripping():
    with pytest.raises(ValidationError):
        CustomerUpdate(phone=" 123456 ")


# ==========================
# EMAIL NORMALIZATION TEST
# ==========================

def test_customer_email_normalization():
    customer = CustomerCreate(
        full_name="John Smith",
        email="  JOHN@EXAMPLE.COM  ",
        phone="1234567890"
    )

    assert customer.email == "JOHN@example.com"
