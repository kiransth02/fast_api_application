from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class OrderOut(BaseModel):
    orderNumber: int
    orderDate: date
    requiredDate: date
    shippedDate: date | None = None
    status: str
    comments: str | None = None
    customerNumber: int

    model_config = ConfigDict(from_attributes=True)


class PaymentOut(BaseModel):
    customerNumber: int
    checkNumber: str
    paymentDate: date
    amount: Decimal

    model_config = ConfigDict(from_attributes=True)


class CustomerBase(BaseModel):
    customerName: str = Field(..., max_length=50)
    contactLastName: str = Field(..., max_length=50)
    contactFirstName: str = Field(..., max_length=50)
    phone: str = Field(..., max_length=50)
    addressLine1: str = Field(..., max_length=50)
    addressLine2: str | None = Field(None, max_length=50)
    city: str = Field(..., max_length=50)
    state: str | None = Field(None, max_length=50)
    postalCode: str | None = Field(None, max_length=15)
    country: str = Field(..., max_length=50)
    salesRepEmployeeNumber: int | None = None
    creditLimit: Decimal | None = Field(None, ge=0)

    model_config = ConfigDict(extra="forbid")


class CustomerCreate(CustomerBase):
    customerNumber: int | None = None


class CustomerUpdate(BaseModel):
    customerName: str | None = Field(None, max_length=50)
    contactLastName: str | None = Field(None, max_length=50)
    contactFirstName: str | None = Field(None, max_length=50)
    phone: str | None = Field(None, max_length=50)
    addressLine1: str | None = Field(None, max_length=50)
    addressLine2: str | None = Field(None, max_length=50)
    city: str | None = Field(None, max_length=50)
    state: str | None = Field(None, max_length=50)
    postalCode: str | None = Field(None, max_length=15)
    country: str | None = Field(None, max_length=50)
    salesRepEmployeeNumber: int | None = None
    creditLimit: Decimal | None = Field(None, ge=0)

    model_config = ConfigDict(extra="forbid")


class CustomerOut(CustomerBase):
    customerNumber: int
    orders: list[OrderOut] = Field(default_factory=list)
    payments: list[PaymentOut] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
