#!/bin/bash
set -e

if [ "$#" -ne 3 ]; then
    echo "Usage: $0 <members.csv> <bank.csv> <output_dir>" >&2
    exit 1
fi

MEMBERS_CSV="$1"
BANK_CSV="$2"
OUTPUT_DIR="$3"

python3 "$(dirname "$0")/club_fees.py" "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"
