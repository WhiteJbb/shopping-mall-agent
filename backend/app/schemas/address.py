from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AddressCreate(BaseModel):
    label: str = Field(default="배송지", max_length=40)
    receiver_name: str = Field(alias="receiverName", min_length=1, max_length=80)
    phone: str = Field(min_length=1, max_length=40)
    address: str = Field(min_length=1, max_length=300)
    is_default: bool = Field(default=False, alias="isDefault")

    model_config = ConfigDict(populate_by_name=True)

    @field_validator("label", "receiver_name", "phone", "address", mode="before")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value


class AddressUpdate(BaseModel):
    label: str | None = Field(default=None, max_length=40)
    receiver_name: str | None = Field(default=None, alias="receiverName", min_length=1, max_length=80)
    phone: str | None = Field(default=None, min_length=1, max_length=40)
    address: str | None = Field(default=None, min_length=1, max_length=300)
    is_default: bool | None = Field(default=None, alias="isDefault")

    model_config = ConfigDict(populate_by_name=True)

    @field_validator("label", "receiver_name", "phone", "address", mode="before")
    @classmethod
    def strip_optional_text(cls, value: str | None) -> str | None:
        if isinstance(value, str):
            return value.strip()
        return value


class AddressRead(BaseModel):
    id: int
    label: str
    receiver_name: str = Field(alias="receiverName")
    phone: str
    address: str
    is_default: bool = Field(alias="isDefault")
    created_at: datetime = Field(alias="createdAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
