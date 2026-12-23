#!/usr/bin/env bash
set -euo pipefail

# Club Fee Calculator - Entry point
# Usage: bash run.sh <members.csv> <bank.csv> <output_dir>

if [ "$#" -ne 3 ]; then
    echo "Usage: $0 <members.csv> <bank.csv> <output_dir>"
    exit 1
fi

MEMBERS_CSV="$1"
BANK_CSV="$2"
OUTPUT_DIR="$3"

# Run the Python CLI
python -m kasse.cli "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"
