from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class OrderCreate(BaseModel):
    receiver_name: str = Field(alias="receiverName", min_length=1, max_length=80)
    address: str = Field(min_length=1, max_length=300)
    phone: str = Field(min_length=1, max_length=40)

    model_config = ConfigDict(populate_by_name=True)

    @field_validator("receiver_name", "address", "phone", mode="before")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value


class PaymentConfirmRequest(BaseModel):
    payment_key: str = Field(alias="paymentKey", min_length=1)
    order_id: str = Field(alias="orderId", min_length=1)
    amount: int = Field(gt=0)

    model_config = ConfigDict(populate_by_name=True)


class OrderItemRead(BaseModel):
    id: int
    order_id: int = Field(alias="orderId")
    product_id: int = Field(alias="productId")
    product_name: str = Field(alias="productName")
    price: int
    quantity: int

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class OrderRead(BaseModel):
    id: int
    order_number: str = Field(alias="orderNumber")
    session_id: str = Field(alias="sessionId")
    items: list[OrderItemRead]
    total_price: int = Field(alias="totalPrice")
    receiver_name: str = Field(alias="receiverName")
    address: str
    phone: str
    status: Literal["CREATED", "PAID", "PAYMENT_FAILED", "CANCELLED"]
    payment_key: str | None = Field(default=None, alias="paymentKey")
    paid_at: datetime | None = Field(default=None, alias="paidAt")
    created_at: datetime = Field(alias="createdAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class OrderCreatedRead(BaseModel):
    id: int
    order_number: str = Field(alias="orderNumber")
    total_price: int = Field(alias="totalPrice")
    status: Literal["CREATED"]

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
