from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session


def commit_or_rollback(db: Session):
    """
    Commit database transaction.
    Rollback automatically if a SQLAlchemy error occurs.
    """

    try:
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        raise