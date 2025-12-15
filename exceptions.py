from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError, OperationalError, ProgrammingError, DataError
import logging

logger = logging.getLogger(__name__)

# --- Integrity Error Handler (Unique constraint, foreign key, etc.) ---
async def integrity_error_handler(request: Request, exc: IntegrityError):
    error_message = str(exc.orig)
    
    print(error_message)

    if "Duplicate entry" in error_message or "1062" in error_message:
        # Extract duplicate field dynamically (optional)
        try:
            duplicate_value = error_message.split("'")[1]
            field = error_message.split("'")[-2].split('.')[-1]
            return JSONResponse(
                status_code=400,
                content={
                    "status": False,
                    "message": f"{field.capitalize()} '{duplicate_value}' already exists"
                },
            )
        except Exception:
            return JSONResponse(
                status_code=400,
                content={
                    "status": False,
                    "message": "Duplicate entry found"
                },
            )

    return JSONResponse(
        status_code=400,
        content={
            "status": False,
            "message": "Database integrity constraint violated"
        },
    )


# --- Operational Error Handler (DB connection, network, etc.) ---
async def operational_error_handler(request: Request, exc: OperationalError):
    logger.error(f"OperationalError: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "status": False,
            "message": "Database connection or operation failed"
        },
    )


# --- Programming Error Handler (SQL syntax, invalid table/column, etc.) ---
async def programming_error_handler(request: Request, exc: ProgrammingError):
    logger.error(f"ProgrammingError: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "status": False,
            "message": "Database programming error occurred"
        },
    )


# --- Data Error Handler (invalid datatype, overflow, etc.) ---
async def data_error_handler(request: Request, exc: DataError):
    logger.error(f"DataError: {exc}")
    return JSONResponse(
        status_code=400,
        content={
            "status": False,
            "message": "Invalid or out-of-range data value"
        },
    )


# --- HTTP Exception Handler (Custom FastAPI HTTP errors) ---
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"HTTPException: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": False,
            "message": exc.detail
        },
    )


# --- Generic Exception Handler (Unexpected Errors) ---
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unexpected error: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "status": False,
            "message": "An unexpected server error occurred"
        },
    )

# --- Validation Exception Handler (Pydantic Validations) ---
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Get first error only (you can modify to show all)
    first_error = exc.errors()[0]
    loc = first_error.get("loc", [])
    msg = first_error.get("msg", "Validation error")

    # Remove 'body' prefix if present
    field = loc[-1] if loc and loc[0] == "body" else ".".join(str(x) for x in loc)

    return JSONResponse(
        status_code=422,
        content={
            "status": False,
            "message": f"{field.capitalize()}: {msg}"
        },
    )