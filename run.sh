#!/bin/bash
# Run the club fee calculator
# Usage: bash run.sh <members.csv> <bank.csv> <output_dir>

set -e

if [ "$#" -ne 3 ]; then
    echo "Usage: $0 <members.csv> <bank.csv> <output_dir>"
    exit 1
fi

MEMBERS_CSV="$1"
BANK_CSV="$2"
OUTPUT_DIR="$3"

python3 "$(dirname "$0")/club_fee.py" "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"
