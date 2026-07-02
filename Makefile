.PHONY: setup dev test seed clean

setup:
	python -m venv venv
	. venv/bin/activate && pip install -r requirements.txt

dev:
	uvicorn app.main:app --reload --port 8000

seed:
	python scripts/seed_data.py

test:
	python -m pytest tests/ -v

test-coverage:
	python -m pytest tests/ -v --cov=app

clean:
	rm -rf data/
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf app/__pycache__
	rm -rf app/**/__pycache__

docker-build:
	docker build -t healthai-assistant .

docker-run:
	docker-compose up -d

lint:
	python -m ruff check app/