#!/usr/bin/env bash
# Entry point for club administration program
# Usage:
#   bash run.sh <input_dir> <output_dir>          # batch run
#   bash run.sh serve <input_dir> <port>          # read-only HTTP interface

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="${SCRIPT_DIR}:${PYTHONPATH}"

if [ "$#" -lt 2 ]; then
  echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
  echo "       bash run.sh serve <input_dir> <port>" >&2
  exit 1
fi

# Check if first arg is "serve" or a directory name
if [ "$1" = "serve" ]; then
  # serve mode: bash run.sh serve <input_dir> <port>
  if [ "$#" -lt 3 ]; then
    echo "Usage: bash run.sh serve <input_dir> <port>" >&2
    exit 1
  fi
  INPUT_DIR="$2"
  PORT="$3"
  exec python3 "${SCRIPT_DIR}/club_admin/main.py" serve "$INPUT_DIR" "$PORT"
else
  # batch mode: bash run.sh <input_dir> <output_dir>
  INPUT_DIR="$1"
  OUTPUT_DIR="$2"
  exec python3 "${SCRIPT_DIR}/club_admin/main.py" batch "$INPUT_DIR" "$OUTPUT_DIR"
fi
