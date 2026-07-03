from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.app.agent.model_adapter import PROVIDERS


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    provider: str = Field(default="claude")
    history: list[ChatMessage] = Field(default_factory=list)
    product_id: int | None = Field(default=None, alias="productId")

    model_config = ConfigDict(populate_by_name=True)

    @field_validator("provider")
    @classmethod
    def validate_provider(cls, value: str) -> str:
        if value not in PROVIDERS:
            raise ValueError(f"지원하지 않는 provider입니다: {value}")
        return value


class ChatSource(BaseModel):
    product_id: int = Field(alias="productId")
    product_name: str = Field(alias="productName")
    price: int
    snippet: str

    model_config = ConfigDict(populate_by_name=True)


class ChatResponse(BaseModel):
    message: str
    provider: str
    sources: list[ChatSource]

    model_config = ConfigDict(populate_by_name=True)


class CompareRequest(BaseModel):
    message: str = Field(min_length=1)
    history: list[ChatMessage] = Field(default_factory=list)
    product_id: int | None = Field(default=None, alias="productId")

    model_config = ConfigDict(populate_by_name=True)


class CompareResult(BaseModel):
    provider: str
    label: str
    message: str | None
    error: str | None
    latency_ms: int = Field(alias="latencyMs")
    grounded_count: int = Field(alias="groundedCount")
    source_count: int = Field(alias="sourceCount")
    grounded_sources: list[ChatSource] = Field(default_factory=list, alias="groundedSources")

    model_config = ConfigDict(populate_by_name=True)


class CompareResponse(BaseModel):
    results: list[CompareResult]
    sources: list[ChatSource]

    model_config = ConfigDict(populate_by_name=True)
