#!/bin/bash
# Entry point for the club administration program

if [ "$1" = "serve" ]; then
    echo "Serve mode not implemented for small version"
    exit 1
fi

if [ $# -lt 2 ]; then
    echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
    exit 2
fi

INPUT_DIR="$1"
OUTPUT_DIR="$2"

python main.py "$INPUT_DIR" "$OUTPUT_DIR"
