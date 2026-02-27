# Docker Deployment Guide

## Local Development

### Build and Run

```bash
# Build the image
docker build -t cyber-ronin .

# Run locally
docker run -p 8080:8080 \
  -e CYBER_RONIN_API_KEY=your-secret-key \
  -e ANTHROPIC_API_KEY=your-anthropic-key \
  cyber-ronin

# Or use docker-compose
docker-compose up --build
```

### Smoke Test

```bash
# Run smoke tests against local container
python scripts/container-smoke-test.py http://localhost:8080 your-secret-key
```

## Cloud Run Deployment

### Prerequisites

- Google Cloud SDK (`gcloud`) installed
- Project with Cloud Run and Firestore enabled
- Container Registry or Artifact Registry access

### Build and Push

```bash
# Set variables
PROJECT_ID=your-project-id
REGION=us-central1
IMAGE=gcr.io/$PROJECT_ID/cyber-ronin

# Build with Cloud Build (recommended)
gcloud builds submit --tag $IMAGE

# Or build locally and push
docker build -t $IMAGE .
docker push $IMAGE
```

### Deploy

```bash
# Deploy to Cloud Run
gcloud run deploy cyber-ronin \
  --image $IMAGE \
  --region $REGION \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars="CYBER_RONIN_API_KEY=your-production-key" \
  --set-env-vars="MISSION_REPOSITORY_BACKEND=firestore" \
  --set-env-vars="FIRESTORE_PROJECT_ID=$PROJECT_ID" \
  --memory 1Gi \
  --cpu 1 \
  --concurrency 80 \
  --max-instances 10
```

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `CYBER_RONIN_API_KEY` | ✅ | API key for authentication |
| `ANTHROPIC_API_KEY` | ⚠️ | Required for real LLM calls |
| `MISSION_REPOSITORY_BACKEND` | ❌ | `memory` (default), `file`, or `firestore` |
| `FIRESTORE_PROJECT_ID` | ❌ | Required if using Firestore backend |
| `RATE_LIMIT_REQUESTS_PER_MINUTE` | ❌ | Default: 60 |
| `ENVIRONMENT` | ❌ | `development` or `production` |
| `LOG_LEVEL` | ❌ | `debug`, `info`, `warning`, `error` |

## Health Checks

Cloud Run uses the `/health` endpoint for health checks.

```bash
curl http://localhost:8080/health
# {"status": "healthy", "service": "cyber-ronin-control"}
```

## Testing

```bash
# Health check
curl http://localhost:8080/health

# Execute mission (replace with your API key)
curl -X POST http://localhost:8080/missions/ \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secret-key" \
  -d '{
    "mission_id": "test-001",
    "objective": "Plan documentary shoot",
    "context": "Tokyo, 5 days",
    "constraints": {"budget": "50k"}
  }'

# Retrieve mission
curl http://localhost:8080/missions/test-001 \
  -H "X-API-Key: your-secret-key"
```
