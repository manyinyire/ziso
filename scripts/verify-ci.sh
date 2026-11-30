#!/usr/bin/env bash
# Local backend, frontend, and packaging checks. Install .[dev] first.
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON_BIN="${ZISO_PYTHON:-python3}"
bash -n install.sh
bash -n kali-setup.sh
"$PYTHON_BIN" -m pytest ziso/tests/ \
  --cov=ziso --cov-report=term-missing --cov-report=xml \
  -m "not ai" --timeout=300 --timeout-method=thread -p no:warnings
"$PYTHON_BIN" -m ruff check ziso/
(
  cd server/web/console-ui
  pnpm install --frozen-lockfile --ignore-scripts
  pnpm test
  pnpm run build
)
"$PYTHON_BIN" -m build
for wheel in dist/ziso-*.whl; do
  "$PYTHON_BIN" scripts/check-wheel.py "$wheel"
done
