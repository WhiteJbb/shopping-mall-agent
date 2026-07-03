from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReviewRead(BaseModel):
    id: int
    product_id: int = Field(alias="productId")
    author_name: str = Field(alias="authorName")
    rating: int
    content: str
    created_at: datetime = Field(alias="createdAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class ReviewSummary(BaseModel):
    average_rating: float = Field(alias="averageRating")
    review_count: int = Field(alias="reviewCount")

    model_config = ConfigDict(populate_by_name=True)
