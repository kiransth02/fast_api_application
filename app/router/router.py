from __future__ import annotations

import asyncio
import time
from typing import Callable

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app import crud
from app.db.database import get_db
from app.logger import get_logger
from app.schemas.schemas import CustomerCreate, CustomerOut, CustomerUpdate

router = APIRouter(prefix="/customers", tags=["customers"])
counts_router = APIRouter(tags=["counts"])
logger = get_logger("app.router")


@router.get("/", response_model=list[CustomerOut])
def list_customers(
    skip: int = 0, limit: int = 10, db: Session = Depends(get_db)
) -> list[CustomerOut]:
    logger.info("GET /customers skip=%s limit=%s", skip, limit)
    return crud.get_customers(db, skip=skip, limit=limit)


@router.get("/count")
def count_customers(db: Session = Depends(get_db)) -> dict[str, int]:
    return _count_endpoint("/customers/count", "customers", crud.count_customers, db)


@router.get("/{customer_number}", response_model=CustomerOut)
def read_customer(
    customer_number: int, db: Session = Depends(get_db)
) -> CustomerOut:
    logger.info("GET /customers/%s", customer_number)
    customer = crud.get_customer(db, customer_number)
    if not customer:
        logger.warning("Customer not found: %s", customer_number)
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.post("/", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def create_customer(
    customer_in: CustomerCreate, db: Session = Depends(get_db)
) -> CustomerOut:
    logger.info("POST /customers")
    return crud.create_customer(db, customer_in)


@router.put("/{customer_number}", response_model=CustomerOut)
def update_customer(
    customer_number: int, customer_in: CustomerUpdate, db: Session = Depends(get_db)
) -> CustomerOut:
    logger.info("PUT /customers/%s", customer_number)
    customer = crud.update_customer(db, customer_number, customer_in)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.delete("/{customer_number}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(
    customer_number: int, db: Session = Depends(get_db)
) -> Response:
    logger.info("DELETE /customers/%s", customer_number)
    deleted = crud.delete_customer(db, customer_number)
    if not deleted:
        raise HTTPException(status_code=404, detail="Customer not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def _count_endpoint(
    path: str, label: str, count_fn: Callable[[Session], int], db: Session
) -> dict[str, int]:
    logger.info("GET %s", path)
    try:
        total = count_fn(db)
    except Exception:
        logger.exception("GET %s -> 500", path)
        raise
    logger.info("GET %s -> 200", path)
    return {label: total}


@counts_router.get("/orders/count")
def count_orders(db: Session = Depends(get_db)) -> dict[str, int]:
    return _count_endpoint("/orders/count", "orders", crud.count_orders, db)


@counts_router.get("/products/count")
def count_products(db: Session = Depends(get_db)) -> dict[str, int]:
    return _count_endpoint("/products/count", "products", crud.count_products, db)


@counts_router.get("/employees/count")
def count_employees(db: Session = Depends(get_db)) -> dict[str, int]:
    return _count_endpoint("/employees/count", "employees", crud.count_employees, db)


@counts_router.get("/offices/count")
def count_offices(db: Session = Depends(get_db)) -> dict[str, int]:
    return _count_endpoint("/offices/count", "offices", crud.count_offices, db)


@counts_router.get("/payments/count")
def count_payments(db: Session = Depends(get_db)) -> dict[str, int]:
    return _count_endpoint("/payments/count", "payments", crud.count_payments, db)


@counts_router.get("/orderdetails/count")
def count_order_details(db: Session = Depends(get_db)) -> dict[str, int]:
    return _count_endpoint(
        "/orderdetails/count", "orderdetails", crud.count_order_details, db
    )


@counts_router.get("/productlines/count")
def count_product_lines(db: Session = Depends(get_db)) -> dict[str, int]:
    return _count_endpoint(
        "/productlines/count", "productlines", crud.count_product_lines, db
    )


@counts_router.get("/overall_counts")
async def overall_counts() -> dict[str, int]:
    logger.info("GET /overall_counts")
    start = time.perf_counter()
    try:
        tasks = [
            asyncio.to_thread(crud.count_in_new_session, "customers"),
            asyncio.to_thread(crud.count_in_new_session, "orders"),
            asyncio.to_thread(crud.count_in_new_session, "products"),
            asyncio.to_thread(crud.count_in_new_session, "employees"),
            asyncio.to_thread(crud.count_in_new_session, "offices"),
            asyncio.to_thread(crud.count_in_new_session, "payments"),
            asyncio.to_thread(crud.count_in_new_session, "orderdetails"),
            asyncio.to_thread(crud.count_in_new_session, "productlines"),
        ]
        logger.info("Started %s count tasks for /overall_counts", len(tasks))
        results = await asyncio.gather(*tasks)
        logger.info("asyncio.gather completed for /overall_counts")
        payload = {
            "customers": results[0],
            "orders": results[1],
            "products": results[2],
            "employees": results[3],
            "offices": results[4],
            "payments": results[5],
            "orderdetails": results[6],
            "productlines": results[7],
        }
        elapsed = time.perf_counter() - start
        logger.info("GET /overall_counts -> 200 in %.4fs", elapsed)
        return payload
    except Exception:
        elapsed = time.perf_counter() - start
        logger.exception("GET /overall_counts -> 500 in %.4fs", elapsed)
        raise
