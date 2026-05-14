from __future__ import annotations

from datetime import date
from decimal import Decimal
from sqlalchemy import Date, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass
class Customer(Base):
    __tablename__ = "customers"
    customerNumber: Mapped[int] = mapped_column(
        "customerNumber", Integer, primary_key=True, index=True
    )
    customerName: Mapped[str] = mapped_column(
        "customerName", String(50), nullable=False
    )
    contactLastName: Mapped[str] = mapped_column(
        "contactLastName", String(50), nullable=False
    )
    contactFirstName: Mapped[str] = mapped_column(
        "contactFirstName", String(50), nullable=False
    )
    phone: Mapped[str] = mapped_column("phone", String(50), nullable=False)
    addressLine1: Mapped[str] = mapped_column(
        "addressLine1", String(50), nullable=False
    )
    addressLine2: Mapped[str | None] = mapped_column("addressLine2", String(50))
    city: Mapped[str] = mapped_column("city", String(50), nullable=False)
    state: Mapped[str | None] = mapped_column("state", String(50))
    postalCode: Mapped[str | None] = mapped_column("postalCode", String(15))
    country: Mapped[str] = mapped_column("country", String(50), nullable=False)
    salesRepEmployeeNumber: Mapped[int | None] = mapped_column(
        "salesRepEmployeeNumber", Integer, ForeignKey("employees.employeeNumber")
    )
    creditLimit: Mapped[Decimal | None] = mapped_column("creditLimit", Numeric(10, 2))

    orders: Mapped[list["Order"]] = relationship("Order", back_populates="customer")
    payments: Mapped[list["Payment"]] = relationship(
        "Payment", back_populates="customer"
    )


class Order(Base):
    __tablename__ = "orders"

    orderNumber: Mapped[int] = mapped_column(
        "orderNumber", Integer, primary_key=True, index=True
    )
    orderDate: Mapped[date] = mapped_column("orderDate", Date, nullable=False)
    requiredDate: Mapped[date] = mapped_column("requiredDate", Date, nullable=False)
    shippedDate: Mapped[date | None] = mapped_column("shippedDate", Date)
    status: Mapped[str] = mapped_column("status", String(15), nullable=False)
    comments: Mapped[str | None] = mapped_column("comments", Text)
    customerNumber: Mapped[int] = mapped_column(
        "customerNumber", Integer, ForeignKey("customers.customerNumber"), nullable=False
    )

    customer: Mapped["Customer"] = relationship("Customer", back_populates="orders")


class Payment(Base):
    __tablename__ = "payments"

    customerNumber: Mapped[int] = mapped_column(
        "customerNumber", Integer, ForeignKey("customers.customerNumber"), primary_key=True
    )
    checkNumber: Mapped[str] = mapped_column(
        "checkNumber", String(50), primary_key=True
    )
    paymentDate: Mapped[date] = mapped_column("paymentDate", Date, nullable=False)
    amount: Mapped[Decimal] = mapped_column("amount", Numeric(10, 2), nullable=False)

    customer: Mapped["Customer"] = relationship(
        "Customer", back_populates="payments"
    )
