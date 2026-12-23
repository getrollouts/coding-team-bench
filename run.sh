#!/bin/bash
# Club fee calculation program
# Usage: bash run.sh <members.csv> <bank.csv> <output_dir>

python3 -c "
import sys
sys.argv = ['kasse', '$1', '$2', '$3']
from kasse.cli import main
main()
" 2>&1
