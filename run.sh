#!/bin/bash
# Run the sports club fee calculation system
# Usage: bash run.sh <members.csv> <bank.csv> <output_dir>

set -euo pipefail

MEMBERS_CSV="$1"
BANK_CSV="$2"
OUTPUT_DIR="$3"

# Create output directory if it doesn't exist
mkdir -p "$OUTPUT_DIR"

# Run the Python entry point
python -m kasse.cli "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"
