from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

transactions_ingested = Counter("risk_transactions_ingested_total", "Transactions accepted by the platform")
risk_decisions_created = Counter("risk_decisions_created_total", "Risk decisions created", ["decision"])
risk_cases_created = Counter("risk_cases_created_total", "Risk cases created")
ingestion_latency = Histogram("risk_ingestion_latency_seconds", "Transaction ingestion latency")

def render_metrics():
    return generate_latest(), CONTENT_TYPE_LATEST
