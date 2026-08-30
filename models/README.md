# KenLM models

Character-level KenLM artifacts belong here and are gitignored (`*.arpa`, `*.bin`, `*.klm`).

Do not commit trained models or corpora.

## Optional Python extra

KenLM query bindings come from [`kenlm-ex`](https://pypi.org/project/kenlm-ex/) (`LGPL-2.1-or-later`), imported as `kenlm`. This is a separately licensed optional dependency of the MIT-licensed CLI:

```bash
uv sync --extra kenlm
```

Set `kenlm.model_path` in the YAML config (or `--kenlm-model`) to an ARPA or binary model. Leave it empty to disable `linguistic_rarity` (normalized contribution 0).

## Tokenization

Plates are scored as space-separated characters:

```text
Q 8 V X Z B K J
```

Train the model the same way (one character per token).

## Training on Windows

Use WSL2 Ubuntu to estimate a character-level model, then query from Windows Python via `kenlm-ex` wheels:

```bash
# Ubuntu / WSL
sudo apt-get install build-essential cmake zlib1g-dev libbz2-dev liblzma-dev
git clone https://github.com/kpu/kenlm.git
mkdir kenlm/build && cd kenlm/build && cmake .. && make -j
# Prepare corpus: letters and digits as space-separated tokens, one sequence per line.
bin/lmplz -o 5 --discount_fallback < chars.txt > models/chars.arpa
bin/build_binary models/chars.arpa models/chars.bin
```

Copy `chars.bin` into this directory (still gitignored).

## License notes

- This repository: MIT.
- `kenlm-ex` / KenLM: `LGPL-2.1-or-later`.
- Training corpora: follow the corpus license separately; do not assume MIT covers them.
