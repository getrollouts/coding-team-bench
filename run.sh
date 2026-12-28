#!/usr/bin/env bash
# Entry point for the club administration program
# Usage:
#   bash run.sh <input_dir> <output_dir>    # batch run
#   bash run.sh serve <input_dir> <port>    # read-only HTTP interface

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ "$#" -lt 2 ]; then
    echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
    exit 1
fi

if [ "$1" = "serve" ]; then
    # Serve mode
    python "${SCRIPT_DIR}/clubadmin/__main__.py" serve "$2" "$3"
else
    # Batch mode
    python "${SCRIPT_DIR}/clubadmin/__main__.py" "$1" "$2"
fi
