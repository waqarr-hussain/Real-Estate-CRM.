
import logging

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


logger = logging.getLogger(__name__)


UNIQUE_CONSTRAINTS = {
    "ix_agents_email": "Agent email already exists",
    "agents_license_number_key": "Agent license number already exists",
    "ix_customers_email": "Customer email already exists",
}


FOREIGN_KEY_CONSTRAINTS = {
    "customers_agent_id_fkey",
    "leads_agent_id_fkey",
    "properties_agent_id_fkey",
}


def register_exception_handlers(app: FastAPI):

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request, exc):

        original_error = exc.orig
        diagnostics = getattr(original_error, "diag", None)

        constraint_name = getattr(
            diagnostics,
            "constraint_name",
            None
        )

        sqlstate = getattr(
            original_error,
            "sqlstate",
            None
        )

        if constraint_name in UNIQUE_CONSTRAINTS:
            return JSONResponse(
                status_code=409,
                content={
                    "detail": UNIQUE_CONSTRAINTS[constraint_name]
                }
            )

        # PostgreSQL foreign-key violation
        if sqlstate == "23503":

            error_text = str(original_error).lower()

            if "delete" in error_text or "still referenced" in error_text:
                return JSONResponse(
                    status_code=409,
                    content={
                        "detail": "Cannot delete agent because related records exist"
                    }
                )

            return JSONResponse(
                status_code=400,
                content={
                    "detail": "Invalid agent_id. Agent does not exist"
                }
            )
        logger.error(
              "DB DIAGNOSTIC | constraint=%s | sqlstate=%s | error=%s",
                constraint_name,
                 getattr(original_error, "sqlstate", None),
                 str(original_error)
             )

        return JSONResponse(
            status_code=409,
            content={
                "detail": "Database constraint conflict"
            }
        )

    @app.exception_handler(SQLAlchemyError)
    async def database_error_handler(request, exc):

        logger.exception("Unexpected database error")

        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal database error"
            }
        )
