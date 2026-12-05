#!/bin/sh
set -eu
if [ "$#" -ne 3 ]; then
    echo "Usage: ./run.sh register_a.csv register_b.csv matches.csv" >&2
    exit 2
fi
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export PYTHONHASHSEED=0
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
exec python3 "$SCRIPT_DIR/matcher.py" "$1" "$2" "$3"
