#!/usr/bin/env bash
set -euo pipefail

# Validate arguments
if [ $# -ne 3 ]; then
    echo "Usage: $0 <members.csv> <bank.csv> <output_dir>" >&2
    exit 1
fi

if [ ! -f "$1" ]; then
    echo "Error: File '$1' not found" >&2
    exit 1
fi

if [ ! -f "$2" ]; then
    echo "Error: File '$2' not found" >&2
    exit 1
fi

python -m kasse.cli "$1" "$2" "$3"
