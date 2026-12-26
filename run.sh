#!/bin/bash
set -e
if [ "$1" = "serve" ]; then
    exec python3 club_admin.py "$2" "$3" serve "$4"
else
    exec python3 club_admin.py "$1" "$2"
fi
