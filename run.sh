#!/usr/bin/env bash
# Club administration - entry point
#
# Usage:
#   bash run.sh <input_dir> <output_dir>    # batch run
#   bash run.sh serve <input_dir> <port>    # HTTP server

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ "$1" = "serve" ]; then
    # Serve mode
    python3 -m clubadmin.main serve "$2" "$3"
else
    # Batch mode
    python3 -m clubadmin.main "$@"
fi
