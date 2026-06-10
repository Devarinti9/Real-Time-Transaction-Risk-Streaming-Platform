from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from threading import Lock
from app.config import settings
from app.schemas import TransactionCreate

@dataclass
class RiskEvaluation:
    score: int
    decision: str
    reasons: list[str]
    rule_hits: list[dict]

class VelocityTracker:
    def __init__(self):
        self._events: dict[str, deque[datetime]] = defaultdict(deque)
        self._lock = Lock()

    def register_and_count(self, account_id: str, at: datetime) -> int:
        at = at if at.tzinfo else at.replace(tzinfo=timezone.utc)
        cutoff = at - timedelta(seconds=settings.velocity_window_seconds)
        with self._lock:
            q = self._events[account_id]
            while q and q[0] < cutoff:
                q.popleft()
            q.append(at)
            return len(q)

velocity_tracker = VelocityTracker()

HIGH_RISK_CATEGORIES = {"gift-card", "crypto", "electronics", "wire-transfer"}
NEW_DEVICE_PREFIXES = ("device-new", "unknown", "new-")

def evaluate(transaction: TransactionCreate) -> RiskEvaluation:
    score = 0
    hits: list[dict] = []

    def add(rule: str, points: int, reason: str):
        nonlocal score
        score += points
        hits.append({"rule": rule, "points": points, "reason": reason})

    if transaction.amount >= settings.high_amount_threshold:
        add("HIGH_AMOUNT", 35, f"Amount {transaction.amount:.2f} exceeds configured high-value threshold")

    velocity = velocity_tracker.register_and_count(transaction.account_id, transaction.event_time)
    if velocity > settings.velocity_limit:
        add("VELOCITY_SPIKE", 45, f"Account generated {velocity} events inside the velocity window")

    if transaction.country.upper() != transaction.ip_country.upper():
        add("GEO_MISMATCH", 25, "Transaction country and IP-derived country differ")

    if transaction.merchant_category.lower() in HIGH_RISK_CATEGORIES:
        add("HIGH_RISK_MERCHANT_CATEGORY", 20, "Merchant category is configured as elevated risk")

    if transaction.device_id.lower().startswith(NEW_DEVICE_PREFIXES):
        add("NEW_DEVICE", 15, "Transaction originated from a newly observed device")

    score = min(score, 100)
    if score >= settings.risk_case_threshold:
        decision = "REVIEW"
    elif score >= 40:
        decision = "STEP_UP"
    else:
        decision = "ALLOW"

    reasons = [h["reason"] for h in hits] or ["No elevated-risk rules matched"]
    return RiskEvaluation(score=score, decision=decision, reasons=reasons, rule_hits=hits)
