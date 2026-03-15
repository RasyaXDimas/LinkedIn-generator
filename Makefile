# Makefile untuk LinkedIn Generator
# Menyediakan shortcuts untuk common development tasks

# Detect OS
ifeq ($(OS),Windows_NT)
    PYTHON := python
    VENV_ACTIVATE := .venv\Scripts\activate
    VENV_SCRIPT := venv-activate.ps1
else
    PYTHON := python3
    VENV_ACTIVATE := .venv/bin/activate
    VENV_SCRIPT := source venv-activate.sh
endif

.PHONY: help venv venv-clean install dev-install test test-cov test-unit test-integration lint format type-check security-check clean docker-build docker-run docs

# Default target
help:
	@echo "LinkedIn Generator - Available Commands:"
	@echo ""
	@echo "Diagnostics:"
	@echo "  make check           Check setup and diagnose issues"
	@echo ""
	@echo "Virtual Environment:"
	@echo "  make venv            Create and setup virtual environment"
	@echo "  make venv-clean      Remove virtual environment"
	@echo "  make venv-activate   Show activation command"
	@echo ""
	@echo "Setup:"
	@echo "  make install         Install production dependencies (in venv)"
	@echo "  make dev-install     Install development dependencies (in venv)"
	@echo "  make fix-imports     Fix import issues (reinstall package)"
	@echo ""
	@echo "Testing:"
	@echo "  make test            Run all tests"
	@echo "  make test-cov        Run tests dengan coverage report"
	@echo "  make test-unit       Run unit tests only"
	@echo "  make test-integration Run integration tests only"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint            Run all linters (flake8, mypy)"
	@echo "  make format          Format code (black, isort)"
	@echo "  make type-check      Run type checking (mypy)"
	@echo "  make security-check  Run security scanning (bandit, safety)"
	@echo ""
	@echo "Pre-commit:"
	@echo "  make hooks-install   Install pre-commit hooks"
	@echo "  make hooks-run       Run all pre-commit hooks"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build    Build Docker image"
	@echo "  make docker-run      Run Docker container"
	@echo "  make docker-compose  Run dengan Docker Compose"
	@echo ""
	@echo "Documentation:"
	@echo "  make docs-serve      Serve documentation locally"
	@echo "  make docs-build      Build documentation"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean           Clean cache files dan build artifacts"
	@echo "  make run             Run development server"
	@echo "  make run-prod        Run production server"

# Diagnostics
check:
ifeq ($(OS),Windows_NT)
	@powershell -ExecutionPolicy Bypass -File scripts\check-setup.ps1
else
	@bash scripts/check-setup.sh
endif

# Virtual Environment
venv:
	@echo "Creating virtual environment..."
ifeq ($(OS),Windows_NT)
	@powershell -ExecutionPolicy Bypass -File scripts\setup-venv.ps1
else
	@bash scripts/setup-venv.sh
endif

venv-clean:
ifeq ($(OS),Windows_NT)
	@if exist .venv rmdir /s /q .venv
	@if exist venv-activate.ps1 del venv-activate.ps1
else
	@rm -rf .venv venv-activate.sh
endif
	@echo "🗑️  Virtual environment removed"

venv-activate:
	@echo "To activate virtual environment, run:"
ifeq ($(OS),Windows_NT)
	@echo "  .\venv-activate.ps1"
	@echo "  atau"
	@echo "  .venv\Scripts\activate"
else
	@echo "  source ./venv-activate.sh"
	@echo "  atau"
	@echo "  source .venv/bin/activate"
endif

# Setup (dengan venv)
install: venv-activate-check
	pip install -r requirements.txt

dev-install: venv-activate-check
	pip install -r requirements-dev.txt
	pre-commit install || true

venv-activate-check:
ifndef VIRTUAL_ENV
ifeq ($(OS),Windows_NT)
	$(error Virtual environment not activated. Run: .\venv-activate.ps1 or make check untuk diagnose)
else
	$(error Virtual environment not activated. Run: source ./venv-activate.sh or make check untuk diagnose)
endif
endif

# Fix import issues
fix-imports: venv-activate-check
	@echo "🔄 Fixing import issues..."
	pip uninstall linkedin-generator -y || true
	pip install -e .
	@echo "✅ Package reinstalled. Try running: python -m pytest tests/unit -v"

# Testing
test: venv-activate-check
	$(PYTHON) -m pytest tests/ -v

test-cov: venv-activate-check
	$(PYTHON) -m pytest tests/ -v --cov=linkedin_generator --cov-report=term-missing --cov-report=html

test-unit: venv-activate-check
	$(PYTHON) -m pytest tests/unit -v

test-integration: venv-activate-check
	$(PYTHON) -m pytest tests/integration -v

# Code Quality
lint: venv-activate-check
	$(PYTHON) -m flake8 src tests
	$(PYTHON) -m mypy src

format: venv-activate-check
	$(PYTHON) -m black src tests
	$(PYTHON) -m isort src tests

type-check: venv-activate-check
	$(PYTHON) -m mypy src

security-check: venv-activate-check
	$(PYTHON) -m bandit -r src -c pyproject.toml
	pip install safety && safety check

# Pre-commit
hooks-install: venv-activate-check
	$(PYTHON) -m pre_commit install || pip install pre-commit && pre-commit install

hooks-run: venv-activate-check
	pre-commit run --all-files

# Docker
docker-build:
	docker build -t linkedin-generator:latest .

docker-run:
	docker run -p 8000:8000 --env-file .env linkedin-generator:latest

docker-compose:
	docker-compose up -d

docker-compose-down:
	docker-compose down

# Documentation
docs-serve:
	poetry run mkdocs serve

docs-build:
	poetry run mkdocs build

# Running
run: venv-activate-check
	$(PYTHON) -m uvicorn linkedin_generator.main:app --reload --host 0.0.0.0 --port 8000

run-prod: venv-activate-check
	$(PYTHON) -m gunicorn linkedin_generator.main:app -w 2 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Utilities
clean:
ifeq ($(OS),Windows_NT)
	@powershell -Command "Get-ChildItem -Recurse -Filter __pycache__ | Remove-Item -Recurse -Force 2>&1 | Out-Null; exit 0"
	@powershell -Command "Get-ChildItem -Recurse -Filter *.pyc | Remove-Item -Force 2>&1 | Out-Null; exit 0"
	@powershell -Command "Get-ChildItem -Recurse -Filter *.egg-info | Remove-Item -Recurse -Force 2>&1 | Out-Null; exit 0"
	@powershell -Command "Remove-Item -Recurse -Force .pytest_cache, .mypy_cache, htmlcov, build, dist -ErrorAction SilentlyContinue; exit 0"
else
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .coverage 2>/dev/null || true
endif
	@echo "🧹 Cleaned up cache files and build artifacts"

# CI/CD helpers
ci-test: venv-activate-check
	$(PYTHON) -m pytest tests/ -v --cov=linkedin_generator --cov-report=xml --cov-report=term

ci-lint: venv-activate-check
	$(PYTHON) -m flake8 src tests
	$(PYTHON) -m black --check src tests
	$(PYTHON) -m isort --check-only src tests
	$(PYTHON) -m mypy src

ci-security: venv-activate-check
	$(PYTHON) -m bandit -r src -c pyproject.toml -f json -o bandit-report.json || true
	safety check --json --output safety-report.json || true
