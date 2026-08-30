# Plan critical review — KenLM first-class

- Date: 2026-08-30
- Agent: Codex `gpt-5.6-sol` high via `tools/Invoke-CodexDispatch.ps1`
- Dispatch: `C:/Temp/anti-mnemonic/dispatch/kenlm-first-class-plan-r1`
- Plan file was **not** edited (execution instruction). Findings bound the implementation instead.

## Implementation disposition

| id | severity | Disposition |
|----|----------|-------------|
| F-1 | High | **Apply.** SHA-256 of enabled KenLM model bytes in config digest, `ScoreResult.model_ids`, CSV/JSON, `explain`. Regression: mutated model bytes change digest. |
| F-2 | High | **Apply.** `requires-python = ">=3.12,<3.14"`; `.python-version` 3.12; document Windows x86-64 wheels; CI 3.12 and 3.13. |
| F-3 | Medium | **Apply.** Default-config `explain Q8VXZBKJ` smoke on Ubuntu and Windows; assert starter ARPA digest matches manifest. |
| F-4 | Medium | **Apply.** Named work: PG #35 *The Time Machine* (H.G. Wells); URL, source hash, strip PG header/footer; corpus/model manifest. |
| F-5 | Medium | **Apply.** Deterministic preprocess (NFC, A-Z0-9 per whitespace token); calibrate `log10_lo`/`log10_hi` on all 40,320 `ZQXJKVB8` log10 scores (extrema). |
| F-6 | Medium | **Apply.** Catch `Model()` failures; `CompositeScorer` fail-closed at construction for positive-weight unavailable features; weight 0 never fails. Tests: missing/malformed/valid × zero/positive weight. |

Round 2 of the unedited plan would repeat F-1/F-2. Corrections live in code and `.agent/docs/architecture.md`.

## Reviewer output

See dispatch `final.md`. **Reviewer VERDICT:** `changes_required`.
