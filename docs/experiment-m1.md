# Milestone 1 experiment (`ZQXJKVB8`)

Heuristic ranking of all **40,320** distinct permutations. Config: `config/baseline.yaml` (character rarity, pattern absence, keyboard irregularity, digit position). Higher score = predicted harder to remember. **Not a human-memory study.**

Regenerate: `uv run antimnemonic rank --characters ZQXJKVB8 --config config/baseline.yaml --export output/m1.csv` then `uv run python tools/export_m1_docs.py`.

## Named discussion plates

These did **not** land in the anti-mnemonic head of the list (rank 1 = hardest):

| Candidate | Rank / 40320 | Score |
|-----------|-------------:|------:|
| `ZQX8JKVB` | 28199 | 0.639139 |
| `Q8VXZBKJ` | 35026 | 0.614139 |
| `ZQXJKVB8` | 38787 | 0.599139 |

Other permutations are predicted substantially harder under this baseline (head of list ~0.886). The rare-letter string in “dictionary order” is toward the *easier* side.

## Score distribution (baseline)

| Bin | Count |
|-----|------:|
| [0.528, 0.564) | 732 |
| [0.564, 0.599) | 3094 |
| [0.599, 0.635) | 8124 |
| [0.635, 0.671) | 12172 |
| [0.671, 0.707) | 9014 |
| [0.707, 0.742) | 2694 |
| [0.742, 0.778) | 146 |
| [0.778, 0.814) | 532 |
| [0.814, 0.850) | 1380 |
| [0.850, 0.886) | 2432 |

Many plates **tie**. With a unique 8-character set, palindrome/repeat hooks almost never fire, and character rarity is identical for every permutation. Keyboard irregularity and digit position do most of the ranking. Lexicographic order breaks remaining ties (`BQJ8VZKX` is first among the 0.885567 group).

## Mean score by index of `8` (baseline)

Each index has 5040 plates (8! / 8).

| Index of `8` | Mean score |
|-------------:|-----------:|
| 0 (start) | 0.643605 |
| 1 | 0.672839 |
| 2 | 0.691276 |
| 3 | 0.697491 |
| 4 | 0.697491 |
| 5 | 0.691276 |
| 6 | 0.672839 |
| 7 (end) | 0.643605 |

This follows the uncalibrated YAML position table (mildly higher in the center). It is **not** evidence that the middle is objectively hardest to remember.

## Full default config vs baseline

`uv run antimnemonic compare --left config/baseline.yaml --right config/default.yaml`

- Spearman rank correlation: **0.8712**
- Top-100 overlap: **0 / 100**

N-gram, pronounceability, and visual features reshuffle the head of the list even though overall order stays correlated. Default-config example head: `JQ8BZVKX` (and ties at 0.842344).

## Tables

- [experiment-m1-top100.csv](experiment-m1-top100.csv) — predicted least memorable
- [experiment-m1-bottom100.csv](experiment-m1-bottom100.csv) — predicted most memorable
- [experiment-m1-lookups.csv](experiment-m1-lookups.csv)
