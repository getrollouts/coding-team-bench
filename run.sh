#!/bin/bash
# Club administration entry point
if [ "$1" = "serve" ]; then
    echo "Serve mode not implemented yet"
    exit 1
fi
if [ $# -lt 2 ]; then
    echo "Usage: run.sh <input_dir> <output_dir>" >&2
    exit 1
fi
exec python3 run.py "$1" "$2"
