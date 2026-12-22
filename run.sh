#!/bin/bash
set -e

# Run the fee calculator
python3 fee_calculator.py "$1" "$2" "$3"
