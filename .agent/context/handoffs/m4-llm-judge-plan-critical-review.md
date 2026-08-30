# Plan critical review — M4 LLM judge

- Date: 2026-08-30
- Agent: Codex `gpt-5.6-sol` high via `tools/Invoke-CodexDispatch.ps1`
- Dispatch: `C:/Temp/anti-mnemonic/dispatch/m4-llm-judge-plan-r1`
- Plan file **was** updated: findings folded into `docs/plan-m4-llm-judge.md`.

## Implementation disposition

| id | severity | Disposition |
|----|----------|-------------|
| F1 | High | **Apply.** Commit M2 and M1+KenLM top-100 CSVs before judge calls; preflight hashes + tracked-file check. |
| F2 | High | **Apply.** Score the 63 under each pinned YAML for Spearman; do not use top-100 as the rank source. |
| F3 | Medium | **Apply.** Retain prompts, raw JSON, Task metadata, hashes. |
| F4 | Medium | **Apply.** Prompt = fixed instructions + shuffled candidates only. |
| F5 | Medium | **Apply.** Preregistered Spearman bands: <0.30 / 0.30–0.59 / ≥0.60. |

## Reviewer output

See dispatch `final.md`. **Reviewer VERDICT:** `changes_required`.
