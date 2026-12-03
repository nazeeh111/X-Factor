#!/bin/sh
set -eu

script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
if [ "$#" -gt 1 ]; then
    printf '%s\n' "Usage: sh replay-through-nine.sh [q8-incumbent.json]" >&2
    exit 2
fi
incumbent=${1:-"$script_dir/q8-incumbent.json"}
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

"${PYTHON:-python3}" "$script_dir/make_independent_input.py" "$incumbent" --pinned > "$scratch/fixture"
"${CXX:-c++}" -std=c++17 -O3 "$script_dir/exchange_independent.cpp" -o "$scratch/replay"
for radius in 0 1 2 3 4 5 6 7 8 9; do
    "$scratch/replay" "$radius" < "$scratch/fixture"
done
