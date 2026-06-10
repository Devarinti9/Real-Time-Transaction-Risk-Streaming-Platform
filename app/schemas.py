from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field, ConfigDict

class TransactionCreate(BaseModel):
    external_id: str = Field(min_length=3, max_length=120)
    account_id: str = Field(min_length=2, max_length=120)
    amount: float = Field(gt=0)
    currency: str = Field(default="USD", min_length=3, max_length=10)
    merchant_id: str
    merchant_category: str
    country: str = Field(min_length=2, max_length=8)
    device_id: str
    ip_country: str = Field(min_length=2, max_length=8)
    channel: str = Field(default="web")
    event_time: datetime

class TransactionRead(TransactionCreate):
    id: int
    received_at: datetime
    model_config = ConfigDict(from_attributes=True)

class RiskDecisionRead(BaseModel):
    transaction_external_id: str
    score: int
    decision: str
    reasons: list[str]
    rule_hits: list[dict[str, Any]]
    evaluated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class RiskCaseRead(BaseModel):
    id: int
    case_reference: str
    transaction_external_id: str
    score: int
    status: str
    assigned_to: str | None
    analyst_notes: str | None
    reasons: list[str]
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class CaseUpdate(BaseModel):
    status: str | None = None
    assigned_to: str | None = None
    analyst_notes: str | None = None
