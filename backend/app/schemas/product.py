from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


Category = Literal["keyboard", "mouse", "monitor", "earphone", "charger", "laptop_accessory"]
SortOption = Literal["price_asc", "price_desc", "latest"]


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1)
    category: Category
    price: int = Field(gt=0)
    stock: int = Field(ge=0)
    image_url: str | None = Field(default=None, alias="imageUrl")
    tags: list[str] = Field(default_factory=list)

    model_config = ConfigDict(populate_by_name=True)

    @field_validator("name", "description", mode="before")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("tags")
    @classmethod
    def normalize_tags(cls, value: list[str]) -> list[str]:
        normalized = []
        for tag in value:
            if not isinstance(tag, str):
                raise ValueError("tags must contain only strings")
            stripped = tag.strip()
            if stripped:
                normalized.append(stripped)
        return normalized


class ProductRead(BaseModel):
    id: int
    name: str
    description: str
    category: str
    price: int
    stock: int
    image_url: str = Field(alias="imageUrl")
    tags: list[str]
    created_at: datetime = Field(alias="createdAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
