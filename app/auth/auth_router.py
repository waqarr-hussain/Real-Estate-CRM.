
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.auth.auth_schema import AgentRegister, AgentLogin
from app.auth.auth_services import register_agent, login_agent
from app.auth.auth_dependencies import get_current_agent

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED
)
def register(
    agent_data: AgentRegister,
    db: Session = Depends(get_db)
):
    new_agent = register_agent(db, agent_data)

    return {
        "message": "Agent registered successfully",
        "agent": {
            "id": new_agent.id,
            "full_name": new_agent.full_name,
            "email": new_agent.email,
            "phone": new_agent.phone,
            "license_number": new_agent.license_number
        }
    }
@router.post(
    "/login",
    status_code=status.HTTP_200_OK
)
def login(
    login_data: AgentLogin,
    db: Session = Depends(get_db)
):
    token = login_agent(db, login_data)

    return token

@router.get("/me")
def get_my_profile(
    current_agent = Depends(get_current_agent)
):
    return {
        "message": "Authentication successful",
        "agent": {
            "id": current_agent.id,
            "full_name": current_agent.full_name,
            "email": current_agent.email
        }
    }