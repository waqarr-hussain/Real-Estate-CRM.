
from sqlalchemy.orm import Session

from app.customer.customer_model import Customer
from app.customer.customer_schema import CustomerCreate, CustomerUpdate
from app.agent.agent_model import Agent
from app.db_transactions import commit_or_rollback


# 1. Create Customer
def create_customer(
    db: Session,
    customer_data: CustomerCreate,
    current_agent: Agent
):

    new_customer = Customer(
        full_name=customer_data.full_name,
        email=str(customer_data.email),
        phone=customer_data.phone,
        address=customer_data.address,
        agent_id=current_agent.id
    )

    db.add(new_customer)
    commit_or_rollback(db)
    db.refresh(new_customer)

    return new_customer


# 2. Get All Customers
def get_all_customers(
    db: Session,
    current_agent: Agent
):

    return db.query(Customer).filter(
        Customer.agent_id == current_agent.id
    ).all()


# 3. Get Customer By ID
def get_customer_by_id(
    db: Session,
    customer_id: int,
    current_agent: Agent
):

    return db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.agent_id == current_agent.id
    ).first()


# 4. Update Customer
def update_customer(
    db: Session,
    customer_id: int,
    customer_data: CustomerUpdate,
    current_agent: Agent
):

    customer = get_customer_by_id(
        db,
        customer_id,
        current_agent
    )

    if customer is None:
        return None

    update_data = customer_data.model_dump(
        exclude_unset=True
    )

    for key, value in update_data.items():
        setattr(customer, key, value)

    commit_or_rollback(db)
    db.refresh(customer)

    return customer

# 5. Delete Customer
def delete_customer(
    db: Session,
    customer_id: int,
    current_agent: Agent
):

    customer = get_customer_by_id(
        db,
        customer_id,
        current_agent
    )

    if customer is None:
        return None

    db.delete(customer)
    commit_or_rollback(db)

    return customer
