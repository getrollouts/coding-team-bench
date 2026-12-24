#!/usr/bin/env bash
# Club administration - entry point
# Usage:
#   bash run.sh <input_dir> <output_dir>    # batch run
#   bash run.sh serve <input_dir> <port>    # read-only HTTP interface

if [ "$#" -lt 2 ]; then
  echo "Usage: bash run.sh <input_dir> <output_dir>" >&2
  echo "       bash run.sh serve <input_dir> <port>" >&2
  exit 1
fi

# Check if first argument is "serve"
if [ "$1" = "serve" ]; then
  # serve mode: serve <input_dir> <port>
  if [ "$#" -lt 3 ]; then
    echo "Error: serve mode requires input_dir and port" >&2
    exit 1
  fi
  python3 -m clubadmin.pipeline "$1" "$2" "$3"
else
  # batch mode: <input_dir> <output_dir>
  # args: $1=input_dir, $2=output_dir
  python3 -m clubadmin.pipeline batch "$1" "$2"
fi
