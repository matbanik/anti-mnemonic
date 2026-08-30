# Milestone 4 experiment (LLM secondary judge)

Blinded **fable-5-high** (`claude-fable-5-thinking-high`) ranking of **63** plates: unique union of M1, M2, and M1+KenLM top-20s plus named `ZQXJKVB8` / `Q8VXZBKJ` / `ZQX8JKVB`. Secondary signal only. **Not a human-memory study.** YAML weights were not changed.

Plan: [plan-m4-llm-judge.md](plan-m4-llm-judge.md). Two fresh Task subagents (no resume), seeds **20260830** and **20260831**. Prompts are the fixed instruction block plus shuffled candidates only.

Source top-100 CSVs were hashed; M2 and M1+KenLM files were still untracked at run time (`allow_untracked: true`). Commit them before treating this as a clean-checkout reproduce.

## Stability (preregistered bands)

LLM-A vs LLM-B Spearman **ρ = 0.472** → **weak — report, do not change YAML** (`|ρ|` in 0.30–0.59).

Both runs are valid 63-permutations. Both put `ZQXJKVB8` last (easiest of the panel). They disagree on the hardest plate (`ZKXB8VJQ` vs `BQKV8XJZ`).

## Where the three heuristic heads landed (1 = hardest)

| Plate | Heuristic role | LLM-A | LLM-B |
|-------|----------------|------:|------:|
| `BQJ8VZKX` | M1 head | 40 | 23 |
| `ZB8QVKXJ` | M2 head | 55 | 42 |
| `ZBX8KQVJ` | M1+KenLM head | 11 | 31 |

Neither run put an experiment head at rank 1. Run A treated the M1+KenLM head as relatively hard (11) and the M2 head as easy (55). Run B was milder on all three.

## Spearman vs heuristics (on the 63 only)

Ranks come from scoring these 63 under each pinned YAML (`docs/experiment-m4/heuristic-ranks.csv`), not from the top-100 excerpts.

| | vs M1 | vs M2 | vs M1+KenLM |
|--|------:|------:|------------:|
| LLM-A | 0.435 | −0.278 | 0.519 |
| LLM-B | 0.748 | −0.446 | −0.124 |

Run B tracks frozen M1 fairly well and **anti-correlates** with M2. That is a judge opinion, not a bug in KenLM and not validation of M1.

## Artifacts

- [experiment-m4-panel.csv](experiment-m4-panel.csv) — 63 plates, no scores
- [experiment-m4/panel-manifest.json](experiment-m4/panel-manifest.json)
- [experiment-m4/heuristic-ranks.csv](experiment-m4/heuristic-ranks.csv)
- [experiment-m4/run-a-seed20260830-prompt.txt](experiment-m4/run-a-seed20260830-prompt.txt) / [run-a-raw.json](experiment-m4/run-a-raw.json) / [run-a-meta.json](experiment-m4/run-a-meta.json)
- [experiment-m4/run-b-seed20260831-prompt.txt](experiment-m4/run-b-seed20260831-prompt.txt) / [run-b-raw.json](experiment-m4/run-b-raw.json) / [run-b-meta.json](experiment-m4/run-b-meta.json)
- [experiment-m4/compare.json](experiment-m4/compare.json)

Regenerate comparison (does not call an LLM): `uv run python tools/compare_m4_judge.py`.
