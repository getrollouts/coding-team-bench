#!/usr/bin/env bash
# Club administration - entry point
# Usage:
#   bash run.sh <input_dir> <output_dir>   # batch run
#   bash run.sh serve <input_dir> <port>   # read-only HTTP interface

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ "$#" -lt 1 ]; then
  echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
  exit 1
fi

if [ "$1" = "serve" ]; then
  shift
  if [ "$#" -lt 2 ]; then
    echo "Usage: bash run.sh serve <input_dir> <port>" >&2
    exit 1
  fi
  INPUT_DIR="$1"
  PORT="$2"
  cd "$SCRIPT_DIR"
  exec python3 -m club_admin.main serve "$INPUT_DIR" "$PORT"
else
  if [ "$#" -lt 2 ]; then
    echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
    exit 1
  fi
  INPUT_DIR="$1"
  OUTPUT_DIR="$2"
  cd "$SCRIPT_DIR"
  exec python3 -m club_admin.main batch "$INPUT_DIR" "$OUTPUT_DIR"
fi
