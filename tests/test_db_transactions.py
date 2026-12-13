
import pytest

from unittest.mock import MagicMock
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db_transactions import commit_or_rollback


# Test 1: Successful commit
def test_commit_or_rollback_success():

    db = MagicMock(spec=Session)

    commit_or_rollback(db)

    db.commit.assert_called_once()
    db.rollback.assert_not_called()


# Test 2: Failed commit triggers rollback
def test_commit_or_rollback_rolls_back_on_sqlalchemy_error():

    db = MagicMock(spec=Session)

    error = SQLAlchemyError("Forced database commit failure")

    db.commit.side_effect = error

    with pytest.raises(SQLAlchemyError) as exc_info:
        commit_or_rollback(db)

    # Verify original exception is re-raised
    assert exc_info.value is error

    # Verify rollback was executed
    db.rollback.assert_called_once()

    # Verify commit was attempted
    db.commit.assert_called_once()
