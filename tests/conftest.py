import pytest

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config import DB_NAME
from app.database import engine
from app.dependencies import get_db
from app.main import app


# Database safety check
if DB_NAME != "real_estate_test_db":
    raise RuntimeError(
        "API tests are allowed only on real_estate_test_db"
    )


@pytest.fixture
def db_session():

    # Open database connection
    connection = engine.connect()

    # Start outer transaction
    transaction = connection.begin()

    # Create session using nested savepoints
    session = Session(
        bind=connection,
        autoflush=False,
        autocommit=False,
        join_transaction_mode="create_savepoint"
    )

    try:
        yield session

    finally:
        session.close()

        # Rollback all test database changes
        if transaction.is_active:
            transaction.rollback()

        connection.close()


@pytest.fixture
def client(db_session):

    # Preserve existing dependency overrides
    original_overrides = app.dependency_overrides.copy()

    # Replace application database dependency
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        # Restore original dependency overrides
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)
