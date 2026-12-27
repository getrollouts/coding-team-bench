#!/usr/bin/env bash
set -eo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ $# -lt 2 ]; then
    echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
    echo "       bash run.sh serve <input_dir> <port>" >&2
    exit 2
fi

if [ "$1" = "serve" ]; then
    # serve mode: bash run.sh serve <input_dir> <port>
    if [ $# -lt 3 ]; then
        echo "serve mode needs input_dir and port" >&2
        exit 2
    fi
    INPUT_DIR="$2"
    PORT="$3"
    python3 "${SCRIPT_DIR}/clubadmin/server.py" "$INPUT_DIR" "$PORT"
else
    # batch mode: bash run.sh <input_dir> <output_dir>
    INPUT_DIR="$1"
    OUTPUT_DIR="$2"
    python3 "${SCRIPT_DIR}/clubadmin/main.py" "$INPUT_DIR" "$OUTPUT_DIR"
fi

exit 0
