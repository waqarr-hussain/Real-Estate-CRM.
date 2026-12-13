
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.agent.agent_model import Agent
from app.auth.auth_dependencies import get_current_agent

from app.properties.properties_schema import (
    PropertyCreate,
    PropertyUpdate,
    PropertyResponse
)

from app.properties import properties_services


router = APIRouter(
    prefix="/properties",
    tags=["Properties"]
)


# CREATE PROPERTY
@router.post(
    "/",
    response_model=PropertyResponse,
    status_code=status.HTTP_201_CREATED
)
def create_property(
    property_data: PropertyCreate,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):

    return properties_services.create_property(
        db,
        property_data,
        current_agent
    )


# GET ALL PROPERTIES
@router.get(
    "/",
    response_model=list[PropertyResponse]
)
def get_all_properties(
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):

    return properties_services.get_all_properties(
        db,
        current_agent
    )


# GET PROPERTY BY ID
@router.get(
    "/{property_id}",
    response_model=PropertyResponse
)
def get_property_by_id(
    property_id: int,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):

    property = properties_services.get_property_by_id(
        db,
        property_id,
        current_agent
    )

    if property is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )

    return property


# UPDATE PROPERTY
@router.put(
    "/{property_id}",
    response_model=PropertyResponse
)
def update_property(
    property_id: int,
    property_data: PropertyUpdate,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):

    property = properties_services.update_property(
        db,
        property_id,
        property_data,
        current_agent
    )

    if property is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )

    return property


# DELETE PROPERTY
@router.delete("/{property_id}")
def delete_property(
    property_id: int,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):

    property = properties_services.delete_property(
        db,
        property_id,
        current_agent
    )

    if property is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )

    return {
        "message": "Property deleted successfully",
        "property_id": property_id
    }
