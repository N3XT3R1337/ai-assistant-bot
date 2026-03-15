.PHONY: install run test lint clean docker-build docker-run help

install:
	pip install -r requirements.txt

run:
	python -m ai_assistant_bot

test:
	python -m pytest tests/ -v

test-cov:
	python -m pytest tests/ -v --cov=ai_assistant_bot --cov-report=term-missing

lint:
	ruff check src/ tests/
	ruff format --check src/ tests/

format:
	ruff format src/ tests/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .coverage htmlcov dist build *.egg-info

docker-build:
	docker build -t ai-assistant-bot .

docker-run:
	docker run --env-file .env ai-assistant-bot

help:
	@echo "Available commands:"
	@echo "  make install      - Install dependencies"
	@echo "  make run          - Run the bot"
	@echo "  make test         - Run tests"
	@echo "  make test-cov     - Run tests with coverage"
	@echo "  make lint         - Check code style"
	@echo "  make format       - Format code"
	@echo "  make clean        - Remove build artifacts"
	@echo "  make docker-build - Build Docker image"
	@echo "  make docker-run   - Run bot in Docker"
