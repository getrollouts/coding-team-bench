#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 3 ]; then
    echo "Usage: bash run.sh <members.csv> <bank.csv> <output_dir>" >&2
    exit 1
fi

MEMBERS_CSV="$1"
BANK_CSV="$2"
OUTPUT_DIR="$3"

python -m kasse.cli "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"
