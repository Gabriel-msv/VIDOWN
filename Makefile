.PHONY: install dev test docker-up docker-down clean

install:
	python -m pip install -r requirements.txt

dev:
	uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

test:
	pytest

docker-up:
	docker compose up --build

docker-down:
	docker compose down

clean:
	rm -rf .pytest_cache __pycache__ app/__pycache__ tests/__pycache__ data
