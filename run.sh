#!/bin/bash
set -e
mkdir -p "$3"
python3 club_fees.py "$1" "$2" "$3"
