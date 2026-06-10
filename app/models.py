from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, JSON, String, Text, UniqueConstraint
from app.db import Base

def utcnow():
    return datetime.now(timezone.utc)

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    external_id = Column(String(120), nullable=False, unique=True, index=True)
    account_id = Column(String(120), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False, default="USD")
    merchant_id = Column(String(120), nullable=False)
    merchant_category = Column(String(120), nullable=False)
    country = Column(String(8), nullable=False)
    device_id = Column(String(120), nullable=False)
    ip_country = Column(String(8), nullable=False)
    channel = Column(String(32), nullable=False)
    event_time = Column(DateTime(timezone=True), nullable=False)
    received_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

class OutboxEvent(Base):
    __tablename__ = "outbox_events"
    id = Column(Integer, primary_key=True)
    aggregate_type = Column(String(80), nullable=False)
    aggregate_id = Column(String(120), nullable=False)
    event_type = Column(String(120), nullable=False)
    payload = Column(JSON, nullable=False)
    published = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

class RiskDecision(Base):
    __tablename__ = "risk_decisions"
    id = Column(Integer, primary_key=True)
    transaction_external_id = Column(String(120), nullable=False, unique=True, index=True)
    score = Column(Integer, nullable=False)
    decision = Column(String(32), nullable=False)
    reasons = Column(JSON, nullable=False)
    rule_hits = Column(JSON, nullable=False)
    evaluated_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

class RiskCase(Base):
    __tablename__ = "risk_cases"
    id = Column(Integer, primary_key=True)
    case_reference = Column(String(120), nullable=False, unique=True, index=True)
    transaction_external_id = Column(String(120), nullable=False, unique=True, index=True)
    score = Column(Integer, nullable=False)
    status = Column(String(32), nullable=False, default="OPEN")
    assigned_to = Column(String(120), nullable=True)
    analyst_notes = Column(Text, nullable=True)
    reasons = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

class AuditEvent(Base):
    __tablename__ = "audit_events"
    id = Column(Integer, primary_key=True)
    action = Column(String(120), nullable=False)
    entity_type = Column(String(80), nullable=False)
    entity_id = Column(String(120), nullable=False)
    detail = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
