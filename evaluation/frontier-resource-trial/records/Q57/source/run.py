"""Compile and run the deterministic lattice search."""
import subprocess
import sys
subprocess.run(["clang++", "-O3", "-std=c++17", "search.cpp", "-o", "engine"], check=True)
subprocess.run(["./engine", *sys.argv[1:]], check=True)
