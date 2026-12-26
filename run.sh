#!/usr/bin/env bash
# Club administration - entry point
# Usage:
#   bash run.sh <input_dir> <output_dir>    batch run
#   bash run.sh serve <input_dir> <port>    read-only HTTP

set -eo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="${SCRIPT_DIR}:${PYTHONPATH:-}"

if [ "$1" = "serve" ]; then
    exec python3 "$SCRIPT_DIR/club_admin/server.py" "$2" "$3"
else
    exec python3 "$SCRIPT_DIR/club_admin/main.py" "$1" "$2"
fi
