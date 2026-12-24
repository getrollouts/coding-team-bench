#!/usr/bin/env bash
# Club administration - entry point
# Usage:
#   bash run.sh <input_dir> <output_dir>          # batch run
#   bash run.sh serve <input_dir> <port>          # read-only HTTP interface

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ "$#" -lt 2 ]; then
    echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
    exit 2
fi

COMMAND="$1"

if [ "$COMMAND" = "serve" ]; then
    if [ "$#" -lt 3 ]; then
        echo "Usage: bash run.sh serve <input_dir> <port>" >&2
        exit 2
    fi
    INPUT_DIR="$2"
    PORT="$3"
    python3 "${SCRIPT_DIR}/club/main.py" serve "$INPUT_DIR" "$PORT"
elif [ "$COMMAND" = "batch" ] || [ "$COMMAND" = "run" ]; then
    INPUT_DIR="$2"
    OUTPUT_DIR="$3"
    python3 "${SCRIPT_DIR}/club/main.py" batch "$INPUT_DIR" "$OUTPUT_DIR"
else
    # Default: treat as batch run
    INPUT_DIR="$1"
    OUTPUT_DIR="$2"
    python3 "${SCRIPT_DIR}/club/main.py" batch "$INPUT_DIR" "$OUTPUT_DIR"
fi
