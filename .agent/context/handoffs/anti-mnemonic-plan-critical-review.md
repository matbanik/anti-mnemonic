# Plan critical review — anti-mnemonic (Cursor plan)

- Date: 2026-08-30
- Agent: Codex `gpt-5.6-sol` high via `P:/zorivest/tools/Invoke-CodexDispatch.ps1`
- Dispatch: `C:/Temp/zorivest/dispatch/anti-mnemonic-plan-review-r1`
- Plan file was **not** edited (execution instruction). Findings bound the implementation instead.

## Implementation disposition

| id | severity | Disposition |
|----|----------|-------------|
| F-1 | High | **Applied.** `ScoreResult` + fixed-bound YAML + `explain`/`rank` share `CompositeScorer.score`. |
| F-2 | High | **Applied.** `tests/test_composite_oracle.py` exact totals, weight-swap, zero-variance, disabled, ties. |
| F-3 | Medium | **Applied.** KenLM default weight 0; character rarity documented as multiset-invariant. |
| F-4 | Medium | **Applied.** `Feature` protocol; KenLM loads inside the feature. |
| F-5 | Medium | **Applied.** `duplicate_charset: reject` plus `unique` policy tests. |
| F-6 | Low | **Applied.** SPDX `LGPL-2.1-or-later`; optional extra; KenLM CI smoke job. |

Round 2 Codex re-dispatch of the **unedited** plan file would repeat F-1/F-2. Corrections live in code and `.agent/docs/architecture.md`.

## Reviewer output

The plan targets a local Python CLI that ranks all 40,320 permutations of `ZQXJKVB8` using a configurable heuristic where higher means predicted harder to remember, while clearly disclaiming cognitive validity.

**Reviewer VERDICT:** `changes_required` (pre-implementation). See dispatch `final.md` for the full table (F-1…F-6) and A1–A10 checklist.
