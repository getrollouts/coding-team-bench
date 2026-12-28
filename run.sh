#!/bin/bash
# Club administration - entry point

if [ "$1" = "serve" ]; then
    echo "Serve mode not implemented yet" >&2
    exit 1
fi

if [ $# -lt 2 ]; then
    echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
    exit 1
fi

INPUT_DIR="$1"
OUTPUT_DIR="$2"

python3 "$(dirname "$0")/main.py" "$INPUT_DIR" "$OUTPUT_DIR"
