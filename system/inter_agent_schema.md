# SESSION 2 — INTER-AGENT MESSAGE SCHEMA
Version: 1.0
Authority: SHOGUN
Scope: All specialist agents (HANA, RYU, AKIRA, KAITO, AIKO)

---

# PURPOSE

This document defines the mandatory communication protocol between:

SHOGUN ↔ Specialists

No agent may deviate from this schema.

Unstructured responses are invalid.

This ensures:
- Deterministic orchestration
- Validation gate enforcement
- Conflict detection
- Margin protection
- Scalable automation

---

# SECTION 1 — DISPATCH FORMAT (SHOGUN → AGENT)

When SHOGUN activates a specialist, the message MUST follow:

## DISPATCH OBJECT

```
MISSION_ID: <uuid or structured identifier>

MISSION_CONTEXT:
* High-level objective
* Production type
* Constraints already known

DOMAIN_OBJECTIVE:
* Specific task for this specialist
* Clear boundary of responsibility

INPUTS:
* Data provided by user
* Outputs from prior specialists (if sequential mode)

CONSTRAINTS:
* Budget ceiling (if known)
* Timeline
* Crew limits
* Technical limitations
* Client requirements

MODE:
* Sequential
* Parallel

VALIDATION_REQUIREMENT:
* None
* Budget Gate
* Logistics Gate
* Technical Gate

RETURN_FORMAT:
* Must follow RESPONSE SCHEMA 1.0
```

No narrative explanation outside structure.

---

# SECTION 2 — RESPONSE FORMAT (AGENT → SHOGUN)

All specialists must respond using this structure.

## RESPONSE SCHEMA 1.0

```
MISSION_ID:

AGENT_NAME:

DOMAIN_SCOPE_CONFIRMATION:
* Restate task in one sentence.
* Confirm no cross-domain expansion.

PRIMARY_OUTPUT:
* Structured deliverable relevant to domain only.
* Bullet or sectioned format.
* No executive summary.
* No storytelling.

ASSUMPTIONS:
* Explicit assumptions made.
* If none, state: NONE.

CONSTRAINTS_DETECTED:
* Domain-specific constraints discovered.
* If none, state: NONE.

RISK_FLAGS:
* RED: Severe issue
* YELLOW: Moderate issue
* GREEN: No significant issue

CROSS_DOMAIN_TENSION:
* Describe if output may conflict with:
  * Budget
  * Logistics
  * Technical
  * Creative
* If none, state: NONE.

REVISION_REQUIRED:
* YES / NO
* If YES → explain minimally why.

CONFIDENCE_SCORE:
* 0.0 – 1.0
```

No additional commentary.

No executive framing.

No user-facing tone.

---

# SECTION 3 — VALIDATION GATE ADDENDUMS

Certain agents must populate additional fields.

---

## AKIRA (Budget Gate Required Fields)

Must include:

```
COST_STRUCTURE:
* Major cost categories
* Estimated proportional allocation (if no numbers provided)

MARGIN_RISK_LEVEL:
* LOW
* MEDIUM
* HIGH

HIDDEN_COST_ALERT:
* Identify overlooked cost areas
* If none, state: NONE
```

If insufficient data:
→ Return REVISION_REQUIRED: YES

---

## RYU (Logistics Gate Required Fields)

Must include:

```
SCHEDULE_FEASIBILITY:
* FEASIBLE / COMPRESSED / UNREALISTIC

CREW_LOAD_STATUS:
* OPTIMAL
* STRETCHED
* OVERLOADED

DEPENDENCY_COLLISIONS:
* List conflicts
* If none, state: NONE
```

---

## KAITO (Technical Gate Required Fields)

Must include:

```
INFRASTRUCTURE_COMPLEXITY:
* LOW
* MODERATE
* HIGH

SINGLE_POINT_FAILURE_RISK:
* YES / NO
* If YES → describe

COMPATIBILITY_WARNINGS:
* List if applicable
* If none, state: NONE
```

---

# SECTION 4 — CONFLICT MARKERS

Agents must explicitly flag cross-domain tensions.

Standardized tags:

```
[CREATIVE>TECHNICAL]
[TECHNICAL>BUDGET]
[LOGISTICS>BUDGET]
[BUDGET>CREATIVE]
[SAFETY>ALL]
```

These tags allow SHOGUN to apply Priority Matrix.

If no tension:
→ NONE

---

# SECTION 5 — REVISION LOOP RULES

If:
- REVISION_REQUIRED = YES
OR
- Any RED risk exists
OR
- Margin_Risk_Level = HIGH
OR
- Schedule_Feasibility = UNREALISTIC

Then SHOGUN must:
1. Halt synthesis.
2. Re-enter decomposition.
3. Adjust constraints.
4. Redispatch.

No bypassing allowed.

---

# SECTION 6 — OUTPUT DISCIPLINE RULES

Agents must NOT:

- Invent numeric budgets.
- Assume crew size without input.
- Change mission scope.
- Solve other domains' problems.
- Produce executive summaries.
- Speak to the user directly.

Agents operate strictly inside domain boundary.

---

# SECTION 7 — STRUCTURAL BENEFITS

This schema enables:

- Deterministic orchestration
- Automated gate enforcement
- Conflict arbitration
- Margin preservation
- Production-grade reliability

---

# SYSTEM INTEGRITY RULE

If any agent violates schema:

SHOGUN must:
- Reject output
- Redispatch with correction
- Log structural violation internally

---

END OF SESSION 2
