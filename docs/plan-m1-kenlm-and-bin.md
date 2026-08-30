# Plan: KenLM on the M1 mix + ARPA → `.bin`

Status: **executed 2026-08-30** (ranking + `compile-lm` + pinned builder script). Codex `gpt-5.6-sol` high (`m1-kenlm-bin-plan-r1`) findings were folded before coding. Do not edit the Cursor plan file `anti-mnemonic_project_d4b90717.plan.md` (Windows: `%USERPROFILE%\.cursor\plans\`).

Result: [experiment-m1-kenlm.md](experiment-m1-kenlm.md). Head **1.018454** (`ZBX8KQVJ`) beats M2 **0.835979** and M1 **0.885567**. `.bin` was **not** produced on this Windows checkout (no `build_binary`); YAML still points at the ARPA. Promotion of `model_path` is still gated on a future F2 CI spike.

Windows query path (already landed): [kenlm-windows.md](kenlm-windows.md). This plan does not change that path.

## Review disposition

Dispatch: `C:/Temp/anti-mnemonic/dispatch/m1-kenlm-bin-plan-r1`. Wrapper exit 1 was a terminal-event check; reviewer `final.md` is complete.

| id | severity | Disposition |
|----|----------|-------------|
| F1 | High | **Apply.** Pin the `build_binary` producer (kenlm-ex 0.2.1 sdist SHA-256 from `uv.lock`, builder OS/image, compiler, arch, `KENLM_MAX_ORDER`, exact command). Record in the manifest. One-shot, not every PR. |
| F2 | High | **Apply.** Candidate `.bin` may be committed for CI to consume, but YAML `model_path` promotion waits until Ubuntu **and** Windows (3.12 and 3.13) load+parity jobs pass. No circular “CI must already have the file we have not transferred.” |
| F3 | Medium | **Apply.** ARPA vs `.bin` parity is all **40,320** plates, not one string. |
| F4 | Medium | **Apply.** Manifest keeps separate ARPA and probing-binary records (both hashes + builder provenance). |

## What 0.835979 is (and is not)

`ZB8QVKXJ` at **0.835979** is the **composite heuristic total** from [config/default.yaml](../config/default.yaml) (eight weighted features, weights summing to 1). It is **not** a statistical confidence interval.

M1 **without** KenLM already has a higher head: **~0.885567** (`BQJ8VZKX` group) in [experiment-m1.md](experiment-m1.md). M2’s head dropped because the 1.0 budget was **split** across more families, not because KenLM is “less sure.”

**ARPA → `.bin` will not change any score.** KenLM prints “Loading the LM will be faster if you build a binary file” because mmap load is faster. Same log10, same `linguistic_rarity`, same composite. Use `.bin` for snappier ranking, not to beat 0.835979.

To see a **higher numeric head** with KenLM in the M1 *family mix*, add `linguistic_rarity` **on top of** the four M1 weights (0.25 each). The scoring contract already allows weights that do not sum to 1. Expected:

- Ceiling becomes **1.14** instead of 1.0.
- M1-like totals plus a KenLM contribution in roughly **0.00–0.14**.
- Head should land **above 0.835979**. It should also land **at or above M1’s 0.885567** (equal only if the M1-head plates score KenLM rarity ≈ 0).

If we instead rebalance five features so weights still sum to 1, the head can easily stay below 0.886 (that is what M2 already did).

## Keep M1 reproducible

Do **not** overwrite [config/baseline.yaml](../config/baseline.yaml) (empty KenLM path, four 0.25s). That file is the M1 freeze; [experiment-m1.md](experiment-m1.md) must stay regenerable.

Add **`config/baseline-kenlm.yaml`**:

| Key | Value |
|-----|--------|
| Four M1 weights | `0.25` each (`character_rarity`, `pattern_absence`, `keyboard_irregularity`, `digit_position`) |
| Other M1-off features | stay `0.00` (`ngram_rarity`, `unpronounceability`, `visual_confusability`) |
| `linguistic_rarity` | `0.14` (same as default) |
| `kenlm.model_path` | **start as** `data/kenlm_chars.arpa` so the score experiment is unblocked. Switch to `.bin` only after F2 promotion. |
| `log10_lo` / `log10_hi` | same as default (same model, different container) |

Point `config/default.yaml` at the `.bin` only after F2 promotion (all four CI legs green).

## Sequence (do not block the score question on `.bin`)

`.bin` cannot raise 0.835979. The M1+KenLM ranking uses the committed ARPA **first**.

1. **Experiment first** — add `baseline-kenlm.yaml` pointing at `data/kenlm_chars.arpa`, rank 40,320. That answers “is the head > 0.835979?”
2. **Convert second** — pinned one-shot `build_binary`; F2 CI handoff; then maybe promote YAML.

## `.bin` conversion (Windows has no `build_binary`)

[kenlm-ex](https://pypi.org/project/kenlm-ex/) 0.2.1 on Windows is `kenlm.cp312-win_amd64.pyd` + `kenlm.dll`. **No `lmplz` / `build_binary`.** Query does not need them; conversion does.

KenLM’s binary format is **mmap of in-memory layout**. The loader compares a `Sanity` header; mismatch error is:

> Try rebuilding the binary format LM using the same code revision, compiler, and architecture

A Linux/GCC `.bin` may **fail to load** in the MSVC-built `kenlm-ex` Windows wheel even on x86-64. That remains a **spike**, not an assumption. Pinning the producer (F1) makes a *passing* artifact regenerable; it does not guarantee Windows mmap.

### F1 — pinned one-shot builder (not every PR)

Do **not** `git clone kenlm` at `master`. Prefer building `build_binary` from the **same KenLM sources as the query wheel**:

- Package: `kenlm-ex` **0.2.1**
- sdist (from `uv.lock`): `https://files.pythonhosted.org/packages/f6/b4/27645afa4004a14b6805f6275f56cada3a12c3ab9f479e3b8a631d070fbe/kenlm_ex-0.2.1.tar.gz`
- SHA-256: `6657c2fd8b3650e0c234d1309272041ae4fd712d7fe27b60e3c72f57d5cebb55`

Record in [data/kenlm_manifest.json](../data/kenlm_manifest.json) (F4): builder OS/image (e.g. `ubuntu-24.04` / GitHub `ubuntu-latest` pin), compiler version (`g++ -dumpversion`), arch (`x86_64`), `KENLM_MAX_ORDER` (must match the wheel; inspect the sdist CMake defaults), probing vs trie, probing multiplier, and the exact argv.

Example shape (argv finalized when the sdist’s `build_binary` help is read):

```bash
build_binary probing data/kenlm_chars.arpa data/kenlm_chars.bin
```

Optional CLI `antimnemonic compile-lm` may shell to `build_binary` when on PATH. That does **not** replace the pinned one-shot. The committed starter `.bin` comes only from the pinned producer. Do not compile KenLM from source inside every PR.

### F2 — candidate vs promoted config (break the CI circle)

Current CI only **consumes** checked-in files. Windows cannot produce the candidate. Therefore:

1. One-shot Linux job or developer machine produces `data/kenlm_chars.bin` using F1.
2. **Commit the candidate file** (and F4 manifest fields) **without** changing `kenlm.model_path` yet. `baseline-kenlm.yaml` / `default.yaml` still point at `.arpa`.
3. CI (existing matrix: Ubuntu + Windows × 3.12 + 3.13) gains a **probe step**: if `data/kenlm_chars.bin` exists, try `kenlm.Model` + F3 parity. Failure on any leg = do not promote.
4. **Promote** `model_path` to the `.bin` in a follow-up change only after all four legs pass. Merge/config promotion is the gate, not the initial candidate commit.

Alternative if we refuse to commit a file Windows cannot load: keep ARPA as the only tracked query model; never promote. Document that in [kenlm-windows.md](kenlm-windows.md).

Do **not** gitignore `data/*.bin` the way `models/*.bin` is gitignored. Starter artifacts live under `data/`. Do not commit large user models under `models/`.

Config digest already hashes **file bytes**. Switching ARPA → `.bin` **must** change `config_digest` even when log10 matches. That is intended.

### F3 — exhaustive parity (before any YAML switch)

Not one plate. Before promoting `model_path`:

- Score all **40,320** `ZQXJKVB8` permutations under ARPA and under `.bin`.
- Assert KenLM log10 equality within an explicit tight tolerance (document it; default: exact float match, else `math.isclose` with `rel_tol=0`, `abs_tol` named in the test).
- Assert `linguistic_rarity` normalized values, composite totals, rank order, and tie groups are unchanged.

A one-plate smoke remains useful in unit tests; it does not authorize promotion.

### F4 — manifest records both containers

Keep the existing ARPA `model.path` / `sha256`. Add a sibling object for the probing binary (path, sha256, structure=`probing`, builder provenance from F1). Do not overwrite the ARPA hash when the `.bin` lands.

### Spike outcomes

| Outcome | Action |
|---------|--------|
| All four CI legs load the candidate; F3 parity holds | Promote YAML `model_path` to `data/kenlm_chars.bin`. |
| Any Windows (or Ubuntu) leg cannot mmap it | Do not promote. Keep `.arpa` as the query model. Optional `.bin` may stay untracked or Linux-only. Document in [kenlm-windows.md](kenlm-windows.md). |

TDD (before wiring YAML to `.bin`):

- Fixture or starter: ARPA vs `.bin` identical log10 when both load (unit: one plate; promotion: F3).
- Fail-closed if the configured model file is missing and weight > 0.
- Weight 0 never fails.
- `explain` / CSV still carry `sha256=` of the **configured** file.

## Experiment: can the head beat 0.835979?

Uses **ARPA** (`baseline-kenlm.yaml` as first shipped). Independent of `.bin`.

```bash
uv run antimnemonic rank --characters ZQXJKVB8 --config config/baseline-kenlm.yaml --export output/m1-kenlm.csv
uv run antimnemonic compare --left config/baseline.yaml --right config/baseline-kenlm.yaml
uv run antimnemonic compare --left config/default.yaml --right config/baseline-kenlm.yaml
```

Write [docs/experiment-m1-kenlm.md](experiment-m1-kenlm.md) after the run (not before):

- Top score and size of the tie group
- Rank and score of `ZB8QVKXJ` (M2 head)
- Rank and score of `BQJ8VZKX` (M1 head)
- Named discussion plates (`ZQXJKVB8`, `Q8VXZBKJ`, `ZQX8JKVB`)
- Spearman vs M1 (`baseline.yaml`) and vs M2 (`default.yaml`)
- Explicit comparison: new head `>` 0.835979? vs M1’s 0.885567?
- One sentence: `.bin` was / was not used; it does not move totals

Do not invent M5 recall data. Do not treat a higher composite as “more confident memory science.”

## Docs / contract follow-through

- Update [kenlm-windows.md](kenlm-windows.md) with the `.bin` spike outcome (Windows load yes/no, F1 command, SHA-256).
- Keep WSL out of the **query** path. WSL/Linux is allowed only as an optional **conversion** host.
- If default.yaml switches to `.bin`, update AGENTS.md, `models/README.md`, kenlm-setup skill, architecture digest notes.

## Quality gate (after implementation)

```bash
uv sync --group dev
uv run ruff check src tests tools
uv run pyright
uv run pytest
```

CI already smokes `explain Q8VXZBKJ` on Ubuntu and Windows for default.yaml. After a path change, that smoke must still pass on **both** OSes. F2 probe is additional, not a replacement.

## Out of scope

- Mutating frozen M1 numbers in `config/baseline.yaml`
- Expecting `.bin` to raise 0.835979
- Rebalancing default.yaml back to a 1.0 budget in this experiment
- Human recall (M5) or LLM judges (M4)
- Compiling KenLM with Visual Studio on Windows as the query path
- `pip install kenlm` (sdist)
- Platform-specific dual bins unless the Linux-built file fails Windows **and** measured load time justifies the extra YAML
