.PHONY: dev test build run-local deploy status logs clean

# Local development
dev:
	uvicorn api.main:app --reload --port 8080

# Run all tests (no LLM calls)
test:
	pytest tests/ -v --tb=short -m "not llm"

# Run with real LLM
test-llm:
	pytest tests/ -v --tb=short -m "llm"

# Coverage
coverage:
	pytest tests/ --cov=agents --cov=api --cov=core --cov-report=term-missing

# Build Docker locally
build:
	docker build -t crq-api:local .

# Run Docker locally
run-local:
	docker run -p 8080:8080 --env-file .env.local crq-api:local

# Validate knowledge files
validate-knowledge:
	python scripts/validate_knowledge.py

# Generate knowledge manifest
generate-manifest:
	python scripts/generate_manifest.py

# Check health (local)
health:
	curl -s http://localhost:8080/api/v1/health | python -m json.tool

# Check health (production)
health-prod:
	curl -s https://crq-api-HASH.run.app/api/v1/health | python -m json.tool

# View Cloud Run logs
logs:
	gcloud run services logs read crq-api --region=europe-west1 --limit=50

# Clean
clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
