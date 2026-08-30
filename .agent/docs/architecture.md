# Scoring architecture

Adopted from independent Codex review `anti-mnemonic-plan-review-r1` (`gpt-5.6-sol`, high), then KenLM first-class review `kenlm-first-class-plan-r1`. Cursor plan files were not edited; these rules bind the implementation.

## ScoreResult

One object per candidate:

- `raw`, `normalized`, `weights`, `contributions`, `total`
- `available`, `details`
- `config_version`, `config_digest`
- `data_ids`, `model_ids` (`path#sha256=…` for KenLM)

`config_digest` includes the SHA-256 of the KenLM model file when `kenlm.model_path` resolves to a file. Replacing ARPA bytes without changing YAML still changes the digest.

`total == sum(contributions)`. `explain` re-runs `CompositeScorer.score` with the same YAML (fixed bounds), so it matches the ranked row.

## Feature protocol

`Feature.name`, `is_available()`, `score(candidate) -> FeatureValue`.

The composite owns weights and assembly. Backends load inside the feature. **Positive weight and unavailable → `ConfigError` at construction.** Weight 0 never fails (contribution 0).

## Families

| Family | Features | Overlap policy |
|--------|----------|----------------|
| Sequence likelihood | `linguistic_rarity` (KenLM), `ngram_rarity` (table) | KenLM is the primary full-sequence term (default weight 0.14). Table n-grams stay smaller (0.08), not zero. Character frequency is a separate inventory term (constant on one multiset). |
| Inventory | `character_rarity` | Constant across permutations of one multiset; still explained |
| Structure | `pattern_absence` (repeat, symmetry, dictionary chunks) | Single max-hook |
| Motor | `keyboard_irregularity` | QWERTY Chebyshev adjacency |
| Position | `digit_position` | YAML `by_index` table, not a hardcoded “middle is worst” |
| Glyph | `visual_confusability` | Confusable pairs; closer → higher |

## Why KenLM for sequence likelihood

Character-level interpolated modified Kneser-Ney (queried with `kenlm-ex`) is the local CPU scorer for “how English-like is this 8-character string.” It is not a model of human memory. Word-level LMs and GPU transformers are the wrong job. CSV n-grams remain a shallower companion feature. See the KenLM first-class plan verdict.

Windows 11 ranking uses `kenlm-ex` wheels (`cp312`/`cp313` `win_amd64`). `lmplz` / `build_binary` are optional and Linux/CI-first. Python is pinned `>=3.12,<3.14` to match published wheels.

`config/baseline-kenlm.yaml` keeps the four M1 0.25 weights and adds `linguistic_rarity` 0.14 (ceiling 1.14). Frozen M1 is still `config/baseline.yaml`.

## Duplicate charset

M1: `reject`. Distinct multiset permutations: policy `unique`.
