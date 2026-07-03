from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.app.agent.model_adapter import PROVIDERS


class ShoppingSearchRequest(BaseModel):
    message: str = Field(min_length=1)
    provider: str = Field(default="claude")

    model_config = ConfigDict(populate_by_name=True)

    @field_validator("provider")
    @classmethod
    def validate_provider(cls, value: str) -> str:
        if value not in PROVIDERS:
            raise ValueError(f"지원하지 않는 provider입니다: {value}")
        return value


class ShoppingCandidate(BaseModel):
    product_id: int = Field(alias="productId")
    product_name: str = Field(alias="productName")
    category: str
    price: int
    stock: int
    rating: float
    review_count: int = Field(alias="reviewCount")

    model_config = ConfigDict(populate_by_name=True)


class ShoppingSearchResponse(BaseModel):
    keywords: str
    max_price: int | None = Field(default=None, alias="maxPrice")
    quantity: int | None = None
    candidates: list[ShoppingCandidate]

    model_config = ConfigDict(populate_by_name=True)


class ShoppingOrderRequest(BaseModel):
    product_id: int = Field(alias="productId")
    quantity: int = Field(gt=0)
    receiver_name: str = Field(alias="receiverName", min_length=1, max_length=80)
    address: str = Field(min_length=1, max_length=300)
    phone: str = Field(min_length=1, max_length=40)

    model_config = ConfigDict(populate_by_name=True)
