#!/bin/bash
set -e
if [ $# -ne 3 ]; then
    echo "Usage: $0 <members.csv> <bank.csv> <output_dir>"
    exit 1
fi
python3 club_fees.py "$1" "$2" "$3"
