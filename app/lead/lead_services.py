from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.lead.lead_model import Lead
from app.customer.customer_model import Customer
from app.lead.lead_schema import (
    LeadCreate,
    LeadUpdate,
    LeadStatusUpdate
)
from app.agent.agent_model import Agent
from app.db_transactions import commit_or_rollback


# Allowed Lead Status Transitions
ALLOWED_STATUS_TRANSITIONS = {
    "new": ["contacted", "lost"],
    "contacted": ["qualified", "lost"],
    "qualified": ["lost"],
    "lost": ["contacted"],
    "converted": []
}


# 1. Create Lead
def create_lead(
    db: Session,
    lead_data: LeadCreate,
    current_agent: Agent
):

    new_lead = Lead(
        full_name=lead_data.full_name,
        email=str(lead_data.email),
        phone=lead_data.phone,
        status=lead_data.status,
        source=lead_data.source,
        agent_id=current_agent.id
    )

    db.add(new_lead)
    commit_or_rollback(db)
    db.refresh(new_lead)

    return new_lead


# 2. Get All Leads
def get_all_leads(
    db: Session,
    current_agent: Agent
):

    return db.query(Lead).filter(
        Lead.agent_id == current_agent.id
    ).all()


# 3. Get Lead By ID
def get_lead_by_id(
    db: Session,
    lead_id: int,
    current_agent: Agent
):

    return db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.agent_id == current_agent.id
    ).first()


# 4. Update Lead Information
def update_lead(
    db: Session,
    lead_id: int,
    lead_data: LeadUpdate,
    current_agent: Agent
):

    lead = get_lead_by_id(
        db,
        lead_id,
        current_agent
    )

    if lead is None:
        return None

    update_data = lead_data.model_dump(
        exclude_unset=True
    )

    for key, value in update_data.items():
        setattr(lead, key, value)

    commit_or_rollback(db)
    db.refresh(lead)

    return lead


# 5. Update Lead Status
def update_lead_status(
    db: Session,
    lead_id: int,
    status_data: LeadStatusUpdate,
    current_agent: Agent
):

    lead = get_lead_by_id(
        db,
        lead_id,
        current_agent
    )

    if lead is None:
        return None

    current_status = lead.status
    new_status = status_data.status

    allowed_statuses = ALLOWED_STATUS_TRANSITIONS[current_status]

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Cannot change lead status from "
                f"'{current_status}' to '{new_status}'"
            )
        )

    lead.status = new_status

    commit_or_rollback(db)
    db.refresh(lead)

    return lead


# 6. Delete Lead
def delete_lead(
    db: Session,
    lead_id: int,
    current_agent: Agent
):

    lead = get_lead_by_id(
        db,
        lead_id,
        current_agent
    )

    if lead is None:
        return None

    db.delete(lead)
    commit_or_rollback(db)

    return lead


# 7. Convert Qualified Lead Into Customer
def convert_lead_to_customer(
    db: Session,
    lead_id: int,
    current_agent: Agent
):

    try:
        lead = db.query(Lead).filter(
            Lead.id == lead_id,
            Lead.agent_id == current_agent.id
        ).with_for_update().first()

        if lead is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lead not found"
            )

        if lead.status != "qualified":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only qualified leads can be converted"
            )

        existing_customer = db.query(Customer).filter(
            Customer.lead_id == lead.id
        ).first()

        if existing_customer:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Lead has already been converted"
            )

        new_customer = Customer(
            full_name=lead.full_name,
            email=lead.email,
            phone=lead.phone,
            agent_id=current_agent.id,
            lead_id=lead.id
        )

        db.add(new_customer)
        lead.status = "converted"

        commit_or_rollback(db)

        db.refresh(new_customer)

        return new_customer

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Lead conversion conflict"
        )

    except SQLAlchemyError:
        db.rollback()
        raise
