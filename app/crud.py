from __future__ import annotations

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session, selectinload

from app.db.database import SessionLocal
from app.logger import get_logger
from app.models.model import Customer
from app.schemas.schemas import CustomerCreate, CustomerUpdate

logger = get_logger("app.crud")


def get_customer(db: Session, customer_number: int) -> Customer | None:
    logger.info("Fetching customer %s", customer_number)
    stmt = (
        select(Customer)
        .options(selectinload(Customer.orders), selectinload(Customer.payments))
        .where(Customer.customerNumber == customer_number)
    )
    return db.execute(stmt).scalars().first()


def get_customers(db: Session, skip: int = 0, limit: int = 10) -> list[Customer]:
    logger.info("Listing customers skip=%s limit=%s", skip, limit)
    stmt = (
        select(Customer)
        .options(selectinload(Customer.orders), selectinload(Customer.payments))
        .order_by(Customer.customerNumber)
        .offset(skip)
        .limit(limit)
    )
    return list(db.execute(stmt).scalars().all())


def create_customer(db: Session, customer_in: CustomerCreate) -> Customer:
    data = customer_in.model_dump(exclude_unset=True)
    if data.get("customerNumber") is None:
        next_id = db.execute(
            select(func.coalesce(func.max(Customer.customerNumber), 0) + 1)
        ).scalar_one()
        data["customerNumber"] = int(next_id)
        logger.info("Generated customerNumber %s", data["customerNumber"])

    customer = Customer(**data)
    db.add(customer)
    try:
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Failed to create customer")
        raise

    db.refresh(customer)
    logger.info("Created customer %s", customer.customerNumber)
    return customer


def update_customer(
    db: Session, customer_number: int, customer_in: CustomerUpdate
) -> Customer | None:
    logger.info("Updating customer %s", customer_number)
    customer = db.get(Customer, customer_number)
    if not customer:
        logger.warning("Customer not found: %s", customer_number)
        return None

    data = customer_in.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(customer, key, value)

    try:
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Failed to update customer %s", customer_number)
        raise

    db.refresh(customer)
    return customer


def delete_customer(db: Session, customer_number: int) -> bool:
    logger.info("Deleting customer %s", customer_number)
    customer = db.get(Customer, customer_number)
    if not customer:
        logger.warning("Customer not found: %s", customer_number)
        return False

    try:
        db.delete(customer)
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Failed to delete customer %s", customer_number)
        raise

    return True


_COUNT_QUERIES = {
    "customers": text("SELECT COUNT(*) FROM customers"),
    "orders": text("SELECT COUNT(*) FROM orders"),
    "products": text("SELECT COUNT(*) FROM products"),
    "employees": text("SELECT COUNT(*) FROM employees"),
    "offices": text("SELECT COUNT(*) FROM offices"),
    "payments": text("SELECT COUNT(*) FROM payments"),
    "orderdetails": text("SELECT COUNT(*) FROM orderdetails"),
    "productlines": text("SELECT COUNT(*) FROM productlines"),
}


def _count_rows(db: Session, table_name: str) -> int:
    logger.info("Count query start for %s", table_name)
    try:
        total = db.execute(_COUNT_QUERIES[table_name]).scalar_one()
    except Exception:
        logger.exception("Count query failed for %s", table_name)
        raise
    logger.info("Count query complete for %s -> %s", table_name, total)
    return int(total)


def count_customers(db: Session) -> int:
    return _count_rows(db, "customers")


def count_orders(db: Session) -> int:
    return _count_rows(db, "orders")


def count_products(db: Session) -> int:
    return _count_rows(db, "products")


def count_employees(db: Session) -> int:
    return _count_rows(db, "employees")


def count_offices(db: Session) -> int:
    return _count_rows(db, "offices")


def count_payments(db: Session) -> int:
    return _count_rows(db, "payments")


def count_order_details(db: Session) -> int:
    return _count_rows(db, "orderdetails")


def count_product_lines(db: Session) -> int:
    return _count_rows(db, "productlines")


def count_in_new_session(table_name: str) -> int:
    db = SessionLocal()
    try:
        return _count_rows(db, table_name)
    finally:
        db.close()
