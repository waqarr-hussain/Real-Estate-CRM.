
from sqlalchemy.orm import Session

from app.properties.properties_model import Property
from app.properties.properties_schema import (
    PropertyCreate,
    PropertyUpdate
)
from app.agent.agent_model import Agent
from app.db_transactions import commit_or_rollback


# CREATE PROPERTY
def create_property(
    db: Session,
    property_data: PropertyCreate,
    current_agent: Agent
):

    new_property = Property(
        **property_data.model_dump(),
        agent_id=current_agent.id
    )

    db.add(new_property)
    commit_or_rollback(db)
    db.refresh(new_property)

    return new_property


# GET ALL PROPERTIES
def get_all_properties(
    db: Session,
    current_agent: Agent
):

    return db.query(Property).filter(
        Property.agent_id == current_agent.id
    ).all()


# GET PROPERTY BY ID
def get_property_by_id(
    db: Session,
    property_id: int,
    current_agent: Agent
):

    return db.query(Property).filter(
        Property.id == property_id,
        Property.agent_id == current_agent.id
    ).first()


# UPDATE PROPERTY
def update_property(
    db: Session,
    property_id: int,
    property_data: PropertyUpdate,
    current_agent: Agent
):

    property = get_property_by_id(
        db,
        property_id,
        current_agent
    )

    if property is None:
        return None

    update_data = property_data.model_dump(
        exclude_unset=True
    )

    for key, value in update_data.items():
        setattr(property, key, value)

    commit_or_rollback(db)
    db.refresh(property)

    return property


# DELETE PROPERTY
def delete_property(
    db: Session,
    property_id: int,
    current_agent: Agent
):

    property = get_property_by_id(
        db,
        property_id,
        current_agent
    )

    if property is None:
        return None

    db.delete(property)
    commit_or_rollback(db)

    return property
