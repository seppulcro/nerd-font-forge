#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -d .venv ]]; then
  python3 -m venv .venv
  .venv/bin/pip install -r requirements.txt
fi
sources=("$@")
if [[ ${#sources[@]} -eq 0 ]]; then
  for config in sources/*.yaml; do
    sources+=("$(basename "$config" .yaml)")
  done
fi
for source in "${sources[@]}"; do
  .venv/bin/python scripts/build.py "$source"
done
