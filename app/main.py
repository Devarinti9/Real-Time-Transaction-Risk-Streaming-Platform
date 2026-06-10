from fastapi import FastAPI
from app.api.routes import router
from app.db import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Real-Time Transaction Risk Streaming Platform",
    description="Transaction ingestion, explainable risk evaluation, case management, metrics, and replay APIs.",
    version="1.0.0",
)
app.include_router(router)
