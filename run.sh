#!/bin/bash
# Sports Club Fee Management System
# Usage: bash run.sh <members.csv> <bank.csv> <output_dir>

MEMBERS_CSV="$1"
BANK_CSV="$2"
OUTPUT_DIR="$3"

python -m kasse.cli "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"
