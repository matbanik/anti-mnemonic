# KenLM on Windows 11

How this repo actually runs KenLM on Windows. **You do not need WSL2 to rank or explain plates.**

KenLM here is a **character-level n-gram language model** used as `linguistic_rarity` (how English-like a plate looks). It is not LM Studio, not a GPU model, and not a validated memory test.

## What “working” means

`uv run antimnemonic explain Q8VXZBKJ` must:

- import `kenlm` from a **Windows wheel** (a `.pyd`, not a source build)
- load `data/kenlm_chars.arpa`
- print a `model: …#sha256=…` line
- show `linguistic_rarity` with a `log10=…` detail and a **non-zero** contribution

On the machine that landed this path, that looked like:

```text
import .venv\Lib\site-packages\kenlm.cp312-win_amd64.pyd
model:     data/kenlm_chars.arpa#sha256=535995013e8b835330040829c7f98e2c89d2dbc24cb09b912a651b49f9ce2545
linguistic_rarity            0.8830     0.8830     0.1400     0.1236  log10=-27.2977
```

If you see `(off)` next to `linguistic_rarity`, you are on [`config/baseline.yaml`](../config/baseline.yaml) (KenLM weight 0) or the model failed to load.

## 1. Use the query wheel, not a Windows compile

Two different jobs get mixed up as “install KenLM”:

| Job | Tool | Windows 11 |
|-----|------|------------|
| **Query** (score a plate) | `import kenlm`; `Model(path).score("Q 8 V X …")` | Native. Package [`kenlm-ex`](https://pypi.org/project/kenlm-ex/) **0.2.1** ships `kenlm_ex-0.2.1-cp312-cp312-win_amd64.whl` (~1 MB). |
| **Estimate** (train a new ARPA) | `lmplz` | **Not in the wheel.** Official KenLM does not maintain Windows. Optional; not required to rank. |
| **Compress** (ARPA → `.bin`) | `build_binary` | Also **not in the wheel.** Speeds load; **does not change scores.** |

Do **not**:

- `pip install kenlm` — PyPI `kenlm` is a source tarball and is the usual Windows failure.
- Compile KenLM with Visual Studio / Cygwin “because the old website said so.”
- Use Docker Desktop as a WSL substitute (it usually *is* WSL2).
- Install Python **3.14+**. This project is pinned `>=3.12,<3.14` because `kenlm-ex` 0.2.1 only publishes Windows wheels through CPython 3.13. A 3.14 install would try to compile from source.

Confirm the wheel, not a local build:

```powershell
uv run python -c "import kenlm; print(kenlm.__file__)"
```

You want something like `.venv\Lib\site-packages\kenlm.cp312-win_amd64.pyd` (or `cp313`). Next to it you should see `kenlm.dll`. There is **no** `lmplz.exe` or `build_binary.exe` in that package.

## 2. Clone, sync, rank (the path we use)

Requirements: Windows 11 x86-64, [uv](https://docs.astral.sh/uv/), Python 3.12 or 3.13 (uv can install it).

```powershell
cd <clone>   # repository root; not a fixed drive letter
uv python install 3.12
uv sync --group dev
uv run pytest
uv run antimnemonic explain Q8VXZBKJ --config config/default.yaml
uv run antimnemonic rank --characters ZQXJKVB8 --top 20 --config config/default.yaml
```

`uv sync` installs `kenlm-ex` as a **core** dependency (not an extra). The starter model is already in git: [`data/kenlm_chars.arpa`](../data/kenlm_chars.arpa). Provenance (book, URL, hashes, bound calibration): [`data/kenlm_manifest.json`](../data/kenlm_manifest.json).

The first load prints:

```text
Loading the LM will be faster if you build a binary file.
```

That is KenLM asking for a `.bin`. Ranking still works on `.arpa`. Conversion is a later speed step, not a correctness step.

## 3. Tokenization (must match training)

Plates are scored as **space-separated characters**:

```text
Q 8 V X Z B K J
```

Same as `" ".join("Q8VXZBKJ")` in Python. A word-level English LM is the wrong model for vanity plates.

## 4. What we did *not* need (and tried)

These were dead ends for **query**. Skip them unless you are retraining.

- **WSL2 Ubuntu** — this repo’s WSL had no `g++`, no `cmake`, no `lmplz`, and no passwordless `sudo`. Query never needed them.
- **conda-forge `kenlm`** — `micromamba search kenlm` returned no package (2026-08). Do not plan on `conda install kenlm` for `lmplz`.
- **Building KenLM from source on Windows** — historical VS 2010 / zlib / Boost pain. The `kenlm-ex` wheel exists specifically to avoid that for `Model.score`.

## 5. Retraining (optional)

The committed ARPA was estimated from Project Gutenberg ebook 35 (*The Time Machine*): download `35-0.txt`, strip the PG header/footer, NFC + uppercase, keep `A-Z0-9` per whitespace token, one word per line as space-separated letters (`uv run antimnemonic train-lm`).

Preferred estimator is KenLM `lmplz -o 5 --discount_fallback` on Linux/CI (`tools/build_char_lm.sh`). This Windows checkout had no `lmplz`, so the starter file was written with `antimnemonic.arpa_estimate` (interpolated modified Kneser-Ney, same fallback discounts). **Query is still KenLM** (`kenlm.Model`).

After a new ARPA, recalibrate `kenlm.log10_lo` / `log10_hi` on all 40,320 `ZQXJKVB8` log10 scores (extrema). Those bounds live in YAML; they are not min-max over a ranking batch.

## 6. Config switch

| Config | KenLM |
|--------|--------|
| [`config/default.yaml`](../config/default.yaml) | On. `model_path: data/kenlm_chars.arpa`, `linguistic_rarity: 0.14`. |
| [`config/baseline.yaml`](../config/baseline.yaml) | Off. Weight 0, empty `model_path`. Frozen M1 four-family experiment. |
| [`config/baseline-kenlm.yaml`](../config/baseline-kenlm.yaml) | On. Same ARPA. M1 0.25s **plus** `linguistic_rarity: 0.14`. See [experiment-m1-kenlm.md](experiment-m1-kenlm.md). |

Positive KenLM weight plus a missing/broken model **fails closed** (`ConfigError`). Weight 0 never fails.

## 7. ARPA → `.bin` (optional, speed only)

`build_binary` is **not** in the Windows wheel. `uv run antimnemonic compile-lm` prints that query does not need it when the tool is missing.

This checkout could not convert: WSL2 Ubuntu had no `g++`/`cmake` and `sudo` required a password; Docker was down. One-shot Linux builder (pinned kenlm-ex 0.2.1 sdist SHA-256 `6657c2fd8b3650e0c234d1309272041ae4fd712d7fe27b60e3c72f57d5cebb55`, `KENLM_MAX_ORDER=6`): [`tools/build_kenlm_binary.sh`](../tools/build_kenlm_binary.sh). Do not promote `kenlm.model_path` to `.bin` until Ubuntu and Windows CI both load the candidate and all 40,320 log10 values match the ARPA.

## 8. License

- This CLI: MIT.
- `kenlm-ex` / KenLM: `LGPL-2.1-or-later` (separate runtime library).
- Starter corpus: US public-domain *The Time Machine*; see the manifest.

## See also

- [models/README.md](../models/README.md) — model files, retrain commands
- [docs/experiment-m2.md](experiment-m2.md) — 40,320 ranking with KenLM in the default mix
- [docs/experiment-m1-kenlm.md](experiment-m1-kenlm.md) — M1 weights plus KenLM (head 1.018454)
- [docs/plan-m1-kenlm-and-bin.md](plan-m1-kenlm-and-bin.md) — experiment + `.bin` conversion plan (ranking executed; `.bin` not produced here)
- [`.agents/skills/kenlm-setup/SKILL.md`](../.agents/skills/kenlm-setup/SKILL.md) — short agent checklist
