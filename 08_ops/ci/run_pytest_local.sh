#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export PATH="${PATH}:${HOME}/.local/bin:/opt/homebrew/bin"

if command -v uv >/dev/null 2>&1; then
  uv sync --extra dev
  if [[ -f ../../08_ops/env_refs/local.oprefs ]] && command -v op >/dev/null 2>&1; then
    op run --env-file=../../08_ops/env_refs/local.oprefs -- uv run pytest
  else
    uv run pytest
  fi
else
  python3 -m pip install -q fastapi uvicorn pydantic pyyaml pytest httpx 2>/dev/null || true
  python3 -m pytest
fi

echo "local CI (preflight-guard pytest): OK"