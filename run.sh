#!/usr/bin/env bash
set -e

# Club Administration - Entry Point
# Usage:
#   bash run.sh <input_dir> <output_dir>    # batch run
#   bash run.sh serve <input_dir> <port>    # read-only HTTP (not in small version)

INPUT_DIR="$1"
COMMAND="$1"

if [ "$COMMAND" = "serve" ]; then
    shift
    INPUT_DIR="$1"
    PORT="$2"
    python -m clubadmin.main serve "$INPUT_DIR" "$PORT"
elif [ -n "$INPUT_DIR" ]; then
    OUTPUT_DIR="$2"
    python -m clubadmin.main "$INPUT_DIR" "$OUTPUT_DIR"
else
    echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
    echo "       bash run.sh serve <input_dir> <port>" >&2
    exit 1
fi
