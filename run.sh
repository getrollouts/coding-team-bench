#!/bin/bash
set -e

if [ "$1" = "serve" ]; then
    echo "Serve mode not implemented yet" >&2
    exit 1
fi

if [ $# -lt 2 ]; then
    echo "Usage: $0 <input_dir> <output_dir>" >&2
    exit 1
fi

INPUT_DIR="$1"
OUTPUT_DIR="$2"

python3 club.py "$INPUT_DIR" "$OUTPUT_DIR"
