---
name: kenlm-setup
description: Sets up character-level KenLM scoring via kenlm-ex (LGPL-2.1-or-later). Use when installing, training, or wiring linguistic_rarity.
---

# KenLM setup

- Core dependency: `kenlm-ex` (`import kenlm`). SPDX: **LGPL-2.1-or-later**. Python `>=3.12,<3.14` (Windows x86-64 wheels through 3.13).
- Default model: `data/kenlm_chars.arpa`. Provenance in `data/kenlm_manifest.json`. Config digest includes model SHA-256.
- Tokenization: space-separated characters. Train the same way (`antimnemonic train-lm`, then `tools/build_char_lm.sh`).
- **Query on Windows needs no WSL** (`uv sync`). Follow-along: `docs/kenlm-windows.md`. `lmplz` is optional; prefer it on Linux/CI. Do not use PyPI package `kenlm` (sdist).
- `linguistic_rarity` weight 0 (`config/baseline.yaml`) disables the feature. `config/baseline-kenlm.yaml` is M1 weights plus KenLM 0.14. Weight > 0 fail-closes if the model cannot load.
- `compile-lm` / `tools/build_kenlm_binary.sh` convert ARPA→`.bin` for faster load. Not required to rank. Never commit `models/*.arpa` / `*.bin` (large user models). The starter ARPA lives under `data/`.
