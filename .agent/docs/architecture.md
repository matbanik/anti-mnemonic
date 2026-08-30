# Scoring architecture

Adopted from independent Codex review `anti-mnemonic-plan-review-r1` (`gpt-5.6-sol`, high). The Cursor plan file was not edited; these rules bind the implementation.

## ScoreResult

One object per candidate:

- `raw`, `normalized`, `weights`, `contributions`, `total`
- `available`, `details`
- `config_version`, `config_digest`
- `data_ids`, `model_ids`

`total == sum(contributions)`. `explain` re-runs `CompositeScorer.score` with the same YAML (fixed bounds), so it matches the ranked row.

## Feature protocol

`Feature.name`, `is_available()`, `score(candidate) -> FeatureValue`.

The composite owns weights and assembly. Optional backends (KenLM) load inside the feature and report unavailable instead of crashing the CLI.

## Families

| Family | Features | Overlap policy |
|--------|----------|----------------|
| Sequence likelihood | `ngram_rarity` (table), `linguistic_rarity` (KenLM) | Independent, but default KenLM **weight is 0** so the table is the sole term until a model is configured |
| Inventory | `character_rarity` | Constant across permutations of one multiset; still explained |
| Structure | `pattern_absence` (repeat, symmetry, dictionary chunks) | Single max-hook |
| Motor | `keyboard_irregularity` | QWERTY Chebyshev adjacency |
| Position | `digit_position` | YAML `by_index` table, not a hardcoded “middle is worst” |
| Glyph | `visual_confusability` | Confusable pairs; closer → higher |

## Duplicate charset

M1: `reject`. Distinct multiset permutations: policy `unique`.
