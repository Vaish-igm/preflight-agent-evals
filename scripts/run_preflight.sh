#!/usr/bin/env bash
# One command to verify everything before you share or apply.
# Usage: bash scripts/run_preflight.sh   (Linux, macOS, WSL, Git Bash)
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src

echo "== 1/4 tests";        python -m pytest -q
echo "== 2/4 self-check";   python -m preflight check --config configs/default.json
echo "== 3/4 audit";        python -m preflight audit --config configs/default.json --out runs/latest
echo "== 4/4 profile";      python benchmarks/profile_preflight.py --config configs/default.json --repeat 3
echo "== git state";        git status --short 2>/dev/null || echo "(not a git repo yet)"
echo "PREFLIGHT OK"
