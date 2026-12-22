#!/bin/bash
# Run the Club Fee Management System
# Usage: bash run.sh <members.csv> <bank.csv> <output_dir>

set -e

if [ $# -ne 3 ]; then
    echo "Usage: bash run.sh <members.csv> <bank.csv> <output_dir>"
    exit 1
fi

MEMBERS_CSV="$1"
BANK_CSV="$2"
OUTPUT_DIR="$3"

# Create output directory if it doesn't exist
mkdir -p "$OUTPUT_DIR"

# Run the Python CLI
python -m kasse.cli "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"
