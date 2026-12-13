
from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator
)


LeadStatus = Literal[
    "new",
    "contacted",
    "qualified",
    "lost"
]


# CREATE LEAD
class LeadCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    phone: str = Field(
        min_length=7,
        max_length=20
    )

    status: LeadStatus = "new"

    source: str | None = Field(
        default=None,
        max_length=100
    )

    @field_validator("full_name", "phone")
    @classmethod
    def validate_text_fields(cls, value, info):

        value = value.strip()

        minimum_length = (
            2 if info.field_name == "full_name" else 7
        )

        if len(value) < minimum_length:
            raise ValueError(
                f"{info.field_name} must be at least "
                f"{minimum_length} characters"
            )

        return value

    @field_validator("source")
    @classmethod
    def validate_source(cls, value):

        if value is not None:
            value = value.strip()

            if not value:
                return None

        return value


# UPDATE LEAD INFORMATION
class LeadUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    email: EmailStr | None = None

    phone: str | None = Field(
        default=None,
        min_length=7,
        max_length=20
    )

    source: str | None = Field(
        default=None,
        max_length=100
    )

    @model_validator(mode="before")
    @classmethod
    def reject_explicit_null(cls, data):

        if isinstance(data, dict):

            required_fields = (
                "full_name",
                "email",
                "phone"
            )

            for field in required_fields:

                if field in data and data[field] is None:
                    raise ValueError(
                        f"{field} cannot be null"
                    )

        return data

    @field_validator("full_name", "phone")
    @classmethod
    def validate_update_fields(cls, value, info):

        if value is not None:

            value = value.strip()

            minimum_length = (
                2 if info.field_name == "full_name" else 7
            )

            if len(value) < minimum_length:
                raise ValueError(
                    f"{info.field_name} must be at least "
                    f"{minimum_length} characters"
                )

        return value

    @field_validator("source")
    @classmethod
    def validate_update_source(cls, value):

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


# UPDATE LEAD STATUS
class LeadStatusUpdate(BaseModel):

    status: LeadStatus


# LEAD RESPONSE
class LeadResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    phone: str
    status: str
    source: str | None
    agent_id: int
    created_at: datetime
