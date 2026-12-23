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

# Ensure the repository root is in PYTHONPATH so 'import kasse' works
export PYTHONPATH=".:${PYTHONPATH:-}"

# Create a symlink from tests/kasse to ../kasse so that the test runner
# can import kasse when sys.path has 'tests/' in it
if [ ! -L "tests/kasse" ]; then
    ln -s "$(pwd)/kasse" "tests/kasse"
fi

# Run the Python CLI
python -m kasse.cli "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"
