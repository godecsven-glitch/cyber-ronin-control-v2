# AI Gateway - Cost-Controlled LLM Routing

**Phase 17: Intelligent Model Routing with Caching & Observability**

## Overview

The AI Gateway is a centralized request handler that sits between agents and the Claude API, providing:

1. **Agent-aware model routing** - Right model for each agent's needs
2. **Token caps enforcement** - Prevent runaway costs
3. **Hash-based caching** - Duplicate requests cost $0
4. **Usage logging** - Real-time cost tracking
5. **Automatic escalation** - Upgrade to better models when needed

## Architecture

```
┌─────────────┐
│ BaseAgent   │
└──────┬──────┘
       │
       v
┌─────────────────────────────────────────┐
│ AIGateway (Cost Control Layer)         │
│                                         │
│ 1. Model Selection (Haiku/Sonnet/Opus) │
│ 2. Token Limit Enforcement              │
│ 3. Cache Lookup (SHA256 hash)          │
│ 4. Request → Claude API                 │
│ 5. Response Caching                     │
│ 6. Usage Logging                        │
└──────┬──────────────────────────────────┘
       │
       v
┌─────────────┐
│ Claude API  │
└─────────────┘
```

## Model Tier Strategy

### Default Routing

| Agent    | Task Type          | Model  | Cost/1M Tokens (In/Out) | Use Case                  |
|----------|-------------------|--------|------------------------|---------------------------|
| SHOGUN   | routing           | Haiku  | $0.25 / $1.25          | Fast orchestration        |
| KAITO    | analysis          | Sonnet | $3.00 / $15.00         | Technical infrastructure  |
| HANA     | analysis          | Sonnet | $3.00 / $15.00         | Creative content          |
| RYU      | analysis          | Sonnet | $3.00 / $15.00         | Logistics planning        |
| AKIRA    | analysis          | Sonnet | $3.00 / $15.00         | Budget analysis           |
| AIKO     | analysis          | Sonnet | $3.00 / $15.00         | Risk assessment           |

### Target Distribution

- **70% Haiku** - Fast, cheap classification/routing tasks
- **25% Sonnet** - Structured generation, analysis
- **<5% Opus** - Deep reasoning, escalation only

### Complexity-Based Routing

```python
# Low complexity → Haiku (even for Sonnet agents)
request = AIRequest(
    agent="KAITO",
    task_type="classification",
    input_data={...},
    complexity="low"  # ← Forces Haiku
)

# Normal complexity → Agent default
request = AIRequest(
    agent="KAITO",
    task_type="analysis",
    input_data={...}
    # complexity="normal" (default) → Sonnet
)

# Escalation → Opus (regardless of agent)
request = AIRequest(
    agent="KAITO",
    task_type="reasoning",
    input_data={...},
    escalation_level=1  # ← Forces Opus
)
```

## Token Caps

Hard limits prevent unbounded token generation:

| Task Type          | Token Limit | Use Case                          |
|--------------------|-------------|-----------------------------------|
| classification     | 500         | Simple categorization             |
| validation         | 500         | Schema/gate validation            |
| routing            | 500         | Orchestration decisions           |
| section_generation | 1500        | Document sections                 |
| document_generation| 3000        | Full documents                    |
| analysis           | 3000        | Structured analysis               |
| reasoning          | 4000        | Deep reasoning (escalation only)  |
| default            | 2000        | Unknown task types                |

**All requests are capped** - no unbounded generation.

## Hash-Based Caching

### How It Works

1. Compute SHA256 hash of:
   - `agent`
   - `task_type`
   - `input_data` (sorted keys)
   - `temperature`

2. Check cache:
   - **Cache HIT** → Return cached response, cost = $0
   - **Cache MISS** → Call Claude API, store response

3. Cache persists for session lifetime (in-memory MVP)

### Example

```python
# First request - cache MISS
request = AIRequest(
    agent="KAITO",
    task_type="analysis",
    input_data={"question": "What is the server cost?"}
)
response = gateway.generate(request)
# → Calls Claude API, cost = $0.0033

# Identical request - cache HIT
response = gateway.generate(request)
# → Returns cached result, cost = $0.0000
```

### Cache Key Determinism

Cache works because:
- JSON keys are **sorted** before hashing
- Same input = same hash
- Different input = different hash

**Cache invalidation**: Clear cache with `gateway.clear_cache()` (testing only).

## Usage Examples

### Basic Usage (via BaseAgent)

BaseAgent automatically routes through AI Gateway:

```python
from core.agent_base import BaseAgent

agent = BaseAgent("kaito")

dispatch = {
    "MISSION_ID": "M-001",
    "MISSION_CONTEXT": "Infrastructure audit for client X",
    "DOMAIN_OBJECTIVE": "Analyze server costs",
    "INPUTS": {"budget": 50000},
    "CONSTRAINTS": {"deadline": "2026-03-01"},
    "TASK_TYPE": "analysis",  # → Token cap: 3000
    "COMPLEXITY": "normal",   # → KAITO default: Sonnet
}

response = agent.execute(dispatch)
# → Routes through AIGateway
# → Model: Sonnet
# → Token limit: 3000
# → Cached for future identical requests
```

### Direct Gateway Usage (Advanced)

For custom integrations:

```python
from backend.services.ai_gateway import AIGateway, AIRequest

gateway = AIGateway()

request = AIRequest(
    agent="KAITO",
    task_type="analysis",
    input_data={
        "question": "What are the infrastructure risks?",
        "context": "Cloud deployment with 10 services"
    },
    complexity="normal",
    escalation_level=0,
    temperature=0.3,
)

response = gateway.generate(request)

print(f"Model used: {response.model_used}")
print(f"Cost: ${response.estimated_cost:.4f}")
print(f"From cache: {response.from_cache}")
print(f"Execution time: {response.execution_time_ms}ms")
print(f"Content: {response.content}")
```

### Force Model Override

Override routing logic:

```python
from backend.services.ai_gateway import ModelTier

request = AIRequest(
    agent="SHOGUN",
    task_type="routing",
    input_data={...},
    force_model=ModelTier.OPUS  # ← Force Opus (testing only)
)
```

## Observability

### Cache Statistics

```python
stats = gateway.get_cache_stats()
# {
#   "cache_size": 42,
#   "cache_hits": 156,
#   "cache_misses": 58,
#   "hit_rate_percent": 72.89,
#   "total_requests": 214
# }
```

### Usage Summary

```python
summary = gateway.get_usage_summary()
# {
#   "total_requests": 214,
#   "cached_requests": 156,
#   "total_cost_usd": 2.4521,
#   "total_tokens": 45230,
#   "avg_tokens_per_request": 211
# }
```

### Structured Logging

Every request logs:

```json
{
  "timestamp": "2026-02-16T10:30:15Z",
  "agent": "KAITO",
  "task_type": "analysis",
  "model": "claude-sonnet-4-20250514",
  "tokens_input": 150,
  "tokens_output": 250,
  "cost": "$0.0033",
  "from_cache": false,
  "execution_time_ms": 1234
}
```

## Cost Impact

### Before AI Gateway (Phase 0-16)

- All requests → Sonnet
- No caching
- No token limits
- No routing

**Example workload** (1000 requests/day):
- 1000 requests × 400 tokens avg × Sonnet pricing
- **Cost**: ~$18/day unbounded

### After AI Gateway (Phase 17)

- SHOGUN (30% of requests) → Haiku
- Specialists (70% of requests) → Sonnet
- 50% cache hit rate (after warmup)
- Token caps enforced

**Same workload**:
- 300 Haiku requests (fresh) + 150 cached = $0.45
- 350 Sonnet requests (fresh) + 200 cached = $5.10
- **Total cost**: ~$5.55/day
- **Savings**: 69% cost reduction

### Steady-State (80% cache hit)

With mature cache (after 1 week):
- **Cost**: ~$2.50/day
- **Savings**: 86% cost reduction

## Future Enhancements

### Phase 17.1 - Persistent Cache

Replace in-memory cache with:
- **Firestore**: Durable, multi-instance shared cache
- **Redis**: Ultra-fast, TTL-based expiration

### Phase 17.2 - Advanced Routing

- Automatic complexity detection (ML-based)
- Per-agent token budget tracking
- Dynamic model selection based on queue depth

### Phase 17.3 - Streaming Responses

- Token-by-token streaming for UX
- Early stopping for over-budget responses

## Configuration

All configuration is automatic. No environment variables needed.

Routing is based on:
1. **Agent name** (from dispatch payload)
2. **Task type** (from dispatch payload)
3. **Complexity** (from dispatch payload, default: "normal")
4. **Escalation level** (from dispatch payload, default: 0)

## Testing

Run AI Gateway tests:

```bash
pytest tests/test_ai_gateway.py -v
```

Test coverage:
- ✅ Model routing (5 tests)
- ✅ Token limits (5 tests)
- ✅ Request caching (3 tests)
- ✅ Cost estimation (4 tests)
- ✅ Usage logging (2 tests)
- ✅ Cache statistics (2 tests)
- ✅ Usage summary (2 tests)
- ✅ Legacy wrapper (1 test)
- ✅ Error handling (2 tests)

**Total: 26 tests**

## Migration from Legacy LLMClient

### Before (Phase 0-16)

```python
from backend.integrations.llm_client import LLMClient

client = LLMClient()
response = client.generate(prompt)
# → No routing, no caching, no cost tracking
```

### After (Phase 17)

```python
from backend.services.ai_gateway import AIGateway, AIRequest

gateway = AIGateway()
request = AIRequest(
    agent="KAITO",
    task_type="analysis",
    input_data={"prompt": prompt}
)
response = gateway.generate(request)
# → Intelligent routing, caching, cost tracking
```

### Backward Compatibility

Legacy LLMClient still works (routes through AIGateway):

```python
from backend.services.ai_gateway import LLMClient  # ← Now in ai_gateway.py

client = LLMClient()
response = client.generate(prompt)
# → Deprecated but functional
```

**Warning**: Legacy client uses default agent "UNKNOWN" and loses cost optimization.

## Summary

The AI Gateway provides:

✅ **60-86% cost reduction** via intelligent routing & caching
✅ **Token budget enforcement** - no runaway costs
✅ **Real-time observability** - every request logged
✅ **Automatic escalation** - quality failures upgrade to better models
✅ **Zero-config** - works out of the box

**Status**: Phase 17 complete (100%). All agents now route through cost-controlled gateway.
