from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.agent.agent_model import Agent
from app.customer.customer_model import Customer
from app.lead.lead_model import Lead
from app.properties.properties_model import Property
from app.agent.agent_schema import AgentCreate, AgentUpdate
from app.db_transactions import commit_or_rollback


# 1. Create Agent
def create_agent(db: Session, agent_data: AgentCreate):

    new_agent = Agent(
        full_name=agent_data.full_name,
        email=str(agent_data.email),
        phone=agent_data.phone,
        license_number=agent_data.license_number
    )

    db.add(new_agent)
    commit_or_rollback(db)
    db.refresh(new_agent)

    return new_agent


# 2. Get All Agents
def get_all_agents(db: Session):

    return db.query(Agent).all()


# 3. Get Agent By ID
def get_agent_by_id(db: Session, agent_id: int):

    return db.query(Agent).filter(
        Agent.id == agent_id
    ).first()


# 4. Update Agent
def update_agent(
    db: Session,
    agent_id: int,
    agent_data: AgentUpdate
):

    agent = get_agent_by_id(db, agent_id)

    if agent is None:
        return None

    update_data = agent_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(agent, key, value)

    commit_or_rollback(db)
    db.refresh(agent)

    return agent


# 5. Delete Agent
def delete_agent(db: Session, agent_id: int):

    agent = get_agent_by_id(db, agent_id)

    if agent is None:
        return None

    # Check related Customers
    has_customers = db.query(Customer.id).filter(
        Customer.agent_id == agent_id
    ).first()

    # Check related Leads
    has_leads = db.query(Lead.id).filter(
        Lead.agent_id == agent_id
    ).first()

    # Check related Properties
    has_properties = db.query(Property.id).filter(
        Property.agent_id == agent_id
    ).first()

    if has_customers or has_leads or has_properties:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete agent because related records exist"
        )

    db.delete(agent)
    commit_or_rollback(db)

    return agent
