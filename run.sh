#!/bin/bash
# Entry point for club administration
# Usage: bash run.sh <input_dir> <output_dir>
# Usage: bash run.sh serve <input_dir> <port>

set -e

if [ "$1" = "serve" ]; then
    python3 processor.py serve "$2" "$3"
else
    python3 processor.py "$1" "$2"
fi
