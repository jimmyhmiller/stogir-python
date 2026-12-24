#!/bin/sh
# The host's Python with this JIT: ./run.sh program.py. The host is PYTHON, if that is set.
here=$(cd "$(dirname "$0")" && pwd)
host=${PYTHON:-$HOME/Documents/Code/python-jit/.worktrees/stogir/build-stogir/python.exe}
PYTHON_JIT=1 PYTHON_JIT_PLUGIN="$here/build/stogir-python.dylib" exec "$host" "$@"
