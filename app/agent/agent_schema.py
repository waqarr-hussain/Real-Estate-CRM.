from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator
)


# CREATE AGENT
class AgentCreate(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    phone: str = Field(
        min_length=7,
        max_length=20
    )

    license_number: str | None = Field(
        default=None,
        min_length=3,
        max_length=50
    )

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value):

        value = value.strip()

        if len(value) < 2 or len(value) > 100:
            raise ValueError(
                "Full name must be between 2 and 100 characters"
            )

        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):

        value = value.strip()

        if len(value) < 7 or len(value) > 20:
            raise ValueError(
                "Phone must be between 7 and 20 characters"
            )

        return value

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):

        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("license_number")
    @classmethod
    def validate_license(cls, value):

        if value is not None:

            value = value.strip()

            if not value:
                return None

            if len(value) < 3 or len(value) > 50:
                raise ValueError(
                    "License number must be between 3 and 50 characters"
                )

        return value


# UPDATE AGENT
class AgentUpdate(BaseModel):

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

    license_number: str | None = Field(
        default=None,
        min_length=3,
        max_length=50
    )

    @model_validator(mode="before")
    @classmethod
    def reject_explicit_null(cls, data):

        if isinstance(data, dict):

            for field in ("full_name", "email", "phone"):

                if field in data and data[field] is None:
                    raise ValueError(
                        f"{field} cannot be null"
                    )

        return data

    @field_validator("full_name")
    @classmethod
    def validate_update_name(cls, value):

        if value is not None:

            value = value.strip()

            if len(value) < 2 or len(value) > 100:
                raise ValueError(
                    "Full name must be between 2 and 100 characters"
                )

        return value

    @field_validator("phone")
    @classmethod
    def validate_update_phone(cls, value):

        if value is not None:

            value = value.strip()

            if len(value) < 7 or len(value) > 20:
                raise ValueError(
                    "Phone must be between 7 and 20 characters"
                )

        return value

    @field_validator("email", mode="before")
    @classmethod
    def normalize_update_email(cls, value):

        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("license_number")
    @classmethod
    def validate_update_license(cls, value):

        if value is not None:

            value = value.strip()

            if not value:
                return None

            if len(value) < 3 or len(value) > 50:
                raise ValueError(
                    "License number must be between 3 and 50 characters"
                )

        return value

    @model_validator(mode="after")
    def prevent_empty_update(self):

        if not self.model_fields_set:
            raise ValueError(
                "At least one field is required for update"
            )

        return self


# AGENT RESPONSE
class AgentResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    phone: str
    license_number: str | None
    created_at: datetime
