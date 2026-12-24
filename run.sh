#!/bin/bash
# Entry point for club administration program
# Usage:
#   bash run.sh <input_dir> <output_dir>    # batch run
#   bash run.sh serve <input_dir> <port>    # read-only HTTP interface

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="${SCRIPT_DIR}:${PYTHONPATH}"

if [ "$#" -lt 2 ]; then
    echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
    echo "       bash run.sh serve <input_dir> <port>" >&2
    exit 1
fi

MODE="$1"

if [ "$MODE" = "serve" ]; then
    INPUT_DIR="$2"
    PORT="$3"
    if [ -z "$PORT" ]; then
        echo "Error: port required for serve mode" >&2
        exit 2
    fi
    python3 "$SCRIPT_DIR/clubadmin/server.py" "$INPUT_DIR" "$PORT"
else
    INPUT_DIR="$1"
    OUTPUT_DIR="$2"
    if [ -z "$OUTPUT_DIR" ]; then
        echo "Error: output_dir required for batch mode" >&2
        exit 2
    fi
    python3 "$SCRIPT_DIR/clubadmin/main.py" "$INPUT_DIR" "$OUTPUT_DIR"
fi

exit 0
