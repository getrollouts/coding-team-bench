#!/bin/bash
set -e

if [ "$1" = "serve" ]; then
    echo "Serve mode not implemented for small version" >&2
    exit 1
fi

INPUT_DIR="$1"
OUTPUT_DIR="$2"

if [ -z "$INPUT_DIR" ] || [ -z "$OUTPUT_DIR" ]; then
    echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
    exit 1
fi

mkdir -p "$OUTPUT_DIR"
python3 club_admin.py "$INPUT_DIR" "$OUTPUT_DIR"
