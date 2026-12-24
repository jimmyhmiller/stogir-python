"""Runs each kernel of a directory (each has `bench(n)`) with the interpreter alone and with this
JIT, and says where results differ or one died.

    python3 tests/kernels.py [--dir DIR] [-d PART] [-j JOBS] [--only TEXT]
"""
import argparse, concurrent.futures as cf, hashlib, json, os, pathlib, signal, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
HOST = pathlib.Path(os.environ.get("PYTHON", pathlib.Path.home() / "Documents/Code/python-jit/.worktrees/stogir/build-stogir/python.exe"))
# Every size is run a few times, so that compiled code is entered from its start as well.
RUN = """
import importlib.util, sys
spec = importlib.util.spec_from_file_location('kernel', sys.argv[1]); m = importlib.util.module_from_spec(spec)
sys.modules['kernel'] = m; spec.loader.exec_module(m)
N = getattr(m, 'N', 20000) // int(sys.argv[2])
for n in (N // 5 or 1, 1, N // 5 or 1, 7, N or 1):
    try: print(repr(m.bench(n))[:4000])
    except Exception as e: print(type(e).__name__, e, e.__traceback__.tb_next and e.__traceback__.tb_next.tb_lineno)
"""

# What the interpreter alone says changes only with it, the program and how it is run: it is kept.
KEPT = HERE / "build/interpreter"
RUNNING = set()

def run(path, n, jit):
    if jit:
        return start(path, n, True)
    said = hashlib.sha256(repr((RUN, n, str(path), path.stat().st_mtime_ns, HOST.stat().st_mtime_ns)).encode()).hexdigest()
    at = KEPT / said
    if at.exists():
        return tuple(json.loads(at.read_text()))
    out = start(path, n, False)
    if out[0] == 0:
        part = at.with_suffix(f".{os.getpid()}")
        part.write_text(json.dumps(out))
        part.rename(at)
    return out

def stop(*_):
    for p in list(RUNNING):
        p.kill()
    os._exit(143)

def start(path, n, jit):
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHON_JIT="0")
    if jit:
        env.update(PYTHON_JIT="1", PYTHON_JIT_PLUGIN=os.environ.get('PLUGIN', str(HERE / 'build/stogir-python.dylib')))
    p = subprocess.Popen([HOST, "-c", RUN, path, str(n)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env, cwd=path.parent)
    RUNNING.add(p)
    try:
        out, err = p.communicate(timeout=60)
        return p.returncode, out, err[-600:]
    except subprocess.TimeoutExpired:
        p.kill()
        p.communicate()
        return "timeout", "", ""
    finally:
        RUNNING.discard(p)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", default=str(HOST.parent.parent / "njit/bench/kernels"))
    p.add_argument("-d", type=int, default=2, help="each kernel does this part of its work")
    p.add_argument("-j", type=int, default=6)
    p.add_argument("--only", default="")
    a = p.parse_args()
    KEPT.mkdir(parents=True, exist_ok=True)
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    sys.stdout.reconfigure(line_buffering=True)
    files = [f for f in sorted(pathlib.Path(a.dir).rglob("*.py")) if a.only in str(f) and not f.name.startswith("_")]
    if not files:
        sys.exit(f'no kernels in {a.dir}')
    bad = 0
    with cf.ThreadPoolExecutor(a.j) as pool:
        pairs = [(f, pool.submit(run, f, a.d, False), pool.submit(run, f, a.d, True)) for f in files]
        for f, x, y in pairs:
            x, y = x.result(), y.result()
            if x[0] == "timeout":
                print(f"{f.stem}: too slow for the interpreter, not compared")
            elif x[:2] != y[:2]:
                bad += 1
                line = next((f"{i}: {p[:90]} | {q[:90]}" for i, (p, q) in enumerate(zip(x[1].split("\n"), y[1].split("\n"))) if p != q), "")
                print(f"{f.stem}: {x[0]} {y[0]} {line} {y[2].strip().splitlines()[-1:] if y[0] else ''}")
    print(f"{len(files)} kernels, {bad} differ")
    sys.exit(bad != 0)

main()
