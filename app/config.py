from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "real-time-transaction-risk-streaming-platform"
    database_url: str = "sqlite:///./risk_platform.db"
    risk_case_threshold: int = 70
    high_amount_threshold: float = 5000.0
    velocity_window_seconds: int = 300
    velocity_limit: int = 4
    kafka_enabled: bool = False
    sync_evaluation_enabled: bool = True
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_transaction_topic: str = "transactions.v1"
    kafka_risk_topic: str = "risk-signals.v1"
    kafka_case_topic: str = "cases.v1"
    kafka_dlq_topic: str = "transactions.dlq.v1"
    redis_url: str = "redis://localhost:6379/0"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
