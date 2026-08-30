# Milestone 1+KenLM experiment (`config/baseline-kenlm.yaml`)

Heuristic ranking of all **40,320** distinct `ZQXJKVB8` permutations with the four M1 family weights (0.25 each) **plus** KenLM `linguistic_rarity` at 0.14. Weights need not sum to 1; this mix’s ceiling is **1.14**. Higher score = predicted harder to remember. **Not a human-memory study.** Frozen M1 remains [`config/baseline.yaml`](../config/baseline.yaml).

Starter model: [`data/kenlm_chars.arpa`](../data/kenlm_chars.arpa) (same file as M2). `.bin` conversion was **not** used; it would not move these totals.

Regenerate: `uv run antimnemonic rank --characters ZQXJKVB8 --config config/baseline-kenlm.yaml --export output/m1-kenlm.csv` then `uv run python tools/export_m1_kenlm_docs.py`.

## Head vs 0.835979 and vs M1 0.885567

M2 default-config head was tied at **0.835979** (`ZB8QVKXJ` first). M1 four-family head was **~0.885567** (`BQJ8VZKX` group).

This mix’s head is **1.018454** (`ZBX8KQVJ` first). That is **above both** 0.835979 and 0.885567. The printed 6-decimal tie group has **34** plates. Exact IEEE equality is a 3-way tie: `ZBX8KQVJ`, `ZKX8BQVJ`, `ZKXB8QVJ`.

`ZB8QVKXJ` (M2 head) is rank **36** here at **1.010954**. `BQJ8VZKX` (M1 head) is rank **1744** at **0.957212**.

## Named discussion plates

Rank 1 = predicted hardest under this mix:

| Candidate | Rank / 40320 | Score |
|-----------|-------------:|------:|
| `ZQXJKVB8` | 29536 | 0.732026 |
| `Q8VXZBKJ` | 28132 | 0.737757 |
| `ZQX8JKVB` | 24574 | 0.747918 |
| `BQJ8VZKX` | 1744 | 0.957212 |
| `ZB8QVKXJ` | 36 | 1.010954 |

## Versus Milestone 1 and Milestone 2

```bash
uv run antimnemonic compare --left config/baseline.yaml --right config/baseline-kenlm.yaml
uv run antimnemonic compare --left config/default.yaml --right config/baseline-kenlm.yaml
```

| Pair | Spearman | Top-100 overlap |
|------|---------:|----------------:|
| M1 `baseline.yaml` vs this mix | 0.8361 | 0 / 100 |
| M2 `default.yaml` vs this mix | 0.9080 | 52 / 100 |

Adding KenLM on top of M1 reshuffles the head completely vs frozen M1 (overlap 0) while staying closer to the default eight-feature mix than M1 did.

## Score distribution

| Bin | Count |
|-----|------:|
| [0.5812, 0.6250) | 55 |
| [0.6250, 0.6687) | 789 |
| [0.6687, 0.7124) | 5034 |
| [0.7124, 0.7561) | 12652 |
| [0.7561, 0.7999) | 13247 |
| [0.7999, 0.8436) | 4008 |
| [0.8436, 0.8873) | 306 |
| [0.8873, 0.9310) | 1142 |
| [0.9310, 0.9747) | 2119 |
| [0.9747, 1.0185) | 968 |

Mean score by index of `8` still follows the YAML position table (higher toward the center), with KenLM adding a small extra lift when `8` is late in the string.

## `.bin`

Not used. This Windows checkout has no `build_binary` (`kenlm-ex` wheel does not ship it; WSL had no `g++`/`cmake` without a sudo password; Docker was down). Query stays on the ARPA. Conversion script for a Linux machine with a compiler: `tools/build_kenlm_binary.sh`. CLI: `antimnemonic compile-lm` (no-ops with a message if `build_binary` is missing).

## Tables

- [experiment-m1-kenlm-top100.csv](experiment-m1-kenlm-top100.csv)
- [experiment-m1-kenlm-bottom100.csv](experiment-m1-kenlm-bottom100.csv)
- [experiment-m1-kenlm-lookups.csv](experiment-m1-kenlm-lookups.csv)
