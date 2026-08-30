---
name: rank-and-explain
description: Runs and extends the antimnemonic rank, explain, compare, and export CLI. Use when changing CLI output, CSV/JSON columns, or digit-position grouping.
---

# Rank and explain

- `rank` generates permutations, scores every candidate, sorts by `(-total, candidate)`.
- `--export` / `--json` write the full ranking with per-feature normalized values, contributions, `config_digest`, and `model_sha256`.
- `explain` must call `CompositeScorer.score` only — no second formula.
- Group mean scores by index of a digit (default `8`).
- `compare` reports Spearman correlation and top-N overlap between two YAML configs.
