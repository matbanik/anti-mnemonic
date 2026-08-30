---
name: kenlm-setup
description: Sets up optional character-level KenLM scoring via kenlm-ex (LGPL-2.1-or-later). Use when installing, training, or wiring linguistic_rarity.
---

# KenLM setup

- Extra: `uv sync --extra kenlm` (`import kenlm`). SPDX: **LGPL-2.1-or-later**.
- Tokenization: space-separated characters. Train the same way.
- Query on Windows with wheels; train in WSL (see `models/README.md`).
- Leave `kenlm.model_path` empty to disable (contribution 0). Default weight is 0 so table n-grams remain the sequence-likelihood term.
- Never commit `models/*.arpa` / `*.bin`.
