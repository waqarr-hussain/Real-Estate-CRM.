
from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator
)


PropertyType = Literal[
    "house",
    "apartment",
    "commercial",
    "plot"
]

PropertyStatus = Literal[
    "available",
    "sold",
    "rented",
    "pending"
]


# CREATE PROPERTY
class PropertyCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=2, max_length=150)

    description: str | None = Field(
        default=None,
        max_length=500
    )

    property_type: PropertyType

    price: int = Field(gt=0)

    location: str = Field(
        min_length=2,
        max_length=255
    )

    status: PropertyStatus = "available"

    @field_validator("title", "location")
    @classmethod
    def validate_text_fields(cls, value, info):

        value = value.strip()

        if len(value) < 2:
            raise ValueError(
                f"{info.field_name} must be at least 2 characters"
            )

        return value

    @field_validator("description")
    @classmethod
    def validate_description(cls, value):

        if value is not None:
            value = value.strip()

            if not value:
                return None

        return value


# UPDATE PROPERTY
class PropertyUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    description: str | None = Field(
        default=None,
        max_length=500
    )

    property_type: PropertyType | None = None

    price: int | None = Field(default=None, gt=0)

    location: str | None = Field(
        default=None,
        min_length=2,
        max_length=255
    )

    status: PropertyStatus | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_explicit_null(cls, data):

        if isinstance(data, dict):

            required_fields = (
                "title",
                "property_type",
                "price",
                "location",
                "status"
            )

            for field in required_fields:

                if field in data and data[field] is None:
                    raise ValueError(
                        f"{field} cannot be null"
                    )

        return data

    @field_validator("title", "location")
    @classmethod
    def validate_update_text(cls, value, info):

        if value is not None:

            value = value.strip()

            if len(value) < 2:
                raise ValueError(
                    f"{info.field_name} must be at least 2 characters"
                )

        return value

    @field_validator("description")
    @classmethod
    def validate_update_description(cls, value):

        if value is not None:

            value = value.strip()

            if not value:
                return None

        return value

    @model_validator(mode="after")
    def prevent_empty_update(self):

        if not self.model_fields_set:
            raise ValueError(
                "At least one field is required for update"
            )

        return self


# PROPERTY RESPONSE
class PropertyResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    property_type: str
    price: int
    location: str
    status: str
    agent_id: int
    created_at: datetime
