from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from backend.app.schemas.product import ProductRead


class CartItemCreate(BaseModel):
    product_id: int = Field(alias="productId")
    quantity: int = Field(default=1, ge=1)

    model_config = ConfigDict(populate_by_name=True)


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1)


class CartItemRead(BaseModel):
    id: int
    session_id: str = Field(alias="sessionId")
    product_id: int = Field(alias="productId")
    quantity: int
    product: ProductRead
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CartRead(BaseModel):
    items: list[CartItemRead]
    total_quantity: int = Field(alias="totalQuantity")
    total_price: int = Field(alias="totalPrice")

    model_config = ConfigDict(populate_by_name=True)
