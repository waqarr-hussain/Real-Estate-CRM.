
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.agent.agent_model import Agent
from app.auth.auth_schema import AgentRegister, AgentLogin
from app.auth.security import (
    hash_password,
    verify_password,
    create_access_token
)
from app.db_transactions import commit_or_rollback


def register_agent(db: Session, agent_data: AgentRegister):

    # 1. Check duplicate email
    existing_agent = db.query(Agent).filter(
        Agent.email == str(agent_data.email).lower()
    ).first()

    if existing_agent:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # 2. Hash password
    hashed_password = hash_password(agent_data.password)

    # 3. Create new agent
    new_agent = Agent(
        full_name=agent_data.full_name,
        email=str(agent_data.email).lower(),
        hashed_password=hashed_password,
        phone=agent_data.phone,
        license_number=agent_data.license_number
    )

    # 4. Save agent in database
    db.add(new_agent)

    try:
        commit_or_rollback(db)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or license number already exists"
        )

    # 5. Refresh database object
    db.refresh(new_agent)

    return new_agent


def login_agent(db: Session, login_data: AgentLogin):

    # 1. Find agent by email
    agent = db.query(Agent).filter(
        Agent.email == str(login_data.email).lower()
    ).first()

    # 2. Check agent and password
    if (
        not agent
        or not agent.hashed_password
        or not verify_password(
            login_data.password,
            agent.hashed_password
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 3. Generate JWT token
    access_token = create_access_token(
        data={"sub": str(agent.id)}
    )

    # 4. Return token
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
