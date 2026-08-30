# `.agent/` workspace

Not a copy of the Zorivest harness. Small files only.

| Path | Role |
|------|------|
| `docs/architecture.md` | Scoring contract, Feature protocol, overlap policy |
| `docs/commands.md` | Exact `uv` commands |
| `workflows/` | Playbooks (`create-plan`, `plan-critical-review`, `tdd-implementation`, `quality-gate`, `cli-dispatch`) |
| `context/` | `current-focus.md`, rolling handoffs |
| `schemas/review-verdict.schema.json` | Optional structured Codex verdict |

**Skills** (Cursor-discoverable) live in **`.agents/skills/`**, not here.

Dispatch wrapper: `tools/Invoke-CodexDispatch.ps1` (cwd `P:/anti-mnemonic`, receipts `C:/Temp/anti-mnemonic/dispatch/`).
