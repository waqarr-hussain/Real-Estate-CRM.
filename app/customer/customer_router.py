
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.agent.agent_model import Agent

from app.auth.auth_dependencies import get_current_agent

from app.customer.customer_schema import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse
)

from app.customer.customer_services import (
    create_customer,
    get_all_customers,
    get_customer_by_id,
    update_customer,
    delete_customer
)


router = APIRouter(
    prefix="/customers",
    tags=["Customers"]
)


# 1. Create Customer
@router.post(
    "/",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED
)
def create_customer_route(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):

    return create_customer(
        db,
        customer_data,
        current_agent
    )


# 2. Get All Customers
@router.get(
    "/",
    response_model=list[CustomerResponse]
)
def list_customers(
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):

    return get_all_customers(
        db,
        current_agent
    )


# 3. Get Customer By ID
@router.get(
    "/{customer_id}",
    response_model=CustomerResponse
)
def get_customer_route(
    customer_id: int,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):

    customer = get_customer_by_id(
        db,
        customer_id,
        current_agent
    )

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    return customer


# 4. Update Customer
@router.put(
    "/{customer_id}",
    response_model=CustomerResponse
)
def update_customer_route(
    customer_id: int,
    customer_data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):

    customer = update_customer(
        db,
        customer_id,
        customer_data,
        current_agent
    )

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    return customer


# 5. Delete Customer
@router.delete("/{customer_id}")
def delete_customer_route(
    customer_id: int,
    db: Session = Depends(get_db),
    current_agent: Agent = Depends(get_current_agent)
):

    customer = delete_customer(
        db,
        customer_id,
        current_agent
    )

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    return {
        "message": "Customer deleted successfully"
    }
