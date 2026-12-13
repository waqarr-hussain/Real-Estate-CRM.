
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.properties.properties_schema import (
    PropertyCreate,
    PropertyUpdate,
    PropertyResponse
)


VALID_PROPERTY_TYPES = [
    "house",
    "apartment",
    "commercial",
    "plot"
]

VALID_PROPERTY_STATUSES = [
    "available",
    "sold",
    "rented",
    "pending"
]


# ==========================
# PROPERTY CREATE TESTS
# ==========================

def test_property_create_valid_data():
    property_data = PropertyCreate(
        title="Beautiful House",
        description="A nice family house",
        property_type="house",
        price=5000000,
        location="Lahore",
        status="available"
    )

    assert property_data.title == "Beautiful House"
    assert property_data.description == "A nice family house"
    assert property_data.property_type == "house"
    assert property_data.price == 5000000
    assert property_data.location == "Lahore"
    assert property_data.status == "available"


def test_property_create_rejects_client_supplied_agent_id():
    with pytest.raises(ValidationError):
        PropertyCreate(
            title="Beautiful House",
            property_type="house",
            price=5000000,
            location="Lahore",
            agent_id=1
        )


def test_property_create_rejects_short_title():
    with pytest.raises(ValidationError):
        PropertyCreate(
            title="A",
            property_type="house",
            price=5000000,
            location="Lahore"
        )


def test_property_create_rejects_invalid_property_type():
    with pytest.raises(ValidationError):
        PropertyCreate(
            title="Beautiful House",
            property_type="villa",
            price=5000000,
            location="Lahore"
        )


@pytest.mark.parametrize("property_type", VALID_PROPERTY_TYPES)
def test_property_create_accepts_all_valid_types(property_type):
    property_data = PropertyCreate(
        title="Beautiful Property",
        property_type=property_type,
        price=5000000,
        location="Lahore"
    )

    assert property_data.property_type == property_type


def test_property_create_rejects_invalid_status():
    with pytest.raises(ValidationError):
        PropertyCreate(
            title="Beautiful House",
            property_type="house",
            price=5000000,
            location="Lahore",
            status="pending_approval"
        )


@pytest.mark.parametrize("status", VALID_PROPERTY_STATUSES)
def test_property_create_accepts_all_valid_statuses(status):
    property_data = PropertyCreate(
        title="Beautiful House",
        property_type="house",
        price=5000000,
        location="Lahore",
        status=status
    )

    assert property_data.status == status


def test_property_create_default_status():
    property_data = PropertyCreate(
        title="Beautiful House",
        property_type="house",
        price=5000000,
        location="Lahore"
    )

    assert property_data.status == "available"


@pytest.mark.parametrize("price", [0, -100])
def test_property_create_rejects_invalid_price(price):
    with pytest.raises(ValidationError):
        PropertyCreate(
            title="Beautiful House",
            property_type="house",
            price=price,
            location="Lahore"
        )


def test_property_create_rejects_short_location():
    with pytest.raises(ValidationError):
        PropertyCreate(
            title="Beautiful House",
            property_type="house",
            price=5000000,
            location="A"
        )


def test_property_create_rejects_long_description():
    with pytest.raises(ValidationError):
        PropertyCreate(
            title="Beautiful House",
            description="A" * 501,
            property_type="house",
            price=5000000,
            location="Lahore"
        )


def test_property_create_optional_description():
    property_data = PropertyCreate(
        title="Beautiful House",
        property_type="house",
        price=5000000,
        location="Lahore"
    )

    assert property_data.description is None


def test_property_create_strips_whitespace():
    property_data = PropertyCreate(
        title="  Beautiful House  ",
        property_type="house",
        price=5000000,
        location="  Lahore  "
    )

    assert property_data.title == "Beautiful House"
    assert property_data.location == "Lahore"


def test_property_create_empty_description_becomes_none():
    property_data = PropertyCreate(
        title="Beautiful House",
        description="   ",
        property_type="house",
        price=5000000,
        location="Lahore"
    )

    assert property_data.description is None


# ==========================
# PROPERTY UPDATE TESTS
# ==========================

def test_property_update_valid_data():
    property_data = PropertyUpdate(
        title="Updated House",
        price=6000000
    )

    assert property_data.title == "Updated House"
    assert property_data.price == 6000000


def test_property_update_rejects_empty_update():
    with pytest.raises(ValidationError):
        PropertyUpdate()


def test_property_update_rejects_client_supplied_agent_id():
    with pytest.raises(ValidationError):
        PropertyUpdate(agent_id=1)


@pytest.mark.parametrize(
    "field",
    [
        "title",
        "property_type",
        "price",
        "location",
        "status"
    ]
)
def test_property_update_rejects_null_required_fields(field):
    with pytest.raises(ValidationError):
        PropertyUpdate(**{field: None})


def test_property_update_allows_null_description():
    property_data = PropertyUpdate(description=None)

    assert property_data.description is None


@pytest.mark.parametrize("property_type", VALID_PROPERTY_TYPES)
def test_property_update_accepts_all_valid_types(property_type):
    property_data = PropertyUpdate(property_type=property_type)

    assert property_data.property_type == property_type


def test_property_update_rejects_invalid_type():
    with pytest.raises(ValidationError):
        PropertyUpdate(property_type="villa")


@pytest.mark.parametrize("status", VALID_PROPERTY_STATUSES)
def test_property_update_accepts_all_valid_statuses(status):
    property_data = PropertyUpdate(status=status)

    assert property_data.status == status


def test_property_update_rejects_invalid_status():
    with pytest.raises(ValidationError):
        PropertyUpdate(status="unknown")


@pytest.mark.parametrize("price", [0, -100])
def test_property_update_rejects_invalid_price(price):
    with pytest.raises(ValidationError):
        PropertyUpdate(price=price)


def test_property_update_strips_whitespace():
    property_data = PropertyUpdate(
        title="  Updated House  ",
        location="  Lahore  "
    )

    assert property_data.title == "Updated House"
    assert property_data.location == "Lahore"


def test_property_update_empty_description_becomes_none():
    property_data = PropertyUpdate(description="   ")

    assert property_data.description is None


def test_property_update_allows_partial_update():
    property_data = PropertyUpdate(price=7000000)

    assert property_data.price == 7000000
    assert property_data.model_fields_set == {"price"}


# ==========================
# PROPERTY RESPONSE TEST
# ==========================

def test_property_response_from_attributes():
    property_data = SimpleNamespace(
        id=1,
        title="Beautiful House",
        description="Family house",
        property_type="house",
        price=5000000,
        location="Lahore",
        status="available",
        agent_id=1,
        created_at=datetime.now(timezone.utc)
    )

    response = PropertyResponse.model_validate(property_data)

    assert response.id == 1
    assert response.title == "Beautiful House"
    assert response.description == "Family house"
    assert response.property_type == "house"
    assert response.price == 5000000
    assert response.location == "Lahore"
    assert response.status == "available"
    assert response.agent_id == 1


# ==========================
# WHITESPACE EDGE CASE TESTS
# ==========================

def test_property_create_rejects_short_title_after_stripping():
    with pytest.raises(ValidationError):
        PropertyCreate(
            title=" a ",
            property_type="house",
            price=5000000,
            location="Lahore"
        )


def test_property_create_rejects_short_location_after_stripping():
    with pytest.raises(ValidationError):
        PropertyCreate(
            title="Beautiful House",
            property_type="house",
            price=5000000,
            location=" a "
        )


def test_property_update_rejects_short_title_after_stripping():
    with pytest.raises(ValidationError):
        PropertyUpdate(title=" a ")


def test_property_update_rejects_short_location_after_stripping():
    with pytest.raises(ValidationError):
        PropertyUpdate(location=" a ")
