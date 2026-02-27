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
