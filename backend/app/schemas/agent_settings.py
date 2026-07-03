from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AgentSettingsRead(BaseModel):
    active_mode: Literal["mixed", "sk_only"] = Field(alias="activeMode")
    classifier_provider: str = Field(alias="classifierProvider")
    handler_provider: str = Field(alias="handlerProvider")
    reviewer_provider: str = Field(alias="reviewerProvider")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class AgentSettingsUpdate(BaseModel):
    active_mode: Literal["mixed", "sk_only"] | None = Field(default=None, alias="activeMode")
    classifier_provider: str | None = Field(default=None, alias="classifierProvider")
    handler_provider: str | None = Field(default=None, alias="handlerProvider")
    reviewer_provider: str | None = Field(default=None, alias="reviewerProvider")

    model_config = ConfigDict(populate_by_name=True)


class InquiryCompareRequest(BaseModel):
    content: str = Field(min_length=1)


class InquiryTraceStepPreview(BaseModel):
    step_order: int = Field(alias="stepOrder")
    agent_role: Literal["classifier", "handler", "reviewer"] = Field(alias="agentRole")
    provider: str
    model_name: str = Field(alias="modelName")
    tool_used: str | None = Field(default=None, alias="toolUsed")
    output_text: str | None = Field(default=None, alias="outputText")
    decision_json: str | None = Field(default=None, alias="decisionJson")
    latency_ms: int = Field(alias="latencyMs")
    error: str | None = None

    model_config = ConfigDict(populate_by_name=True)


class InquiryPipelineResult(BaseModel):
    category: str | None
    answer: str
    needs_human: bool = Field(alias="needsHuman")
    steps: list[InquiryTraceStepPreview]

    model_config = ConfigDict(populate_by_name=True)


class InquiryCompareResponse(BaseModel):
    mixed: InquiryPipelineResult
    sk_only: InquiryPipelineResult = Field(alias="skOnly")

    model_config = ConfigDict(populate_by_name=True)
