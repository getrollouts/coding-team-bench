#!/usr/bin/env bash
# Club administration - entry point
# Usage:
#   bash run.sh <input_dir> <output_dir>    # batch run
#   bash run.sh serve <input_dir> <port>    # read-only HTTP interface

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ $# -lt 2 ]; then
    echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
    echo "       bash run.sh serve <input_dir> <port>" >&2
    exit 1
fi

# Check if first arg is 'serve'
if [ "$1" = "serve" ]; then
    if [ $# -lt 3 ]; then
        echo "Usage: bash run.sh serve <input_dir> <port>" >&2
        exit 1
    fi
    python3 "$SCRIPT_DIR/clubadmin/__main__.py" serve "$2" "$3"
else
    if [ $# -lt 2 ]; then
        echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
        exit 1
    fi
    python3 "$SCRIPT_DIR/clubadmin/__main__.py" batch "$1" "$2"
fi

exit 0
