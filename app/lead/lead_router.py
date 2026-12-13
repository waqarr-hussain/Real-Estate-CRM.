from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.auth.auth_dependencies import get_current_agent
from app.agent.agent_model import Agent

from app.lead.lead_schema import (
    LeadCreate,
    LeadUpdate,
    LeadStatusUpdate,
    LeadResponse
)

from app.customer.customer_schema import CustomerResponse

from app.lead.lead_services import (
    create_lead,
    get_all_leads,
    get_lead_by_id,
    update_lead,
    update_lead_status,
    delete_lead,
    convert_lead_to_customer
)


router = APIRouter(
    prefix="/leads",
    tags=["Leads"]
)


# 1. Create Lead
@router.post(
    "/",
    response_model=LeadResponse,
    status_code=status.HTTP_201_CREATED
)
def create_lead_route(
    lead_data: LeadCreate,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):
    return create_lead(db, lead_data, current_agent)


# 2. Get All Leads
@router.get("/", response_model=list[LeadResponse])
def list_leads(
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):
    return get_all_leads(db, current_agent)


# 3. Get Lead By ID
@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead_route(
    lead_id: int,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):
    lead = get_lead_by_id(db, lead_id, current_agent)

    if lead is None:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    return lead


# 4. Update Lead Information
@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead_route(
    lead_id: int,
    lead_data: LeadUpdate,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):
    lead = update_lead(
        db, lead_id, lead_data, current_agent
    )

    if lead is None:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    return lead


# 5. Update Lead Status
@router.patch("/{lead_id}/status", response_model=LeadResponse)
def update_lead_status_route(
    lead_id: int,
    status_data: LeadStatusUpdate,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):
    lead = update_lead_status(
        db, lead_id, status_data, current_agent
    )

    if lead is None:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    return lead


# 6. Delete Lead
@router.delete("/{lead_id}")
def delete_lead_route(
    lead_id: int,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):
    lead = delete_lead(db, lead_id, current_agent)

    if lead is None:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    return {"message": "Lead deleted successfully"}


# 7. Convert Lead Into Customer
@router.post(
    "/{lead_id}/convert",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED
)
def convert_lead_route(
    lead_id: int,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):
    return convert_lead_to_customer(
        db,
        lead_id,
        current_agent
    )
