---
description: Draft a plan, then immediately dispatch Codex plan review. Human gate before coding in Cursor.
---

# Create plan

1. Read AGENTS.md, `.agent/docs/architecture.md`, `.agent/context/current-focus.md`.
2. Write a short plan (scope, files, tests). Do not invent M5 recall data.
3. Dispatch `/plan-critical-review` via `tools/Invoke-CodexDispatch.ps1`.
4. Fold High/Critical findings into the plan or implementation notes.
5. Stop for an explicit human "proceed" before coding (Cursor plan_to_exec_gate).
