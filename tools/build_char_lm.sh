#!/usr/bin/env bash
# Estimate data/kenlm_chars.arpa from data/english_chars.txt.
# Prefers KenLM lmplz; falls back to tools/estimate_char_arpa.py.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if command -v uv >/dev/null 2>&1; then
  uv run python tools/estimate_char_arpa.py "$@"
else
  python3 tools/estimate_char_arpa.py "$@"
fi
