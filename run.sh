#!/bin/bash
cd /work/repo
export INPUT_DIR="$1"
export OUTPUT_DIR="$2"
python3 club_admin.py
