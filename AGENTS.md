# Anti-Mnemonic — Agent Instructions

Experimental local CLI that ranks vanity-license-plate strings by predicted anti-memorability. Higher score = predicted harder to remember. **Not a validated cognitive test.**

## Commands

```bash
uv sync --group dev
uv run pytest
uv run ruff check src tests
uv run pyright
uv run antimnemonic rank --characters ZQXJKVB8 --top 100 --config config/baseline.yaml
uv run antimnemonic explain Q8VXZBKJ
uv run antimnemonic compare --left config/baseline.yaml --right config/default.yaml
```

## Scoring contract (non-negotiable)

- Weights and feature bounds live in YAML only (`config/default.yaml`, `config/baseline.yaml`).
- Normalization is **fixed bounds**, never min-max over a ranking batch.
- Rank, export, and `explain` consume the same `ScoreResult` (raw, normalized, contributions, digest).
- Zero-weight or unavailable features contribute 0.
- Equal bounds → normalized 0 (zero-variance).
- Ties break by candidate lexicographic order.
- Duplicate input symbols: `duplicate_charset: reject` (default).

See `.agent/docs/architecture.md`.

## TDD

Write the failing test first. Never weaken assertions to make a test pass. Bug fixes need a regression test first.

## KenLM

Optional extra `kenlm-ex` (`LGPL-2.1-or-later`), import name `kenlm`. Do not commit `models/*.arpa` or `models/*.bin`. Default `linguistic_rarity` weight is 0.

## Independent review

This agent does not author its own `approved` verdict. Dispatch plan review via `tools/Invoke-CodexDispatch.ps1` (`-Model gpt-5.6-sol`, `-ReasoningEffort high` for architecture). Never bare `codex exec`. Cursor Agent CLI is not a reviewer.

Human approval is required for git commit, push, and GitHub repo create/release.

## Layout note

Cursor auto-discovers skills under `.agents/skills/` (and `.cursor/skills/`). Workflows and session context live under `.agent/`. Do not put `SKILL.md` only in `.agent/skills/`.
