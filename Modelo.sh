#!/bin/sh
cd "$(dirname "$0")" || exit 1
python3 -B tools/local_model.py "$@"
