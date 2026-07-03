from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CustomerInquiryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    contact: str | None = Field(default=None, max_length=120)
    content: str = Field(min_length=1)
    order_id: int | None = Field(default=None, alias="orderId")

    model_config = ConfigDict(populate_by_name=True)


class CustomerInquiryRead(BaseModel):
    id: int
    order_id: int | None = Field(default=None, alias="orderId")
    name: str
    contact: str | None
    content: str
    mode: Literal["mixed", "sk_only"]
    category: str | None
    status: Literal["PENDING", "ANSWERED", "ESCALATED"]
    answer: str | None
    needs_human: bool = Field(alias="needsHuman")
    proposed_action: str | None = Field(default=None, alias="proposedAction")
    action_status: Literal["NONE", "PENDING", "APPROVED", "REJECTED", "EXECUTED", "FAILED"] = Field(
        default="NONE", alias="actionStatus"
    )
    created_at: datetime = Field(alias="createdAt")
    resolved_at: datetime | None = Field(default=None, alias="resolvedAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class AgentTraceStepRead(BaseModel):
    id: int
    step_order: int = Field(alias="stepOrder")
    agent_role: Literal["classifier", "handler", "reviewer"] = Field(alias="agentRole")
    provider: str
    model_name: str = Field(alias="modelName")
    tool_used: str | None = Field(default=None, alias="toolUsed")
    input_text: str = Field(alias="inputText")
    output_text: str | None = Field(default=None, alias="outputText")
    decision_json: str | None = Field(default=None, alias="decisionJson")
    latency_ms: int = Field(alias="latencyMs")
    error: str | None = None
    created_at: datetime = Field(alias="createdAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CustomerInquiryDetailRead(CustomerInquiryRead):
    trace_steps: list[AgentTraceStepRead] = Field(default_factory=list, alias="traceSteps")
