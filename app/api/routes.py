from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import AuditEvent, OutboxEvent, RiskCase, RiskDecision, Transaction
from app.schemas import CaseUpdate, RiskCaseRead, RiskDecisionRead, TransactionCreate, TransactionRead
from app.services.audit import record
from app.services.metrics import ingestion_latency, render_metrics
from app.services.pipeline import ingest_and_evaluate

router = APIRouter()

@router.get("/health")
def health():
    return {"status": "ok", "service": "real-time-transaction-risk-streaming-platform"}

@router.get("/metrics")
def metrics():
    payload, content_type = render_metrics()
    return Response(content=payload, media_type=content_type)

@router.post("/api/v1/transactions")
def create_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    with ingestion_latency.time():
        tx, decision, case, duplicate = ingest_and_evaluate(db, payload)
    return {
        "duplicate": duplicate,
        "transaction": TransactionRead.model_validate(tx),
        "risk_decision": RiskDecisionRead.model_validate(decision) if decision else None,
        "case": RiskCaseRead.model_validate(case) if case else None,
    }

@router.get("/api/v1/transactions", response_model=list[TransactionRead])
def list_transactions(db: Session = Depends(get_db)):
    return db.query(Transaction).order_by(Transaction.id.desc()).all()

@router.get("/api/v1/transactions/{external_id}")
def get_transaction(external_id: str, db: Session = Depends(get_db)):
    tx = db.query(Transaction).filter(Transaction.external_id == external_id).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    decision = db.query(RiskDecision).filter(RiskDecision.transaction_external_id == external_id).first()
    case = db.query(RiskCase).filter(RiskCase.transaction_external_id == external_id).first()
    return {
        "transaction": TransactionRead.model_validate(tx),
        "risk_decision": RiskDecisionRead.model_validate(decision) if decision else None,
        "case": RiskCaseRead.model_validate(case) if case else None,
    }

@router.get("/api/v1/risk-decisions", response_model=list[RiskDecisionRead])
def list_risk_decisions(db: Session = Depends(get_db)):
    return db.query(RiskDecision).order_by(RiskDecision.id.desc()).all()

@router.get("/api/v1/cases", response_model=list[RiskCaseRead])
def list_cases(db: Session = Depends(get_db)):
    return db.query(RiskCase).order_by(RiskCase.id.desc()).all()

@router.get("/api/v1/cases/{case_id}", response_model=RiskCaseRead)
def get_case(case_id: int, db: Session = Depends(get_db)):
    case = db.get(RiskCase, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return case

@router.patch("/api/v1/cases/{case_id}", response_model=RiskCaseRead)
def update_case(case_id: int, payload: CaseUpdate, db: Session = Depends(get_db)):
    case = db.get(RiskCase, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(case, key, value)
    db.add(case)
    db.commit()
    db.refresh(case)
    record(db, action="CASE_UPDATED", entity_type="risk_case", entity_id=str(case.id), detail=payload.model_dump(exclude_unset=True))
    return case

@router.get("/api/v1/dashboard/summary")
def dashboard(db: Session = Depends(get_db)):
    return {
        "transactions": db.query(Transaction).count(),
        "risk_decisions": db.query(RiskDecision).count(),
        "open_cases": db.query(RiskCase).filter(RiskCase.status == "OPEN").count(),
        "outbox_pending": db.query(OutboxEvent).filter(OutboxEvent.published.is_(False)).count(),
        "audit_events": db.query(AuditEvent).count(),
    }

@router.post("/api/v1/admin/replay/{external_id}")
def replay(external_id: str, db: Session = Depends(get_db)):
    tx = db.query(Transaction).filter(Transaction.external_id == external_id).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    record(db, action="TRANSACTION_REPLAY_REQUESTED", entity_type="transaction", entity_id=external_id, detail={"status": "queued"})
    return {"status": "queued", "transaction_external_id": external_id}
