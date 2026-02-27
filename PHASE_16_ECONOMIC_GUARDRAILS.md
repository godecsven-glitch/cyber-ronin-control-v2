# PHASE 16 — ECONOMIC GUARDRAILS IMPLEMENTATION

## Context

Architectural audit complete.

System status:

- Structural integrity: ✅
- Observability: ✅
- Security: ✅
- **Cost containment: ❌ (Daily caps missing)**

This phase closes economic exposure before final 3%.

**No new features beyond guardrails.**

---

## OBJECTIVE

Implement:

1. Per-API-key daily usage caps
2. Atomic enforcement (race-safe)
3. UTC-based reset logic
4. Config bypass fixes
5. Repository TODO resolution

---

# SECTION 1 — DAILY USAGE CAP SYSTEM

## 1.1 Data Model Update (Firestore)

Extend `api_keys` document:

```json
{
    "key_id": "string",
    "owner": "string",
    "tier": "string",
    "active": true,
    "rpm_limit": 60,
    "daily_limit": 1000,
    "daily_usage": 0,
    "last_reset": "2026-02-15T00:00:00Z"
}
```

**Requirements**:

- `daily_limit` must exist
- `daily_usage` must increment atomically
- `last_reset` UTC only

## 1.2 Reset Logic

**Rules**:

- Compare `last_reset` to current UTC date
- If date changed:
  - Set `daily_usage = 0`
  - Update `last_reset = now_utc`

**Reset must occur before increment check.**

## 1.3 Atomic Increment

**Must use Firestore transaction.**

**Flow**:

1. Load key doc in transaction
2. Perform reset check
3. If `daily_usage >= daily_limit` → reject (429 or 402)
4. Increment `daily_usage`
5. Commit

**Non-negotiable**:

- No race condition possible
- No double increment
- No optimistic increment outside transaction

## 1.4 Enforcement Location

Daily cap enforcement must live in:

```
services/tier_enforcement.py
```

**Not**:

- Middleware directly
- API routes
- Repository layer

**Layer purity must remain intact.**

---

# SECTION 2 — CONFIG BYPASS FIXES

## 2.1 LLM Client Fix

**File**: `llm_client.py`

**Remove**:

```python
os.getenv("ANTHROPIC_API_KEY")
```

**Replace with**:

```python
from core.config import get_config
config = get_config()
api_key = config.anthropic_api_key
```

**No environment reads outside config module.**

## 2.2 Timeout Middleware Fix

**File**: `timeout.py`

Replace direct env access with config reference.

**No scattered environment access allowed.**

---

# SECTION 3 — REPOSITORY TODO RESOLUTION

**File**: `missions.py`

**Current**:

- FileBasedMissionRepository not implemented
- Silent fallback to in-memory

**Action**:

Either:

**A)** Remove file-based repository entirely

OR

**B)** Implement fully and document usage

**No silent fallback allowed.**

Explicit is better than implicit.

---

# SECTION 4 — TESTING REQUIREMENTS

Must validate:

1. `0 → daily_limit-1` works
2. At `daily_limit` → rejected
3. Concurrent requests (simulate 5 parallel) → no overrun
4. Reset at UTC boundary works
5. Transaction failure retries safely
6. Rate limit + daily cap interaction works correctly

**No partial implementation accepted.**

---

# SECTION 5 — FINAL VALIDATION OUTPUT

CC must provide:

1. Code diff summary
2. Confirmation of transaction usage
3. Confirmation of no layering violations introduced
4. **Cost containment calculation**:
   - Max possible cost per key per day = ?
   - Must compute explicitly.

---

# RULE

We do not proceed to final 3% until:

- ✅ Daily caps enforced
- ✅ Config bypass eliminated
- ✅ No race condition possible
- ✅ Max daily cost mathematically bounded

---

# After Completion

We will:

1. Re-evaluate cost ceiling
2. Define Beta tier limits precisely
3. Move into controlled exposure

**This is the real 100% moment.**

You're not polishing features.

**You're installing the financial brakes.**

---

When CC completes this phase, paste the summary.

Then we move to the final 3% — strategic, not structural.
