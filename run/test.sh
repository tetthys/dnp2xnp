#!/usr/bin/env bash
set -euo pipefail

# Resolve project root (directory of this script -> parent)
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
cd "${ROOT_DIR}"

# Use python3 by default
PYTHON="${PYTHON:-python3}"

echo "[dnp2xnp] Using Python: $(${PYTHON} -V 2>&1)"

# Install package in editable mode (no vgamepad required if pyproject is adjusted)
${PYTHON} -m pip install -e .

# Ensure pytest 9.0.1 is available
${PYTHON} -m pip install "pytest==9.0.1"

# Force mock vgamepad backend for tests (works on Linux)
export DNP2XNP_FORCE_MOCK_VGAMEPAD="${DNP2XNP_FORCE_MOCK_VGAMEPAD:-1}"

# Run tests via pytest module
${PYTHON} -m pytest -q
