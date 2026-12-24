#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ "$1" = "serve" ]; then
    # Serve mode: run.sh serve <input_dir> <port>
    exec python3 -m clubadmin.main serve "$2" "$3"
else
    # Batch mode: run.sh <input_dir> <output_dir>
    exec python3 -m clubadmin.main "$1" "$2"
fi
