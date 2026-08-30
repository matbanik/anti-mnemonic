# Milestone 2 experiment (KenLM sequence likelihood)

Heuristic ranking of all **40,320** distinct `ZQXJKVB8` permutations with [`config/default.yaml`](../config/default.yaml): M1 families plus n-gram table, pronounceability, visual confusability, and **KenLM** `linguistic_rarity` (weight 0.14). Higher score = predicted harder to remember. **Not a human-memory study.** English-prose character LM is a proxy for orthographic familiarity; digits including `8` look rare in this corpus, as expected.

Starter model: [`data/kenlm_chars.arpa`](../data/kenlm_chars.arpa) (5-gram character tokens from Project Gutenberg ebook 35, *The Time Machine*). Provenance and SHA-256: [`data/kenlm_manifest.json`](../data/kenlm_manifest.json). `log10_lo` / `log10_hi` are the extrema of KenLM sentence log10 over these 40,320 plates (clipping count 0).

Regenerate: `uv run antimnemonic rank --characters ZQXJKVB8 --config config/default.yaml --export output/m2.csv` then `uv run python tools/export_m2_docs.py`.

## Named discussion plates

Rank 1 = predicted hardest under this mix:

| Candidate | Rank / 40320 | Score |
|-----------|-------------:|------:|
| `ZQXJKVB8` | 15962 | 0.662664 |
| `Q8VXZBKJ` | 22073 | 0.649596 |
| `ZQX8JKVB` | 29240 | 0.632757 |

Head of list is tied at **0.835979** (`ZB8QVKXJ` first among that group). Many ties remain.

## Versus Milestone 1 baseline

`uv run antimnemonic compare --left config/baseline.yaml --right config/default.yaml`

- Spearman rank correlation: **0.6013**
- Top-100 overlap: **0 / 100**

Turning on KenLM plus the other default-config families reshuffles the head more than the earlier default-without-KenLM comparison (M1 doc: Spearman 0.8712 vs that older default).

## Tables

- [experiment-m2-top100.csv](experiment-m2-top100.csv)
- [experiment-m2-bottom100.csv](experiment-m2-bottom100.csv)
- [experiment-m2-lookups.csv](experiment-m2-lookups.csv)
