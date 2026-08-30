---
name: add-feature-scorer
description: Adds a scoring feature plugin with YAML weight, bounds, ScoreResult fields, tests, and explain output. Use when adding or changing antimnemonic features.
---

# Add a feature scorer

1. Name it in `FEATURE_NAMES` (`types.py`) and `config/*.yaml` weights + bounds.
2. Implement `Feature` (`name`, `is_available`, `score` → `FeatureValue` with **higher raw = more anti-mnemonic**).
3. Register in `features/build_features`.
4. Tests: fixture with known raw/normalized values; `explain` matches `rank` for the same candidate.
5. Do not min-max over a batch. Use YAML `bounds`.
