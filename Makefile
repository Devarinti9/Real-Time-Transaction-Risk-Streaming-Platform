.PHONY: install test run seed up down topics connector
install:
	python -m pip install -r requirements-dev.txt
run:
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
seed:
	python scripts/seed_demo.py
test:
	python -m pytest -q
up:
	docker compose up --build -d
down:
	docker compose down -v
topics:
	bash scripts/bootstrap_topics.sh
connector:
	bash scripts/register_debezium_connector.sh
