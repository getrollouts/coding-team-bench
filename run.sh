#!/bin/bash
# Run the club fee calculation program
# Usage: bash run.sh <members.csv> <bank.csv> <output_dir>
python -m kasse "$1" "$2" "$3"
