from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PaymentCreateRequest(BaseModel):
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(..., min_length=3, max_length=3)
    card_country: str = Field(..., min_length=2, max_length=2)
    ip_country: str = Field(..., min_length=2, max_length=2)
    card_bin: str = Field(..., min_length=6, max_length=8)
    merchant_id: str = Field(..., min_length=1, max_length=64)

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.upper()

    @field_validator("card_country", "ip_country")
    @classmethod
    def normalize_country_code(cls, value: str) -> str:
        return value.upper()


class PaymentCreateResponse(BaseModel):
    id: UUID
    status: str


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    amount: Decimal
    currency: str
    card_country: str
    ip_country: str
    card_bin: str
    merchant_id: str
    status: str
    risk_score: Optional[int] = None
    risk_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime
