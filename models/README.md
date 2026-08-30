# KenLM models

Character-level KenLM **user** artifacts belong here and are gitignored (`*.arpa`, `*.bin`, `*.klm`).

The **starter** model used by `config/default.yaml` is committed at [`data/kenlm_chars.arpa`](../data/kenlm_chars.arpa). Provenance: [`data/kenlm_manifest.json`](../data/kenlm_manifest.json).

Do not commit large retrained models or Wikipedia dumps.

## Python bindings (required for default ranking)

Query uses [`kenlm-ex`](https://pypi.org/project/kenlm-ex/) (`LGPL-2.1-or-later`), imported as `kenlm`. Prebuilt **Windows x86-64** wheels exist for CPython 3.12 and 3.13. No compiler and **no WSL** for ranking. Step-by-step: [docs/kenlm-windows.md](../docs/kenlm-windows.md).

```bash
uv sync --group dev
```

Do not install PyPI `kenlm` (source-only; that is the path that fails on Windows).

## Tokenization

Plates are scored as space-separated characters:

```text
Q 8 V X Z B K J
```

Train the same way (one character per token). Preprocess: NFC, uppercase, keep `A-Z0-9` per whitespace token (`antimnemonic train-lm`).

## Retraining (optional; not required to rank)

`lmplz` is **not** in the Python wheel. On Linux or WSL Ubuntu with a compiler:

```bash
# Ubuntu
sudo apt-get install build-essential cmake zlib1g-dev libbz2-dev liblzma-dev libboost-all-dev
git clone https://github.com/kpu/kenlm.git
mkdir kenlm/build && cd kenlm/build && cmake .. && make -j
bin/lmplz -o 5 --discount_fallback < data/english_chars.txt > models/chars.arpa
```

If `lmplz` is missing, `tools/build_char_lm.sh` uses `antimnemonic.arpa_estimate` (interpolated modified Kneser-Ney, same discount fallback class) and KenLM still **queries** the ARPA.

Copy large custom models into this directory (still gitignored). Point `kenlm.model_path` or `--kenlm-model` at them. Recalibrate `log10_lo` / `log10_hi` on the target charset; default YAML bounds are extrema for length-8 `ZQXJKVB8` on the starter model.

Optional load-speed conversion (does not change scores): `tools/build_kenlm_binary.sh` or `uv run antimnemonic compile-lm` when `build_binary` is on PATH. Windows wheels do not include that tool.

## License notes

- This repository: MIT.
- `kenlm-ex` / KenLM: `LGPL-2.1-or-later`.
- Training corpora: follow the corpus license separately (starter: US public-domain *The Time Machine*, PG #35).
