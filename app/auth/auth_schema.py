
from pydantic import BaseModel, EmailStr, Field, field_validator


class AgentRegister(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )

    phone: str = Field(
        min_length=7,
        max_length=20
    )

    license_number: str | None = Field(
        default=None,
        min_length=3,
        max_length=50
    )

    @field_validator("full_name", "phone")
    @classmethod
    def strip_whitespace(cls, value):
        return value.strip()

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if value != value.strip():
            raise ValueError("Password cannot start or end with whitespace")
        return value

    @field_validator("license_number")
    @classmethod
    def normalize_license(cls, value):
        if value is not None:
            value = value.strip()
            if not value:
                return None
        return value

class AgentLogin(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if value != value.strip():
            raise ValueError(
                "Password cannot start or end with whitespace"
            )
        return value
