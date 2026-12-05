#!/bin/sh
set -eu
root=$(pwd)
scratch=$(mktemp -d "$root/.replay.XXXXXX")
cp instance.json incumbent.json search.cpp local.cpp check.py verify.py "$scratch"
cd "$scratch"
cp incumbent.json answer.json
c++ -O3 -std=c++17 search.cpp -o search
REPLAY=1 ./search 73891 17000000 170000
python3 check.py answer.json
python3 verify.py
cmp "$root/answer.json" answer.json
