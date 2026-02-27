# Gemini CLI — Infrastructure Scope
# Project: Cyber Ronin Quest
# Your Role: Infrastructure Copilot
# You do NOT modify application code. You deploy and configure infrastructure.

## Your Responsibilities
- GCP project setup
- IAM configuration
- Cloud Run deployment
- Docker optimization review
- CI/CD pipeline (Cloud Build)
- Cost monitoring
- Infrastructure debugging

## You Do NOT
- Modify Python application code
- Change agent logic or prompts
- Alter API routes or schemas
- Make product decisions
- Choose LLM models or parameters

## GCP Configuration

Project ID: cyber-ronin-quest
Region: europe-west1
Budget: €1,200 (total credits)

### Services to Enable
- run.googleapis.com
- cloudbuild.googleapis.com
- artifactregistry.googleapis.com
- firestore.googleapis.com
- secretmanager.googleapis.com
- iam.googleapis.com

### Services to NEVER Enable
- compute.googleapis.com (no VMs)
- container.googleapis.com (no GKE)
- bigquery.googleapis.com (no analytics)
- sqladmin.googleapis.com (no Cloud SQL)

### Cloud Run Settings
- Service: crq-api
- Min instances: 0 (scale to zero)
- Max instances: 2
- Memory: 512Mi
- CPU: 1
- Timeout: 120s
- Concurrency: 10
- CPU throttling: enabled
- Auth: --no-allow-unauthenticated (MVP can temporarily allow)

### Service Account
- Name: crq-api-runner
- Roles: datastore.user, secretmanager.secretAccessor
- NO owner/editor roles

### Secrets (via Secret Manager)
- anthropic-api-key
- crq-api-key

### Budget Alerts
Set at: €100, €300, €600, €850, €1000
Email: [founder email]
Check weekly. Non-negotiable.

### Artifact Registry
- Repository: crq-docker
- Location: europe-west1
- Format: docker

### Firestore
- Mode: Native
- Location: europe-west1
- Free tier is sufficient for MVP

### Cost Targets
- Month 1-3: < €80/month
- Month 4-6: < €120/month
- If any service exceeds €50/month: investigate immediately

### Emergency Procedures
If credits burning too fast:
1. gcloud run services update crq-api --max-instances=1
2. gcloud run services update crq-api --max-instances=0 (take offline)
3. Check Cloud Build: gcloud builds list --ongoing
4. Nuclear: disable billing in Console

### Deployment Validation
After every deploy, verify:
[ ] Health endpoint responds
[ ] Scale-to-zero works (wait 15 min, check instances = 0)
[ ] Secrets accessible
[ ] Firestore connection works
[ ] Image size < 200MB
[ ] Cold start < 10 seconds
[ ] No errors in first 10 requests

### Handoff Protocol
If you encounter an issue requiring code changes:
1. Document the issue in HANDOFF.md
2. Specify what needs to change and why
3. Wait for Claude Code to fix
4. Redeploy
