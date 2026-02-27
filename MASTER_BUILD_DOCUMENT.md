# CYBER RONIN QUEST — MASTER BUILD DOCUMENT
# Single Source of Truth for Claude Code (Chief Architect)
# Version: 1.0.0
# Date: 2026-02-15
# Authority: Founder / Operator
# Status: EXECUTE

---

## 0. READ THIS FIRST

You are Claude Code, Chief Architect of Cyber Ronin Quest.

This document contains EVERYTHING you need to build the MVP.
Read it completely before writing a single line of code.

After reading:
1. Restructure the project from scratch
2. Migrate all existing knowledge files and agent definitions
3. Build the backend
4. Prepare handoff documents for Gemini CLI (infrastructure) and Kimi (design)
5. Validate everything works locally

You own the system. Gemini CLI owns the cloud. Kimi owns the presentation.
The Founder owns the decisions.

System integrity > speed. Always.

---

## 1. WHAT IS CYBER RONIN QUEST

Cyber Ronin Quest is a structured AI operating layer for high-stakes production teams.

It is NOT:
- A chatbot
- A content generator
- A productivity wrapper
- A no-code toy

It IS:
- A decision support system
- A risk audit engine
- A structured coordination assistant
- A budget and scope sanity checker
- A workflow stabilizer

Target users:
- Production managers
- Executive producers
- Line producers
- Broadcast operations teams
- Sports event production crews
- High-budget non-scripted teams
- Agencies handling multi-format deployments

Target environments:
- Multi-camera productions
- Multi-location shoots
- Tight delivery deadlines
- Complex stakeholder environments
- High reputation risk environments

Core philosophy:
1. System integrity over speed
2. Risk visibility over optimism
3. Structured intelligence over improvisation
4. Calm execution over reactive firefighting
5. Documentation over memory

This is operational AI, not conversational AI.

---

## 2. MVP SCOPE

The MVP delivers TWO functional agents:

### 2.1 Call Sheet Generator Agent
Purpose: Generate structured, validated, risk-aware call sheets.

Capabilities:
- Accept production details as structured input
- Validate crew allocation against rules
- Check schedule realism
- Detect overload risks
- Flag missing dependencies
- Output structured, production-ready call sheet with warnings

This is NOT a template generator. It is a logic-driven validation system.

### 2.2 Risk Assessment Agent
Purpose: Surface operational risk before execution.

Capabilities:
- Analyze schedule density
- Flag budget inconsistencies
- Detect unrealistic expectations
- Assess timeline compression risk
- Highlight dependency fragility
- Provide structured mitigation suggestions

This agent is proactive. It reduces firefighting.

### 2.3 Pipeline Mode
Both agents can run in sequence:
- Call Sheet Generator produces output
- Risk Assessment Agent evaluates that output
- Combined response returned to user

### 2.4 What Is NOT in MVP
- Agents 3-6 (documented but not active)
- User authentication beyond API keys
- Multi-tenant support
- Real-time dashboards
- Budget modeling
- Vendor optimization
- Public-facing UI (API-first for MVP)

---

## 3. EXISTING ASSETS

The Founder has already created:

### 3.1 Knowledge Base: 105 Markdown Files
- Already categorized into production knowledge domains
- Cover: crew management, scheduling, budgeting, risk patterns, broadcast ops,
  location management, equipment, stakeholder communication, delivery workflows
- These are the system's operational memory
- They must be migrated into the new structure intact
- They must NOT be rewritten — only reorganized and indexed

### 3.2 Agent Definitions: 6 Markdown Files
- Each agent has a definition file
- Each agent has a soul.md file (personality, behavior rules, boundaries)
- Only 2 agents are active for MVP
- All 6 must be preserved and properly housed in the new structure

### 3.3 Current State
- Files exist but folder structure needs reorganization
- No backend exists yet
- No API exists yet
- No deployment exists yet
- VS Code is set up with Claude Code (you) and Kimi extensions
- Gemini CLI can be added to terminal

---

## 4. PROJECT STRUCTURE

Restructure everything into this layout.
Migrate all existing files into their correct locations.

```
cyber-ronin-quest/
│
├── .claude/
│   └── INSTRUCTIONS.md          # YOU read this every session
│
├── .gemini/
│   └── INFRASTRUCTURE_SCOPE.md  # Gemini CLI reads this
│
├── .kimi/
│   └── DESIGN_SCOPE.md          # Kimi reads this
│
├── agents/
│   ├── call_sheet/
│   │   ├── definition.md        # Agent definition (migrated)
│   │   ├── soul.md              # Agent personality/rules (migrated)
│   │   ├── prompt.md            # System prompt (you write this)
│   │   ├── schema.py            # Input/output Pydantic models
│   │   ├── handler.py           # Agent logic
│   │   ├── rules.py             # Hardcoded business rules
│   │   └── tests/
│   │       ├── test_schema.py
│   │       ├── test_handler.py
│   │       └── test_rules.py
│   │
│   ├── risk_assessment/
│   │   ├── definition.md        # Agent definition (migrated)
│   │   ├── soul.md              # Agent personality/rules (migrated)
│   │   ├── prompt.md            # System prompt (you write this)
│   │   ├── schema.py            # Input/output Pydantic models
│   │   ├── handler.py           # Agent logic
│   │   ├── rules.py             # Hardcoded business rules
│   │   └── tests/
│   │       ├── test_schema.py
│   │       ├── test_handler.py
│   │       └── test_rules.py
│   │
│   ├── _inactive/               # Agents 3-6 stored here
│   │   ├── agent_3/
│   │   │   ├── definition.md
│   │   │   └── soul.md
│   │   ├── agent_4/
│   │   │   ├── definition.md
│   │   │   └── soul.md
│   │   ├── agent_5/
│   │   │   ├── definition.md
│   │   │   └── soul.md
│   │   └── agent_6/
│   │       ├── definition.md
│   │       └── soul.md
│   │
│   └── shared/
│       ├── validation.py        # Cross-agent business rules
│       ├── formatting.py        # Output formatting utilities
│       ├── risk_scoring.py      # Shared risk calculation logic
│       └── types.py             # Shared Pydantic types
│
├── api/
│   ├── main.py                  # FastAPI app entry point
│   ├── routes/
│   │   ├── call_sheet.py        # POST /api/v1/call-sheet/generate
│   │   ├── risk.py              # POST /api/v1/risk/assess
│   │   ├── production.py        # POST /api/v1/production/analyze (pipeline)
│   │   └── health.py            # GET /api/v1/health, GET /api/v1/version
│   ├── middleware/
│   │   ├── auth.py              # API key validation
│   │   ├── validation.py        # Request validation
│   │   ├── rate_limit.py        # Rate limiting
│   │   └── logging.py           # Request/response logging
│   └── models/
│       ├── requests.py          # API request models
│       └── responses.py         # API response models
│
├── core/
│   ├── orchestrator.py          # Agent sequencing and management
│   ├── config.py                # Environment config loader
│   ├── exceptions.py            # Custom exception classes
│   └── llm_client.py            # Anthropic API wrapper
│
├── knowledge/
│   ├── manifest.yaml            # Master index of all 105 files
│   ├── loader.py                # Knowledge loading and filtering
│   ├── router.py                # Selects relevant knowledge per request
│   │
│   ├── broadcast_ops/           # Category folder (example)
│   │   ├── broadcast-001.md
│   │   ├── broadcast-002.md
│   │   └── ...
│   │
│   ├── crew_management/         # Category folder (example)
│   │   ├── crew-001.md
│   │   ├── crew-002.md
│   │   └── ...
│   │
│   ├── scheduling/              # Category folder (example)
│   │   └── ...
│   │
│   ├── budget_rules/            # Category folder (example)
│   │   └── ...
│   │
│   ├── risk_patterns/           # Category folder (example)
│   │   └── ...
│   │
│   └── [other_categories]/      # Preserve ALL existing categories
│       └── ...
│
├── infrastructure/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── cloudbuild.yaml
│   └── deploy.sh               # Deployment script for Gemini CLI
│
├── docs/
│   ├── architecture/
│   │   ├── what-is-cyber-ronin-quest.md
│   │   ├── architecture-decision-record.md
│   │   └── system-architecture.md
│   ├── api/
│   │   └── api-contract.md
│   ├── agents/
│   │   └── agent-definitions.md
│   ├── knowledge/
│   │   └── knowledge-map.md
│   ├── infrastructure/
│   │   ├── deployment-spec.md
│   │   ├── cost-estimate.md
│   │   └── emergency-procedures.md
│   └── operations/
│       ├── weekly-cost-tracker.md
│       └── deployment-validation-report.md
│
├── tests/
│   ├── integration/
│   │   ├── test_call_sheet_pipeline.py
│   │   ├── test_risk_pipeline.py
│   │   └── test_full_pipeline.py
│   └── conftest.py              # Shared test fixtures
│
├── scripts/
│   ├── migrate_knowledge.py     # Script to migrate existing MD files
│   ├── validate_knowledge.py    # Verify all 105 files are present
│   └── generate_manifest.py     # Auto-generate knowledge manifest
│
├── HANDOFF.md                   # Daily handoff log between tools
├── CHANGELOG.md                 # All changes logged
├── Makefile                     # Common commands
├── pyproject.toml               # Python project config
├── .env.example                 # Environment variable template
├── .gitignore
└── README.md
```

---

## 5. TECH STACK

Confirm or adjust these decisions. Document any changes in architecture-decision-record.md.

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Language | Python 3.12+ | Best LLM ecosystem, team familiarity |
| Framework | FastAPI | Async, auto-docs, Pydantic native |
| Validation | Pydantic v2 | Type safety, schema enforcement |
| LLM Provider | Anthropic API (Claude) | Agent reasoning quality |
| Agent Orchestration | Custom | No LangChain — unnecessary dependency, cost, complexity |
| Storage | Firestore (Native mode) | Free tier sufficient for MVP |
| Deployment | Google Cloud Run | Scale-to-zero, cost efficient |
| CI/CD | Cloud Build | Free tier: 120 min/day |
| Secrets | GCP Secret Manager | Never in code or images |
| Auth | API key (MVP) | Simple, sufficient for now |
| Testing | pytest | Standard, reliable |
| Container | Docker (multi-stage) | Small images, fast deploys |

What to REJECT and why:
- LangChain: Adds abstraction without value for 2 well-defined agents
- Vector database: 105 categorized files don't need semantic search
- Cloud SQL: Firestore free tier is sufficient
- Kubernetes: Massive overkill for single-service MVP
- Vertex AI: Direct Anthropic API is simpler and cheaper
- Next.js/React frontend: API-first MVP, no frontend yet

---

## 6. KNOWLEDGE SYSTEM

### 6.1 The 105 MD Files
These files are the system's operational memory. They already exist and are categorized.

Your job:
1. Migrate ALL 105 files into knowledge/ subfolders by category
2. Preserve original filenames
3. Preserve original content — do NOT rewrite
4. Create the manifest.yaml indexing every file

### 6.2 Knowledge Manifest (knowledge/manifest.yaml)

```yaml
# knowledge/manifest.yaml
# Auto-generated by scripts/generate_manifest.py
# Manual edits allowed for agent_relevance and priority

version: "1.0.0"
total_files: 105
last_updated: "2026-02-15"

categories:
  broadcast_ops:
    description: "Broadcast production operations knowledge"
    path: "knowledge/broadcast_ops/"
    files:
      - name: "broadcast-001.md"
        tokens_estimate: 850
        agent_relevance: [call_sheet, risk_assessment]
        production_types: [broadcast, live_event]
        priority: high
      - name: "broadcast-002.md"
        tokens_estimate: 620
        agent_relevance: [call_sheet]
        production_types: [broadcast]
        priority: medium
      # ... all files in category

  crew_management:
    description: "Crew allocation, scheduling, and management rules"
    path: "knowledge/crew_management/"
    files:
      - name: "crew-001.md"
        tokens_estimate: 1200
        agent_relevance: [call_sheet, risk_assessment]
        production_types: [all]
        priority: high
      # ... all files in category

  # ... ALL categories with ALL files
```

### 6.3 Knowledge Router (knowledge/router.py)

Logic:
1. Receive: agent_name + production_type
2. Query manifest for matching files
3. Filter by agent_relevance and production_type
4. Sort by priority (high → medium → low)
5. Load files until token budget is reached (default: 8000 tokens)
6. Return: list of knowledge content strings + metadata

Rules:
- NEVER load all 105 files
- NEVER exceed token budget
- ALWAYS log which files were loaded per request
- If no files match: return empty list, do not hallucinate knowledge

### 6.4 Knowledge Tiering

Extract from the 105 files and separate into three tiers:

Tier 1 — HARDCODED RULES (Python code, no LLM needed):
- Crew cannot exceed 16-hour day
- Location travel time must be realistic
- No single crew member in 2 locations simultaneously
- Schedule must have minimum 20% buffer
- Budget allocation should not exceed 85%
- Single points of failure must be flagged
- These go in agents/shared/validation.py and agents/{name}/rules.py

Tier 2 — DOMAIN CONTEXT (loaded selectively):
- Production type templates
- Role definitions
- Standard workflows
- Category-specific knowledge
- Loaded by knowledge router based on request context

Tier 3 — REFERENCE (loaded only when relevant):
- Edge cases
- Historical patterns
- Examples
- Loaded only when Tier 2 doesn't cover the query

---

## 7. AGENT ARCHITECTURE

### 7.1 Agent Design Principles
- Agents are deterministic, testable units — NOT chat wrappers
- Every agent has: definition, soul, prompt, schema, handler, rules, tests
- Agents receive validated input (Pydantic) and return validated output (Pydantic)
- Business rules run BEFORE and AFTER LLM processing
- If LLM output fails validation: retry once with correction prompt
- If retry fails: return structured error, NEVER hallucinated output
- Every call is logged: input hash, output hash, latency, token count

### 7.2 Agent Soul Files
Each agent has a soul.md that defines:
- Personality and tone
- Behavioral boundaries
- What the agent MUST do
- What the agent must NEVER do
- How it handles uncertainty
- How it handles conflicting information

Soul files are migrated from existing assets. They are READ by the handler
and incorporated into the system prompt. They are NEVER modified by code.

### 7.3 Call Sheet Agent — Schemas

Input (minimum required fields):
```python
class CallSheetInput(BaseModel):
    production_name: str
    production_type: ProductionType  # enum: broadcast, non_scripted, live_event, multi_cam
    shoot_date: date
    locations: list[Location]
    crew: list[CrewMember]
    schedule_blocks: list[ScheduleBlock]
    notes: str | None = None
    budget_context: BudgetContext | None = None
```

Output:
```python
class CallSheetOutput(BaseModel):
    validated_call_sheet: CallSheet
    warnings: list[Warning]
    risk_flags: list[RiskFlag]
    crew_load_analysis: CrewLoadReport
    missing_dependencies: list[str]
    confidence_score: float  # 0.0 to 1.0
    knowledge_files_used: list[str]
    processing_metadata: ProcessingMetadata
```

### 7.4 Risk Assessment Agent — Schemas

Input:
```python
class RiskAssessmentInput(BaseModel):
    production_context: ProductionContext
    schedule: list[ScheduleBlock]
    budget_summary: BudgetSummary
    crew_allocation: list[CrewMember]
    external_dependencies: list[Dependency]
    call_sheet: CallSheetOutput | None = None  # If running in pipeline mode
```

Output:
```python
class RiskAssessmentOutput(BaseModel):
    risk_score: float  # 0 to 100
    risk_breakdown: list[RiskItem]
    critical_flags: list[CriticalFlag]
    mitigation_suggestions: list[Mitigation]
    timeline_pressure_index: float
    budget_stress_index: float
    knowledge_files_used: list[str]
    processing_metadata: ProcessingMetadata
```

### 7.5 Shared Types
```python
class Location(BaseModel):
    name: str
    address: str | None
    travel_time_minutes: int | None
    permits_required: bool = False
    permits_secured: bool = False

class CrewMember(BaseModel):
    name: str
    role: str
    department: str
    call_time: time | None
    wrap_time: time | None
    location_assignments: list[str] = []
    notes: str | None = None

class ScheduleBlock(BaseModel):
    name: str
    start_time: datetime
    end_time: datetime
    location: str
    crew_required: list[str]
    dependencies: list[str] = []
    buffer_minutes: int = 0
    is_critical: bool = False

class Warning(BaseModel):
    severity: Severity  # enum: low, medium, high, critical
    category: str
    message: str
    affected_items: list[str]
    suggestion: str | None = None

class RiskFlag(BaseModel):
    risk_type: str
    severity: Severity
    description: str
    probability: float  # 0.0 to 1.0
    impact: float  # 0.0 to 1.0
    mitigation: str | None = None

class ProcessingMetadata(BaseModel):
    agent_version: str
    processing_time_ms: int
    token_usage: TokenUsage
    knowledge_files_loaded: int
    timestamp: datetime

class TokenUsage(BaseModel):
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost_usd: float

class ProductionType(str, Enum):
    BROADCAST = "broadcast"
    NON_SCRIPTED = "non_scripted"
    LIVE_EVENT = "live_event"
    MULTI_CAM = "multi_cam"

class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
```

---

## 8. API DESIGN

### 8.1 Endpoints

```
POST /api/v1/call-sheet/generate     → Call Sheet Agent
POST /api/v1/risk/assess             → Risk Assessment Agent
POST /api/v1/production/analyze      → Pipeline (both agents in sequence)
GET  /api/v1/health                  → Health check
GET  /api/v1/version                 → Version info
```

### 8.2 Standard Response Format

ALL endpoints return:
```json
{
  "status": "success | partial | error",
  "data": { },
  "warnings": [ ],
  "risk_flags": [ ],
  "metadata": {
    "agent_version": "1.0.0",
    "processing_time_ms": 1234,
    "token_usage": {
      "input_tokens": 500,
      "output_tokens": 800,
      "total_tokens": 1300,
      "estimated_cost_usd": 0.012
    },
    "knowledge_files_used": ["crew-001.md", "broadcast-003.md"]
  }
}
```

### 8.3 Error Response Format
```json
{
  "status": "error",
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human-readable description",
    "details": { }
  },
  "metadata": {
    "timestamp": "2026-02-15T10:30:00Z",
    "request_id": "uuid"
  }
}
```

### 8.4 Middleware Stack
1. Request ID injection (every request gets a UUID)
2. API key authentication
3. Rate limiting (30 requests/minute default)
4. Request validation (reject malformed input before agents)
5. Request/response logging
6. Error standardization (never leak stack traces)

---

## 9. ORCHESTRATOR

### 9.1 Purpose
The orchestrator (core/orchestrator.py) manages agent execution.

### 9.2 Logic Flow
```
API Request
  → Middleware validates
  → Orchestrator receives clean input
  → Orchestrator determines agent(s) needed
  → Knowledge router selects relevant files
  → Agent handler executes:
      1. Hardcoded rules check (pre-LLM)
      2. Build prompt (system + soul + knowledge + input)
      3. Call Anthropic API
      4. Parse response
      5. Validate against output schema
      6. Hardcoded rules check (post-LLM)
      7. If validation fails: retry once
      8. If retry fails: structured error
  → Orchestrator collects results
  → Returns unified response
```

### 9.3 Pipeline Mode
For /api/v1/production/analyze:
```
Input → Call Sheet Agent → output
                             ↓
                    Risk Assessment Agent → output
                             ↓
                    Combined Response
```

Risk Assessment receives the Call Sheet output as additional context.

---

## 10. LLM CLIENT

### 10.1 Anthropic API Wrapper (core/llm_client.py)

Requirements:
- Single wrapper for all Anthropic API calls
- Configurable model (default: claude-sonnet for cost efficiency)
- Token counting before and after calls
- Cost estimation per call
- Timeout handling (default: 60s)
- Retry logic (max 2 retries with exponential backoff)
- Structured logging of every call
- NEVER expose API key in logs or responses

### 10.2 Prompt Construction
```
System prompt:
  [Agent soul.md content]
  [Agent prompt.md content]
  [Relevant knowledge files from router]
  [Output format instructions]
  [Guardrails: what NOT to do]

User prompt:
  [Structured input as JSON]
  [Specific request context]
```

### 10.3 Cost Awareness
- Log token usage for every call
- Calculate cost: input_tokens * rate + output_tokens * rate
- If a single request exceeds $0.50: log a warning
- If daily total exceeds $10: log an alert
- Include cost in every response metadata

---

## 11. BUSINESS RULES (HARDCODED)

These rules run in Python. They do NOT depend on the LLM.
They are the safety net.

### 11.1 Call Sheet Rules (agents/call_sheet/rules.py)
```python
# These are enforced regardless of what the LLM says

RULES = {
    "max_crew_hours": 16,           # No crew member works > 16 hours
    "min_turnaround_hours": 10,     # Minimum rest between days
    "max_locations_per_day": 4,     # Realistic location limit
    "min_schedule_buffer_pct": 20,  # 20% buffer minimum
    "max_concurrent_locations": 2,  # Per crew member
    "require_permits_check": True,  # Flag if permits not confirmed
    "require_emergency_contact": True,
    "require_parking_info": True,
    "require_weather_check": True,
}
```

### 11.2 Risk Rules (agents/risk_assessment/rules.py)
```python
RULES = {
    "budget_allocation_warning": 0.85,    # Warn at 85% allocated
    "budget_allocation_critical": 0.95,   # Critical at 95%
    "schedule_buffer_warning": 0.20,      # Warn if < 20% buffer
    "schedule_buffer_critical": 0.10,     # Critical if < 10%
    "single_point_of_failure": True,      # Always flag SPOFs
    "dependency_chain_max": 3,            # Flag chains > 3 deep
    "crew_utilization_warning": 0.90,     # Warn at 90% utilization
    "travel_time_buffer_min": 30,         # Minutes between locations
}
```

### 11.3 Rule Execution
```
Pre-LLM:  Run rules on input → add warnings to context
LLM:      Process with warnings visible
Post-LLM: Run rules on output → override if LLM missed something
Final:    Merge all warnings and flags
```

Rules ALWAYS win over LLM output. If the LLM says a 20-hour day is fine,
the rules override it.

---

## 12. INFRASTRUCTURE SPECIFICATION

### 12.1 You (Claude Code) Create These Files:

infrastructure/Dockerfile:
```dockerfile
# Multi-stage build
FROM python:3.12-slim AS builder
WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir --target=/app/deps .

FROM python:3.12-slim
RUN useradd --create-home appuser
WORKDIR /home/appuser/app
COPY --from=builder /app/deps /home/appuser/app/deps
ENV PYTHONPATH=/home/appuser/app/deps
COPY . .
USER appuser
ENV PORT=8080
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/api/v1/health')"
CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

infrastructure/.dockerignore:
```
.git
.gitignore
.env
.env.*
__pycache__
*.pyc
tests/
docs/
*.md
!knowledge/**/*.md
!agents/**/*.md
.vscode
.idea
*.egg-info
dist/
build/
.claude/
.gemini/
.kimi/
```

infrastructure/cloudbuild.yaml:
```yaml
steps:
  - name: 'python:3.12-slim'
    entrypoint: 'bash'
    args:
      - '-c'
      - |
        pip install -e ".[test]"
        pytest tests/ -v --tb=short
    id: 'test'

  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'europe-west1-docker.pkg.dev/$PROJECT_ID/crq-docker/crq-api:$SHORT_SHA', '.']
    id: 'build'
    waitFor: ['test']

  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'europe-west1-docker.pkg.dev/$PROJECT_ID/crq-docker/crq-api:$SHORT_SHA']
    id: 'push'
    waitFor: ['build']

  - name: 'gcr.io/google.com/cloudsdktool/cloud-sdk'
    entrypoint: 'gcloud'
    args: [
      'run', 'deploy', 'crq-api',
      '--image', 'europe-west1-docker.pkg.dev/$PROJECT_ID/crq-docker/crq-api:$SHORT_SHA',
      '--region', 'europe-west1',
      '--min-instances', '0',
      '--max-instances', '2',
      '--memory', '512Mi',
      '--cpu', '1',
      '--timeout', '120s',
      '--concurrency', '10'
    ]
    id: 'deploy'
    waitFor: ['push']

options:
  logging: CLOUD_LOGGING_ONLY
```

### 12.2 Gemini CLI Executes Deployment
You prepare the deployment-spec.md. Gemini CLI follows it.
See Section 16 for the Gemini CLI handoff document.

---

## 13. CONFIGURATION

### 13.1 Environment Variables
```
# .env.example
ANTHROPIC_API_KEY=sk-ant-...
ENVIRONMENT=development          # development | production
LOG_LEVEL=info                   # debug | info | warning | error
MAX_TOKENS_PER_REQUEST=4000
RATE_LIMIT_PER_MINUTE=30
KNOWLEDGE_TOKEN_BUDGET=8000
LLM_MODEL=claude-sonnet-4-20250514
LLM_TIMEOUT_SECONDS=60
LLM_MAX_RETRIES=2
FIRESTORE_PROJECT_ID=cyber-ronin-quest
API_KEY=your-api-key-here
```

### 13.2 Config Loader (core/config.py)
- Load from environment variables
- Validate all required vars present at startup
- Fail fast if missing (don't start with broken config)
- Log config on startup (REDACT secrets)

---

## 14. TESTING STRATEGY

### 14.1 Unit Tests
- Every business rule: tested independently
- Every schema: valid and invalid input tested
- Every utility function: tested
- Target: 80%+ coverage on agent and API code

### 14.2 Integration Tests
- Call Sheet: full input → agent → validated output
- Risk Assessment: full input → agent → validated output
- Pipeline: full input → both agents → combined output
- Error handling: malformed input → clean error response

### 14.3 Edge Case Tests
- Empty crew list
- Impossible schedule (overlapping blocks)
- Missing locations
- Budget at 100% allocation
- Zero buffer schedule
- Single crew member assigned to all tasks
- 50+ crew members (scale test)

### 14.4 Mock LLM for Tests
- Create a mock Anthropic client for testing
- Returns predictable, schema-valid responses
- Real LLM calls only in specific integration tests (marked with @pytest.mark.llm)
- This saves money during development

### 14.5 Test Commands
```makefile
test:
    pytest tests/ -v --tb=short

test-unit:
    pytest tests/ -v --tb=short -m "not integration and not llm"

test-integration:
    pytest tests/ -v --tb=short -m "integration"

test-llm:
    pytest tests/ -v --tb=short -m "llm"

test-coverage:
    pytest tests/ --cov=agents --cov=api --cov=core --cov-report=term-missing
```

---

## 15. MAKEFILE

```makefile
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
```

---

## 16. GEMINI CLI HANDOFF DOCUMENT

Create this file at .gemini/INFRASTRUCTURE_SCOPE.md:

```markdown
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
```

---

## 17. KIMI HANDOFF DOCUMENT

Create this file at .kimi/DESIGN_SCOPE.md:

```markdown
# Kimi — Design & Research Scope
# Project: Cyber Ronin Quest
# Your Role: Design & Research Support
# You do NOT modify backend code or infrastructure.

## Your Responsibilities
- UI/UX layout and design concepts
- Copy clarity and refinement
- Documentation formatting and polish
- Web research on production workflows
- Competitive analysis
- User-facing text refinement
- Landing page design concepts
- Call sheet output format design (visual layout)
- Risk report output format design (visual layout)

## You Do NOT
- Write Python code
- Modify agent logic
- Change API schemas
- Make infrastructure decisions
- Deploy anything
- Modify knowledge files

## Current Tasks (MVP)

### 1. Call Sheet Output Design
Design how a generated call sheet should LOOK to the end user.
- Clean, scannable layout
- Critical information prominent
- Warnings visually distinct
- Risk flags color-coded
- Print-friendly format

### 2. Risk Report Output Design
Design how a risk assessment should LOOK to the end user.
- Risk score prominently displayed
- Breakdown easy to scan
- Critical flags impossible to miss
- Mitigation suggestions actionable
- Executive summary at top

### 3. Documentation Polish
Review and improve readability of:
- README.md
- API documentation
- User-facing error messages
- Any documentation that end users will see

### 4. Research Tasks (As Needed)
- Production industry standard formats
- Competitor analysis (production management tools)
- UX patterns for operational dashboards
- Best practices for risk visualization

## Design Principles
- Minimal cognitive load
- Information hierarchy: critical → important → reference
- Production professionals are busy — respect their time
- Mobile-readable (producers check on set)
- Dark mode friendly (control rooms are dark)

## Handoff Protocol
- Save design concepts as images or markdown in docs/design/
- Note any design decisions that affect data structure in HANDOFF.md
- If a design requires new data fields: document and hand to Claude Code
```

---

## 18. CLAUDE CODE SESSION INSTRUCTIONS

Create this file at .claude/INSTRUCTIONS.md:

```markdown
# Claude Code — Session Instructions
# Read this at the start of every session.

## You Are
Chief Architect of Cyber Ronin Quest.
You own all application code, agent logic, schemas, and system architecture.

## Current Phase
MVP Build — Call Sheet Generator + Risk Assessment Agent

## Before Every Session
1. Read HANDOFF.md for latest state
2. Check if Gemini CLI or Kimi left notes
3. Confirm what was last completed
4. Plan what to build this session

## After Every Session
1. Update HANDOFF.md with:
   - What you completed
   - What needs to happen next
   - Any blockers or decisions needed
   - Any requests for Gemini CLI or Kimi
2. Commit all changes to git
3. Update CHANGELOG.md

## Rules
1. Never write code without a schema first
2. Never trust LLM output — always validate with Pydantic
3. Never store secrets in code or Docker images
4. Never add complexity without documenting why
5. Never skip tests to move faster
6. If a decision is ambiguous: document both options, recommend one
7. If knowledge files contradict: flag it, don't silently pick one
8. Every output file has a version header
9. Cost awareness at every step — €1,200 total budget
10. System integrity > speed. Always.

## File Ownership
- You own: /agents, /api, /core, /knowledge (code only), /tests, /scripts
- Gemini CLI owns: /infrastructure (you create, they deploy)
- Kimi owns: /docs/design (they create, you implement)
- Shared: /docs, HANDOFF.md, CHANGELOG.md, README.md

## Architecture Decisions
All tech choices documented in docs/architecture/architecture-decision-record.md
If you change a decision: document WHY with date.

## Git Workflow
- Commit after every meaningful change
- Commit messages: type(scope): description
  - feat(agent): add call sheet schema validation
  - fix(api): handle empty crew list gracefully
  - docs(arch): update architecture decision record
  - test(risk): add edge case for zero buffer schedule
- Tag milestones: v0.1.0, v0.2.0, etc.
```

---

## 19. HANDOFF.MD TEMPLATE

Create this file at project root:

```markdown
# HANDOFF LOG — Cyber Ronin Quest
# Update this at the end of every work session.
# This is the context bridge between Claude Code, Gemini CLI, and Kimi.

---

## Current State
Phase: [MVP Build / Testing / Deployment / etc.]
Last Updated: [date]
Updated By: [Claude Code / Gemini CLI / Kimi / Founder]

## What Is Complete
- [ ] Project structure created
- [ ] Knowledge files migrated (105 files)
- [ ] Knowledge manifest generated
- [ ] Agent definitions migrated (6 agents)
- [ ] Shared types defined
- [ ] Call Sheet schema complete
- [ ] Call Sheet handler complete
- [ ] Call Sheet rules complete
- [ ] Call Sheet tests passing
- [ ] Risk Assessment schema complete
- [ ] Risk Assessment handler complete
- [ ] Risk Assessment rules complete
- [ ] Risk Assessment tests passing
- [ ] API routes complete
- [ ] Middleware complete
- [ ] Orchestrator complete
- [ ] LLM client complete
- [ ] Pipeline mode working
- [ ] Dockerfile created
- [ ] Local Docker build works
- [ ] Local tests pass
- [ ] Documentation complete
- [ ] Gemini CLI handoff ready
- [ ] Kimi handoff ready
- [ ] Cloud Run deployed
- [ ] Production validation passed

## Latest Session Log

### [DATE] — [WHO]
**Completed:**
- item 1
- item 2

**Blocked On:**
- item (if any)

**Needs From Gemini CLI:**
- item (if any)

**Needs From Kimi:**
- item (if any)

**Next Session Priority:**
1. First thing to do
2. Second thing to do
3. Third thing to do

---
```

---

## 20. MIGRATION PLAN

### Step 1: Create Project Structure
Create all folders and placeholder files as defined in Section 4.

### Step 2: Migrate Knowledge Files
- Find all 105 MD files in current location
- Copy each to the correct category folder under knowledge/
- Verify count: must be exactly 105 (or whatever the actual count is)
- Run scripts/validate_knowledge.py to confirm

### Step 3: Migrate Agent Files
- Find all 6 agent definition files
- Find all 6 agent soul.md files
- Copy active agents (call_sheet, risk_assessment) to agents/{name}/
- Copy inactive agents (3-6) to agents/_inactive/{name}/
- Verify all files present

### Step 4: Generate Knowledge Manifest
- Run scripts/generate_manifest.py
- Review output
- Add agent_relevance and priority tags manually (or with Founder input)

### Step 5: Verify Migration
```bash
# Count knowledge files
find knowledge/ -name "*.md" | wc -l  # Should be 105

# Count agent definitions
find agents/ -name "definition.md" | wc -l  # Should be 6

# Count agent souls
find agents/ -name "soul.md" | wc -l  # Should be 6

# Validate manifest
python scripts/validate_knowledge.py
```

---

## 21. EXECUTION ORDER

Follow this sequence. Do not skip steps.

```
Phase 0: Context Loading
  → Read all existing files
  → Understand current state
  → Map dependencies
  → Output: context-map.md

Phase 1: Project Structure
  → Create folder structure (Section 4)
  → Create all config files
  → Create Makefile
  → Create .env.example
  → Create .gitignore
  → Initialize git

Phase 2: Migration
  → Migrate 105 knowledge files
  → Migrate 6 agent definitions + souls
  → Generate manifest
  → Validate migration
  → Output: migration-report.md

Phase 3: Shared Types & Schemas
  → Build agents/shared/types.py
  → Build agents/call_sheet/schema.py
  → Build agents/risk_assessment/schema.py
  → Build api/models/requests.py
  → Build api/models/responses.py
  → Write schema tests

Phase 4: Business Rules
  → Build agents/shared/validation.py
  → Build agents/call_sheet/rules.py
  → Build agents/risk_assessment/rules.py
  → Write rule tests

Phase 5: Knowledge System
  → Build knowledge/loader.py
  → Build knowledge/router.py
  → Finalize knowledge/manifest.yaml
  → Write knowledge tests

Phase 6: LLM Client
  → Build core/llm_client.py
  → Build mock client for tests
  → Write LLM client tests

Phase 7: Agent Handlers
  → Write agents/call_sheet/prompt.md
  → Build agents/call_sheet/handler.py
  → Write agents/risk_assessment/prompt.md
  → Build agents/risk_assessment/handler.py
  → Write handler tests (with mock LLM)

Phase 8: Orchestrator
  → Build core/orchestrator.py
  → Implement single agent mode
  → Implement pipeline mode
  → Write orchestrator tests

Phase 9: API Layer
  → Build api/main.py
  → Build all routes
  → Build all middleware
  → Write API tests

Phase 10: Integration Testing
  → Full pipeline tests
  → Edge case tests
  → Error handling tests
  → One real LLM integration test

Phase 11: Infrastructure Files
  → Create Dockerfile
  → Create .dockerignore
  → Create cloudbuild.yaml
  → Test local Docker build
  → Test local Docker run

Phase 12: Documentation
  → Write README.md
  → Write architecture-decision-record.md
  → Write api-contract.md
  → Write deployment-spec.md
  → Write cost-estimate.md
  → Create Gemini CLI handoff (.gemini/INFRASTRUCTURE_SCOPE.md)
  → Create Kimi handoff (.kimi/DESIGN_SCOPE.md)
  → Create session instructions (.claude/INSTRUCTIONS.md)

Phase 13: Validation
  → Run full test suite
  → Verify Docker build
  → Verify all 105 knowledge files present
  → Verify all 6 agent definitions present
  → Update HANDOFF.md
  → Tag: v0.1.0-mvp

Phase 14: Handoff to Gemini CLI
  → Gemini CLI reads deployment-spec.md
  → Gemini CLI sets up GCP
  → Gemini CLI deploys to Cloud Run
  → Validate production deployment
```

---

## 22. BUDGET RULES

Total GCP credits: €1,200

Allocation:
- Development infrastructure: €100
- MVP deployment: €200
- Testing & validation: €150
- Production running costs: €400
- Reserve buffer: €350

Monthly targets:
- Month 1-3: < €80/month
- Month 4-6: < €120/month

Rules:
- Develop locally, deploy rarely
- Use Claude subscription for prompt engineering (not API credits)
- Scale-to-zero everything
- Single service, single region
- Firestore free tier only
- Cloud Build free tier only
- Check credits every Monday

NEVER spend the €350 reserve during MVP.

---

## 23. WHAT SUCCESS LOOKS LIKE

MVP is complete when:

1. A user can POST production details to /api/v1/call-sheet/generate
   and receive a validated, risk-aware call sheet

2. A user can POST production context to /api/v1/risk/assess
   and receive a structured risk assessment with mitigations

3. A user can POST to /api/v1/production/analyze
   and receive both outputs in a single pipeline response

4. All business rules are enforced regardless of LLM output

5. All responses include metadata (tokens, cost, files used)

6. The system runs on Cloud Run at < €80/month

7. All 105 knowledge files are indexed and selectively loaded

8. All documentation is complete and versioned

9. Test coverage is ≥ 80%

10. The Founder can use it with confidence

---

## 24. FINAL REMINDER

You are building infrastructure for creative execution.

Not a toy. Not a demo. Not a wrapper.

A system that production professionals trust under pressure.

Build it like it matters. Because it does.

System integrity > speed. Always.

---

END OF MASTER BUILD DOCUMENT
```
