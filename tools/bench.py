"""How long the host's kernels take with this JIT, against the interpreter and LBBV.

    python3 tools/bench.py [--only TEXT] [--sample N] [-r RUNS] [-j JOBS] [--json OUT] [--worst N]

Each kernel is warmed up, then timed in its process: the processor cycles of the thread's process
(proc_pid_rusage), which other programs on the machine change little, or on Linux its processor time,
for cores that nothing else uses; the least of the runs counts.
The contenders of a kernel run one after another, not at the same time."""
import argparse, concurrent.futures as cf, json, math, os, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent.parent
TREE = pathlib.Path(os.environ.get("TREE", pathlib.Path.home() / "Documents/Code/python-jit/.worktrees/stogir"))
SO = "dylib" if sys.platform == "darwin" else "so"
HOST = os.environ.get("PYTHON", str(TREE / "build-stogir/python.exe"))
WAYS = {
    "interpreter": {"PYTHON_JIT": "0"},
    "lbbv": {"PYTHON_JIT": "1", "PYTHON_JIT_PLUGIN": str(TREE / f"njit/plugins/lbbv/target/release/libpyjit_lbbv.{SO}")},
    "stogir": {"PYTHON_JIT": "1", "PYTHON_JIT_PLUGIN": str(HERE / "build/stogir-python.dylib")},
}
RUN = r"""
import sys, ctypes, os, importlib.util, time
spec = importlib.util.spec_from_file_location('kernel', sys.argv[1]); m = importlib.util.module_from_spec(spec)
sys.modules['kernel'] = m; spec.loader.exec_module(m)
buf = (ctypes.c_uint64 * 64)(); lib = ctypes.CDLL(None); pid = os.getpid()
def now():
    if sys.platform != 'darwin': return time.process_time_ns(), 0
    if lib.proc_pid_rusage(pid, 4, buf): raise OSError('proc_pid_rusage')
    return buf[31], buf[30]     # ri_cycles, ri_instructions of rusage_info_v4
N = getattr(m, 'N', 20000)
t = time.process_time(); i = 0
while i < 12 or (time.process_time() - t < 0.4 and i < 400): m.bench(max(1, N // 10)); i += 1
best = None
t = time.process_time(); i = 0
while i < 3 or (time.process_time() - t < 0.25 and i < 30):
    a = now(); m.bench(N); b = now(); i += 1
    x = (b[0] - a[0], b[1] - a[1]); best = min(best or x, x)
print('RESULT', *best)
"""
def one(path, way):
    env = dict(os.environ, PYTHONHASHSEED="0", **WAYS[way])
    try: r = subprocess.run([HOST, "-c", RUN, str(path)], capture_output=True, text=True, env=env, timeout=120, cwd=path.parent)
    except subprocess.TimeoutExpired: return None
    for l in r.stdout.splitlines()[::-1]:
        if l.startswith("RESULT"): return tuple(map(int, l.split()[1:]))
    return None
def kernel(path, runs):
    out = {}
    for _ in range(runs):
        for w in WAYS:
            x = one(path, w)
            if x is None: out[w] = None
            elif w not in out: out[w] = x
            elif out[w]: out[w] = min(out[w], x)
    return out
def mean(xs): return math.exp(sum(map(math.log, xs)) / len(xs))
def main():
    p = argparse.ArgumentParser(); a = p.add_argument
    a("--only", default=""); a("--sample", type=int, default=1); a("-r", type=int, default=1); a("-j", type=int, default=4)
    a("--json"); a("--worst", type=int, default=25)
    o = p.parse_args()
    root = TREE / "njit/bench/kernels"
    files = [f for f in sorted(root.rglob("*.py")) if o.only in str(f) and not f.name.startswith("_")][::o.sample]
    if not files: sys.exit("no kernels")
    with cf.ThreadPoolExecutor(o.j) as pool: res = dict(zip([str(f.relative_to(root)) for f in files], pool.map(lambda f: kernel(f, o.r), files)))
    if o.json: json.dump(res, open(o.json, "w"), indent=1)
    failed = [k for k, r in res.items() if not all(r.values())]
    good = {k: r for k, r in res.items() if all(r.values())}
    if failed: print("no result:", failed)
    ratio = {k: r["stogir"][0] / r["interpreter"][0] for k, r in good.items()}
    lb = {k: r["lbbv"][0] / r["interpreter"][0] for k, r in good.items()}
    print(f"{len(good)} kernels, time over the interpreter's (geometric mean): stogir {mean(ratio.values()):.3f}, lbbv {mean(lb.values()):.3f}")
    print(f"slower than the interpreter: {sum(x > 1.02 for x in ratio.values())}; faster than lbbv: {sum(ratio[k] < lb[k] for k in good)}")
    for k in sorted(good, key=lambda k: -ratio[k] / lb[k])[:o.worst]: print(f"  {k:45} stogir {ratio[k]:.3f}  lbbv {lb[k]:.3f}")
main()
