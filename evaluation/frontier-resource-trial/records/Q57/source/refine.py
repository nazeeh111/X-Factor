"""Compile and run continuous relaxation followed by lattice repair."""
import subprocess
import sys
subprocess.run(["clang++", "-O3", "-std=c++17", "refine.cpp", "-o", "engine"], check=True)
subprocess.run(["./engine", *sys.argv[1:]], check=True)
