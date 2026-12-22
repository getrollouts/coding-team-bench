#!/bin/bash
# Run the sports club fee management program

# Check arguments
if [ $# -ne 3 ]; then
    echo "Usage: $0 <members.csv> <bank.csv> <output_dir>"
    exit 1
fi

MEMBERS_CSV="$1"
BANK_CSV="$2"
OUTPUT_DIR="$3"

# Check input files exist
if [ ! -f "$MEMBERS_CSV" ]; then
    echo "Error: members.csv not found: $MEMBERS_CSV"
    exit 1
fi

if [ ! -f "$BANK_CSV" ]; then
    echo "Error: bank.csv not found: $BANK_CSV"
    exit 1
fi

# Create output directory if it doesn't exist
mkdir -p "$OUTPUT_DIR"

# Run the Python script
python3 process.py "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"

exit_code=$?
if [ $exit_code -ne 0 ]; then
    echo "Error: Program failed with exit code $exit_code"
    exit $exit_code
fi

echo "Program completed successfully."
echo "Output files are in: $OUTPUT_DIR"
