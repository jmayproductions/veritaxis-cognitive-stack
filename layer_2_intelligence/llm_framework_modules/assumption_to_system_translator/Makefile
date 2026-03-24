.PHONY: help install install-dev test lint format clean run-example

help:
	@echo "AST Framework - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install           Install dependencies"
	@echo "  make install-dev       Install dev dependencies"
	@echo "  make setup-env         Create .env file from template"
	@echo ""
	@echo "Quality:"
	@echo "  make test              Run tests with coverage"
	@echo "  make lint              Run code linters"
	@echo "  make format            Format code with black/isort"
	@echo "  make typecheck         Run type checking"
	@echo "  make clean             Clean build artifacts"
	@echo ""
	@echo "Development:"
	@echo "  make run-example       Run example workflow"
	@echo "  make cli-help          Show CLI help"
	@echo ""

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

setup-env:
	cp .env.example .env
	@echo "✅ Created .env file - please add your ANTHROPIC_API_KEY"

test:
	pytest --cov=assumption_to_system_translator --cov-report=html --cov-report=term

lint:
	flake8 assumption_to_system_translator/ tests/
	mypy assumption_to_system_translator/

format:
	black assumption_to_system_translator/ tests/
	isort assumption_to_system_translator/ tests/

typecheck:
	mypy assumption_to_system_translator/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name "htmlcov" -exec rm -rf {} +
	find . -type f -name ".coverage" -delete
	rm -rf build/ dist/ *.egg-info/

run-example:
	python workflow_example_cli.py

cli-help:
	python -m assumption_to_system_translator --help

.DEFAULT_GOAL := help
