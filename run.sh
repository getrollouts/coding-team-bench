#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Set PYTHONPATH so that 'src' package is importable
export PYTHONPATH="${SCRIPT_DIR}:${PYTHONPATH:-}"

if [ "$#" -lt 2 ]; then
  echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
  echo "       bash run.sh serve <input_dir> <port>" >&2
  exit 1
fi

# Check if first arg is 'serve'
if [ "$1" = "serve" ]; then
  # Serve mode: bash run.sh serve <input_dir> <port>
  if [ "$#" -lt 4 ]; then
    echo "Error: serve mode requires: serve <input_dir> <port>" >&2
    exit 1
  fi
  INPUT_DIR="$2"
  PORT="$3"
  python "${SCRIPT_DIR}/run_pipeline.py" "$INPUT_DIR" "$PORT"
else
  # Batch mode: bash run.sh <input_dir> <output_dir>
  INPUT_DIR="$1"
  OUTPUT_DIR="$2"
  python "${SCRIPT_DIR}/run_pipeline.py" "$INPUT_DIR" "$OUTPUT_DIR"
fi
