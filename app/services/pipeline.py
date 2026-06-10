from dataclasses import asdict
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.config import settings
from app.models import OutboxEvent, RiskCase, RiskDecision, Transaction
from app.schemas import TransactionCreate
from app.services.audit import record
from app.services.metrics import risk_cases_created, risk_decisions_created, transactions_ingested
from app.services.risk_engine import evaluate

def ingest_and_evaluate(db: Session, payload: TransactionCreate):
    existing = db.query(Transaction).filter(Transaction.external_id == payload.external_id).first()
    if existing:
        decision = db.query(RiskDecision).filter(RiskDecision.transaction_external_id == payload.external_id).first()
        case = db.query(RiskCase).filter(RiskCase.transaction_external_id == payload.external_id).first()
        return existing, decision, case, True

    tx = Transaction(**payload.model_dump())
    outbox = OutboxEvent(
        aggregate_type="transaction",
        aggregate_id=payload.external_id,
        event_type="TransactionAccepted.v1",
        payload=payload.model_dump(mode="json"),
        published=False,
    )
    db.add_all([tx, outbox])
    db.commit()
    db.refresh(tx)
    transactions_ingested.inc()

    if not settings.sync_evaluation_enabled:
        record(
            db,
            action="TRANSACTION_ACCEPTED",
            entity_type="transaction",
            entity_id=payload.external_id,
            detail={"mode": "asynchronous", "outbox_event_created": True},
        )
        return tx, None, None, False

    evaluation = evaluate(payload)
    decision = RiskDecision(
        transaction_external_id=payload.external_id,
        score=evaluation.score,
        decision=evaluation.decision,
        reasons=evaluation.reasons,
        rule_hits=evaluation.rule_hits,
    )
    db.add(decision)
    db.commit()
    db.refresh(decision)
    risk_decisions_created.labels(decision=evaluation.decision).inc()

    case = None
    if evaluation.score >= settings.risk_case_threshold:
        case = RiskCase(
            case_reference=f"CASE-{payload.external_id}",
            transaction_external_id=payload.external_id,
            score=evaluation.score,
            reasons=evaluation.reasons,
        )
        db.add(case)
        db.commit()
        db.refresh(case)
        risk_cases_created.inc()

    record(
        db,
        action="TRANSACTION_EVALUATED",
        entity_type="transaction",
        entity_id=payload.external_id,
        detail={"score": evaluation.score, "decision": evaluation.decision, "case_opened": bool(case), "mode": "synchronous"},
    )
    return tx, decision, case, False
