from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class InquiryCreate(BaseModel):
    author_name: str = Field(alias="authorName", min_length=1, max_length=40)
    question: str = Field(min_length=1)

    model_config = ConfigDict(populate_by_name=True)


class InquiryRead(BaseModel):
    id: int
    product_id: int = Field(alias="productId")
    author_name: str = Field(alias="authorName")
    question: str
    answer: str | None
    created_at: datetime = Field(alias="createdAt")
    answered_at: datetime | None = Field(default=None, alias="answeredAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
