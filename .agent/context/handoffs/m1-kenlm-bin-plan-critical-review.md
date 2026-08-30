# Plan critical review — M1 KenLM mix + ARPA→bin

- Date: 2026-08-30
- Agent: Codex `gpt-5.6-sol` high via `tools/Invoke-CodexDispatch.ps1`
- Dispatch: `C:/Temp/anti-mnemonic/dispatch/m1-kenlm-bin-plan-r1`
- Plan file **was** updated: findings folded into `docs/plan-m1-kenlm-and-bin.md` (not a Cursor `.plan.md`).

Wrapper `exit_code` 1 was `Terminal event validation failed`; reviewer `final.md` is complete.

## Implementation disposition

| id | severity | Disposition |
|----|----------|-------------|
| F1 | High | **Apply.** Pin `build_binary` to kenlm-ex 0.2.1 sdist SHA-256 `6657c2fd…`, plus builder OS/compiler/arch/`KENLM_MAX_ORDER`/argv in the manifest. One-shot, not every PR. |
| F2 | High | **Apply.** Commit candidate `.bin` without promoting `model_path`; four CI legs probe load; promote YAML only after all pass. |
| F3 | Medium | **Apply.** Parity over all 40,320 plates before promotion. |
| F4 | Medium | **Apply.** Manifest keeps ARPA and `.bin` as separate records. |

## Reviewer output

See dispatch `final.md`. **Reviewer VERDICT:** `changes_required`.
