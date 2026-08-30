# Plan: M4 LLM judge (fable-5-high subagent)

Status: **executed 2026-08-30**. Results: [experiment-m4.md](experiment-m4.md). LLM-A vs LLM-B ρ = 0.472 (weak; YAML unchanged). Codex `gpt-5.6-sol` high (`m4-llm-judge-plan-r1`) findings were folded before coding.

M4 in the project handoff is **model-assisted validation**: a language model as a **secondary** signal on a small panel. It must **not** replace `CompositeScorer`, must **not** write YAML weights, and must **not** invent M5 participant data.

Judge model: Cursor Task subagent **`claude-fable-5-thinking-high`** (user: “fable-5-high”). Codex `gpt-5.6-sol` remains the **plan/code reviewer**, not the plate judge.

## Review disposition

Dispatch: `C:/Temp/anti-mnemonic/dispatch/m4-llm-judge-plan-r1`.

| id | severity | Disposition |
|----|----------|-------------|
| F1 | High | **Apply.** Commit all three source top-100 CSVs before any judge call. Preflight hashes them and refuses missing/untracked inputs. |
| F2 | High | **Apply.** Heuristic ranks for Spearman come from scoring the 63 under each pinned YAML (full 63/63), not from top-100 files. Fail closed if any plate is missing. Ties: existing lexicographic `ScoreResult` order. |
| F3 | Medium | **Apply.** Keep each blinded prompt, seed, raw JSON, Task metadata, validation result, and artifact hashes. Compare reads those files. |
| F4 | Medium | **Apply.** Prompt = fixed instruction block + shuffled 63 candidates only. Tests forbid any other CSV field/metadata. |
| F5 | Medium | **Apply.** Preregister LLM-vs-LLM Spearman bands before either call (below). Always print the number. |

## Why this panel

The three executed heuristics **disagree on the head**:

| Experiment | Config | Head (6 dp) | Top-20 overlap with the others |
|------------|--------|-------------|-------------------------------|
| M1 | `config/baseline.yaml` | 0.885567 `BQJ8VZKX` | 0 / 20 vs M2, 0 / 20 vs M1+KenLM |
| M2 | `config/default.yaml` | 0.835979 `ZB8QVKXJ` | 0 / 20 vs M1, 0 / 20 vs M1+KenLM |
| M1+KenLM | `config/baseline-kenlm.yaml` | 1.018454 `ZBX8KQVJ` | 0 / 20 vs M1, 0 / 20 vs M2 |

M1+KenLM head **1.018454** is a composite on a 1.14 ceiling, not “more confidence.” M4 asks a blinded LLM whether those three heads *look* differently memorable, not which YAML won.

## Panel (deterministic, 63 plates)

Unique union of:

- Top 20 from [docs/experiment-m1-top100.csv](experiment-m1-top100.csv)
- Top 20 from [docs/experiment-m2-top100.csv](experiment-m2-top100.csv)
- Top 20 from [docs/experiment-m1-kenlm-top100.csv](experiment-m1-kenlm-top100.csv)
- Named discussion plates if missing: `ZQXJKVB8`, `Q8VXZBKJ`, `ZQX8JKVB`

`BQJ8VZKX`, `ZB8QVKXJ`, and `ZBX8KQVJ` are already in those top-20s. Count today: **63**.

**F1:** Today only `experiment-m1-top100.csv` is tracked. Before either judge call, `experiment-m2-top100.csv` and `experiment-m1-kenlm-top100.csv` must be committed. `tools/export_m4_panel.py` preflight:

- All three paths exist
- `git ls-files` includes them (refuse untracked/missing)
- Record SHA-256 of each source CSV in `docs/experiment-m4/panel-manifest.json`

Generator reads those CSVs only (not gitignored `output/*.csv`). Writes `docs/experiment-m4-panel.csv` with columns `candidate,source` (`m1` / `m2` / `m1kenlm` / `named`; first source wins). **No score column.**

Out of v1: bottom-100, random mid-rank anchors. Do not grow the first call to 100+ plates.

## Heuristic ranks for the same 63 (F2)

Do **not** look up ranks in the top-100 files (they only cover 20 of 63 per experiment). `tools/export_m4_heuristic_ranks.py` scores the 63 under:

- `config/baseline.yaml`
- `config/default.yaml`
- `config/baseline-kenlm.yaml`

using `CompositeScorer.rank` (lexicographic tie-break unchanged). Writes `docs/experiment-m4/heuristic-ranks.csv` with one row per candidate and rank+score per config. Fail closed if any candidate is missing from a ranking. This file is for comparison **after** judging; it is not given to the judge.

## Blind protocol (F3, F4)

Fixed instruction block (verbatim in code, not paraphrased per run):

> Rank these 8-character strings from hardest to easiest to remember after a brief glance (vanity-plate / license-plate style). This is not a human study. Output JSON only. Use every string exactly once.

Then a newline-separated list of the 63 candidates in shuffle order. **Nothing else** (no ranks, scores, sources, filenames, config names, feature names).

1. Parent agent builds the prompt. Shuffle seed **20260830**.
2. Write `docs/experiment-m4/run-a-seed20260830-prompt.txt` and hash it.
3. Launch **one** fresh Task subagent (`resume` unset):
   - `subagent_type`: `generalPurpose`
   - `model`: `claude-fable-5-thinking-high`
   - `run_in_background`: false unless the user asks otherwise
4. Required JSON:

```json
{
  "model": "claude-fable-5-thinking-high",
  "ordered": [{"candidate": "ZBX8KQVJ", "reason": "one short clause"}],
  "caveat": "LLM proxy, not human recall"
}
```

`ordered` must be a permutation of the 63. Reject (do not patch) if the set does not match. Save raw response as `docs/experiment-m4/run-a-raw.json` plus Task id/model in `docs/experiment-m4/run-a-meta.json`.

5. Second independent run: seed **20260831**, new subagent, no resume. Same artifact pattern `run-b-*`.

The judge subagent must not be told to read the repo. The prompt file is the only input.

## Preregistered LLM-vs-LLM Spearman bands (F5)

Always print Spearman ρ between run A and run B on the 63. Labels are fixed **before** either call:

| |ρ| | Label |
|------|--------|
| < 0.30 | unstable — discuss, do not treat as a signal |
| 0.30–0.59 | weak — report, do not change YAML |
| ≥ 0.60 | stable enough to discuss vs heuristics |

Do not average the two LLM orders into weights.

## After the judge returns

`tools/compare_m4_judge.py` reads **only** retained `run-*-raw.json` plus `heuristic-ranks.csv`:

- Spearman LLM-A vs LLM-B (with F5 label)
- Spearman each LLM order vs each of the three heuristic orders on the 63
- Rank of `BQJ8VZKX`, `ZB8QVKXJ`, `ZBX8KQVJ` in each LLM order
- Write [docs/experiment-m4.md](experiment-m4.md) **after** the runs, not before

Do not treat LLM–heuristic agreement as validation. Do not treat disagreement as a bug in KenLM.

## TDD (before any subagent call)

- Panel export: 63 unique, named three present, no `score` column, sources recorded
- Preflight fails if a source CSV is missing or untracked
- Prompt builder: output is exactly the fixed instruction block plus 63 lines; fixture asserts absence of scores, ranks, `m1kenlm`, `baseline.yaml`, `linguistic_rarity`, and the three head totals
- Heuristic rank export: 63 rows, three configs, fail on a missing plate
- Compare script: fixture JSON vs fixture ranks; known Spearman; reject incomplete permutations
- Never call the network/LLM from pytest

## Out of scope

- Adding an `llm_judge` feature weight
- Changing M1 / M2 / M1+KenLM YAML from the judge
- Human recall (M5)
- Using Codex or the parent agent as the plate judge
- GPU / word-level English LMs
- Inventing participant data
- Bottom-N or mid-rank anchors in wave 1

## Quality gate (implementation)

```bash
uv run ruff check src tests tools
uv run pyright
uv run pytest
```
