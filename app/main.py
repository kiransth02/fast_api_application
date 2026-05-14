from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.db.database import init_db
from app.logger import get_logger
from app.router.router import counts_router, router as customer_router

logger = get_logger("app.main")

app = FastAPI(title="Customer API")


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    logger.info("Application startup complete")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    logger.warning("Validation error for %s: %s", request.url.path, exc.errors())
    return JSONResponse(status_code=422, content={"detail": exc.errors()})


app.include_router(customer_router)
app.include_router(counts_router)
