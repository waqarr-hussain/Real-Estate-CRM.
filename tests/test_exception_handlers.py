import asyncio

from types import SimpleNamespace
from unittest.mock import MagicMock

from fastapi import FastAPI
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.exception_handlers import register_exception_handlers


# Create isolated FastAPI application
app = FastAPI()

register_exception_handlers(app)

request = MagicMock()


class FakeDatabaseError(Exception):

    def __init__(self, message, constraint_name=None, sqlstate=None):
        super().__init__(message)

        self.diag = SimpleNamespace(
            constraint_name=constraint_name
        )

        self.sqlstate = sqlstate


def create_integrity_error(
    message,
    constraint_name=None,
    sqlstate=None
):

    original_error = FakeDatabaseError(
        message,
        constraint_name,
        sqlstate
    )

    return IntegrityError(
        "SQL statement",
        {},
        original_error
    )


def get_handler(exception_type):
    return app.exception_handlers[exception_type]


# TEST 1: Duplicate agent email
def test_duplicate_agent_email_returns_409():

    handler = get_handler(IntegrityError)

    exc = create_integrity_error(
        "Duplicate agent email",
        constraint_name="ix_agents_email"
    )

    response = asyncio.run(handler(request, exc))

    assert response.status_code == 409
    assert response.body == (
        b'{"detail":"Agent email already exists"}'
    )


# TEST 2: Duplicate customer email
def test_duplicate_customer_email_returns_409():

    handler = get_handler(IntegrityError)

    exc = create_integrity_error(
        "Duplicate customer email",
        constraint_name="ix_customers_email"
    )

    response = asyncio.run(handler(request, exc))

    assert response.status_code == 409
    assert response.body == (
        b'{"detail":"Customer email already exists"}'
    )


# TEST 3: Invalid agent foreign key
def test_invalid_agent_id_returns_400():

    handler = get_handler(IntegrityError)

    exc = create_integrity_error(
        "Foreign key violation",
        constraint_name="customers_agent_id_fkey",
        sqlstate="23503"
    )

    response = asyncio.run(handler(request, exc))

    assert response.status_code == 400
    assert response.body == (
        b'{"detail":"Invalid agent_id. Agent does not exist"}'
    )


# TEST 4: Deleting referenced agent
def test_deleting_referenced_agent_returns_409():

    handler = get_handler(IntegrityError)

    exc = create_integrity_error(
        "Update or delete violates foreign key constraint: "
        "still referenced by customers",
        constraint_name="customers_agent_id_fkey",
        sqlstate="23503"
    )

    response = asyncio.run(handler(request, exc))

    assert response.status_code == 409
    assert response.body == (
        b'{"detail":"Cannot delete agent because related records exist"}'
    )


# TEST 5: Unknown integrity error
def test_unknown_integrity_error_returns_409():

    handler = get_handler(IntegrityError)

    exc = create_integrity_error(
        "Unknown database constraint violation"
    )

    response = asyncio.run(handler(request, exc))

    assert response.status_code == 409
    assert response.body == (
        b'{"detail":"Database constraint conflict"}'
    )


# TEST 6: Unexpected SQLAlchemy error
def test_unexpected_database_error_returns_500():

    handler = get_handler(SQLAlchemyError)

    exc = SQLAlchemyError(
        "Unexpected database failure"
    )

    response = asyncio.run(handler(request, exc))

    assert response.status_code == 500
    assert response.body == (
        b'{"detail":"Internal database error"}'
    )
