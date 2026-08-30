# Anti-Mnemonic — Agent Instructions

Experimental local CLI that ranks vanity-license-plate strings by predicted anti-memorability. Higher score = predicted harder to remember. **Not a validated cognitive test.**

## Commands

```bash
uv sync --group dev
uv run pytest
uv run ruff check src tests tools
uv run pyright
uv run antimnemonic rank --characters ZQXJKVB8 --top 100 --config config/baseline.yaml
uv run antimnemonic rank --characters ZQXJKVB8 --top 20 --config config/baseline-kenlm.yaml
uv run antimnemonic explain Q8VXZBKJ
uv run antimnemonic compare --left config/baseline.yaml --right config/default.yaml
uv run antimnemonic compare --left config/baseline.yaml --right config/baseline-kenlm.yaml
```

## Scoring contract (non-negotiable)

- Weights and feature bounds live in YAML only (`config/default.yaml`, `config/baseline.yaml`).
- Normalization is **fixed bounds**, never min-max over a ranking batch.
- Rank, export, and `explain` consume the same `ScoreResult` (raw, normalized, contributions, digest).
- Zero-weight features contribute 0. Positive-weight unavailable features fail closed (`ConfigError`).
- Equal bounds → normalized 0 (zero-variance).
- Ties break by candidate lexicographic order.
- Duplicate input symbols: `duplicate_charset: reject` (default).

See `.agent/docs/architecture.md`.

## TDD

Write the failing test first. Never weaken assertions to make a test pass. Bug fixes need a regression test first.

## KenLM

Core dependency `kenlm-ex` (`LGPL-2.1-or-later`), import name `kenlm`. Python `>=3.12,<3.14`. Default ranking uses `data/kenlm_chars.arpa`; config digest includes model SHA-256. Do not commit `models/*.arpa` or `models/*.bin`. Frozen M1 (`config/baseline.yaml`) keeps `linguistic_rarity` at weight 0. M1-plus-KenLM is `config/baseline-kenlm.yaml`. Query on Windows does not need WSL. `compile-lm` / `.bin` is load-speed only and is not required to rank.

## Independent review

This agent does not author its own `approved` verdict. Dispatch plan review via `tools/Invoke-CodexDispatch.ps1` (`-Model gpt-5.6-sol`, `-ReasoningEffort high` for architecture). Never bare `codex exec`. Cursor Agent CLI is not a reviewer.

Human approval is required for git commit, push, and GitHub repo create/release.

## Layout note

Cursor auto-discovers skills under `.agents/skills/` (and `.cursor/skills/`). Workflows and session context live under `.agent/`. Do not put `SKILL.md` only in `.agent/skills/`.
