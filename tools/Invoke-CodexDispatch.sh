#!/usr/bin/env bash
# POSIX companion to tools/Invoke-CodexDispatch.ps1 (MEU-461).
# Dispatches Codex directly without requiring pwsh. Windows callers keep using
# tools/Invoke-CodexDispatch.ps1 for the full receipt/sandbox contract.
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: Invoke-CodexDispatch.sh [--kind generic|execution-review] [--timeout SEC]
                               [--prompt TEXT | --prompt-file PATH]
                               [--effort medium|high|xhigh|max]
                               [--dry-run]
EOF
}

KIND="generic"
TIMEOUT=""
PROMPT=""
PROMPT_FILE=""
EFFORT="high"
DRY_RUN=0
WORKING_DIR="$(pwd)"
FORWARD=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --kind|-Kind)
      KIND="${2:-}"
      shift 2
      ;;
    --timeout|-TimeoutSec)
      TIMEOUT="${2:-}"
      shift 2
      ;;
    --prompt|-PromptText)
      PROMPT="${2:-}"
      shift 2
      ;;
    --prompt-file|-PromptFile)
      PROMPT_FILE="${2:-}"
      shift 2
      ;;
    --effort|-ReasoningEffort)
      EFFORT="${2:-}"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --)
      shift
      FORWARD+=("$@")
      break
      ;;
    *)
      FORWARD+=("$1")
      shift
      ;;
  esac
done

ALLOWED_KINDS="generic execution-review"
ok=0
for allowed in ${ALLOWED_KINDS}; do
  if [[ "${KIND}" == "${allowed}" ]]; then
    ok=1
    break
  fi
done
if [[ "${ok}" -ne 1 ]]; then
  echo "Unknown Kind: ${KIND} (allowed: ${ALLOWED_KINDS})" >&2
  exit 2
fi

default_timeout() {
  case "${EFFORT}" in
    medium) echo 900 ;;
    high) echo 1800 ;;
    xhigh) echo 2700 ;;
    max) echo 3600 ;;
    *) echo 900 ;;
  esac
}

if [[ -z "${TIMEOUT}" || "${TIMEOUT}" -le 0 ]]; then
  TIMEOUT_SEC="$(default_timeout)"
  if [[ "${KIND}" == "execution-review" && "${TIMEOUT_SEC}" -lt 3600 ]]; then
    TIMEOUT_SEC=3600
  fi
else
  TIMEOUT_SEC="${TIMEOUT}"
fi

if [[ "${DRY_RUN}" -eq 1 ]]; then
  printf 'kind=%s\ntimeout_sec=%s\n' "${KIND}" "${TIMEOUT_SEC}"
  exit 0
fi

if [[ -z "${PROMPT}" && -n "${PROMPT_FILE}" ]]; then
  PROMPT="$(cat -- "${PROMPT_FILE}")"
fi
if [[ -z "${PROMPT}" ]]; then
  echo "prompt or prompt-file required" >&2
  exit 2
fi

if [[ -n "${CODEX_BIN:-}" ]]; then
  CODEX="${CODEX_BIN}"
else
  CODEX="$(command -v codex || true)"
fi
if [[ -z "${CODEX}" ]]; then
  echo "codex not found on PATH" >&2
  exit 127
fi

CMD=("${CODEX}" exec -C "${WORKING_DIR}" -c "model_reasoning_effort=${EFFORT}" -p "${PROMPT}")
if [[ ${#FORWARD[@]} -gt 0 ]]; then
  CMD+=("${FORWARD[@]}")
fi
exec "${CMD[@]}"
