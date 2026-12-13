
from fastapi import FastAPI

# Import all database models
from app.agent.agent_model import Agent
from app.customer.customer_model import Customer
from app.lead.lead_model import Lead
from app.properties.properties_model import Property

# Import routers
from app.agent.agent_router import router as agent_router
from app.customer.customer_router import router as customer_router
from app.lead.lead_router import router as lead_router
from app.properties.properties_router import router as properties_router
from app.auth.auth_router import router as auth_router

# Import exception handler registration
from app.exception_handlers import register_exception_handlers


app = FastAPI(
    title="Real Estate CRM API",
    description="Backend API for Real Estate Management System",
    version="1.0.0"
)


# Register centralized exception handlers
register_exception_handlers(app)


# Register routers
app.include_router(agent_router)
app.include_router(customer_router)
app.include_router(lead_router)
app.include_router(properties_router)
app.include_router(auth_router)


@app.get("/", tags=["Root"])
def home():
    return {
        "message": "Welcome to Real Estate CRM API"
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy"
    }
