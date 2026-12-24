#!/bin/sh
# Every program of tests/ that prints the same with and without this JIT, each part by itself.
here=$(cd "$(dirname "$0")/.." && pwd); cd "$here"; out=$(mktemp -d); bad=0
host=${PYTHON:-$HOME/Documents/Code/python-jit/.worktrees/stogir/build-stogir/python.exe}
./run.sh tests/first.py > $out/first 2>&1 || { head -5 $out/first; echo 'first.py fails: nothing else was run'; exit 1; }
for f in $(sed -n 's/^for f in (\(.*\)):$/\1/p' tests/general.py | tr -d ,); do
  ( PYTHON_JIT=0 "$host" tests/general.py $f > $out/$f.want 2>&1
    timeout 60 ./run.sh tests/general.py $f > $out/$f.got 2>&1; echo $? > $out/$f.code
    cmp -s $out/$f.want $out/$f.got || { echo "BAD $f, exit $(cat $out/$f.code)"; diff $out/$f.want $out/$f.got | cut -c1-260 | head -${LINES_SHOWN:-8}; touch $out/bad; } ) &
done; wait
[ -e $out/bad ] && exit 1; echo "general: all the same"
