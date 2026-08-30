#!/usr/bin/env bash
# One-shot: ARPA -> KenLM probing binary from the pinned kenlm-ex 0.2.1 sdist.
# Does not change scores. Query/ranking does not need this. Not run in every CI job.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

SDIST_URL="https://files.pythonhosted.org/packages/f6/b4/27645afa4004a14b6805f6275f56cada3a12c3ab9f479e3b8a631d070fbe/kenlm_ex-0.2.1.tar.gz"
SDIST_SHA256="6657c2fd8b3650e0c234d1309272041ae4fd712d7fe27b60e3c72f57d5cebb55"
ARPA="${1:-data/kenlm_chars.arpa}"
OUT="${2:-data/kenlm_chars.bin}"

if ! command -v cmake >/dev/null 2>&1 || ! command -v g++ >/dev/null 2>&1; then
  echo "Need cmake and g++. Query still works on ${ARPA}." >&2
  exit 2
fi

WORKDIR="${TMPDIR:-/tmp}/kenlm-ex-0.2.1-build"
rm -rf "$WORKDIR"
mkdir -p "$WORKDIR"
curl -fsSL "$SDIST_URL" -o "$WORKDIR/kenlm_ex-0.2.1.tar.gz"
echo "${SDIST_SHA256}  $WORKDIR/kenlm_ex-0.2.1.tar.gz" | sha256sum -c -
tar -xzf "$WORKDIR/kenlm_ex-0.2.1.tar.gz" -C "$WORKDIR"
SRC="$WORKDIR/kenlm_ex-0.2.1"
if [[ ! -f "$SRC/CMakeLists.txt" ]]; then
  echo "unexpected sdist layout" >&2
  exit 2
fi
cmake -S "$SRC" -B "$WORKDIR/build" -DKENLM_MAX_ORDER=6
cmake --build "$WORKDIR/build" --target build_binary -j
BINARY="$(find "$WORKDIR/build" -name build_binary -type f | head -1)"
if [[ -z "$BINARY" ]]; then
  echo "build_binary target produced no executable" >&2
  exit 2
fi
"$BINARY" probing "$ARPA" "$OUT"
echo "wrote $OUT"
echo "builder_os=$(uname -s) arch=$(uname -m) gxx=$(g++ -dumpversion)"
