"""Each instruction with operands of any kind, in loops that get compiled; run with and without the
JIT the output is the same. Also what raises half way, and who reads or writes a frame meanwhile."""
import sys

class P:
    count = 0
    def __init__(self, x): self.x = x
    def __add__(self, o): return P(self.x + (o.x if isinstance(o, P) else o))
    def __iadd__(self, o): self.x += 1; return self
    def __neg__(self): return P(-self.x)
    def __invert__(self): return P(~self.x)
    def __lt__(self, o): return self.x < o.x
    def __eq__(self, o): return [] if self.x % 2 else [1]
    def __bool__(self): return self.x % 3 == 0
    def __contains__(self, k): return k == self.x % 5
    def __getitem__(self, k): return (k, self.x)
    def __setitem__(self, k, v): self.x += v
    def __delitem__(self, k): self.x -= 1
    def __len__(self): return self.x % 7
    def __enter__(self): P.count += 1; return self
    def __exit__(self, *a): P.count += 1; return False
    def __format__(self, s): return f"<{self.x}{s}>"
    def method(self, *a, k=1): return self.x + len(a) + k
    @property
    def prop(self): return self.x * 2
class Q(P):
    def method(self, *a, **k): return super().method(*a, **k) + 1

def operators(n):
    a, r = P(1), []
    for i in range(n):
        b = P(i)
        c = a + b + 1
        c += 2
        d = -c
        e = ~d
        r.append((c.x, d.x, e.x, c < d, c != d, not (c == b), i in b, i not in b, bool(b), len(b), b[i], b[1:i], b.prop))
        b[i] = 3; del b[i]; b[1:2] = 4
        r.append(b.x)
        if len(r) > 50: del r[:40]
    return r

def containers(n):
    r = 0
    for i in range(n):
        t = (i, i + 1, "x")
        l = [i, *t, i * 2.5]
        d = {"a": i, "b": t, **{"c": l}}
        s = {i, i % 3, *l[1:3]}
        x, y, z = t
        p, *q = l
        p2, *q2, w = l
        l[0] = d["a"] + 1
        l[1:2] = [7, 8]
        d[i] = s
        comp = [k * j for k in range(3) for j in (1, 2) if k != j]
        dc = {k: v for k, v in zip("ab", t)}
        sc = {k % 2 for k in t[:2]}
        r += len(d) + len(s) + x + y + len(z) + len(q) + len(q2) + int(w) + sum(comp) + l[1] + len(dc) + len(sc)
        del d["a"]
        r ^= len(d)
    return r, l, sorted(map(str, d))

def strings(n):
    s, out = "", []
    for i in range(n):
        s += "ab"[i % 2]
        s = s + str(i)
        if len(s) > 200: s = s[100:]
        out = f"{i} {i!r:>5} {i / 7:.3f} {s[-3:]} {P(i):q}"
    keep = t = "z"
    for i in range(n): t += "y"
    return s, out, keep, len(t)

def f0(a, b=2, *c, d=4, **e): return a + b + len(c) + d + len(e)
def calls(n):
    r, p, q = 0, P(3), Q(4)
    m, kw = p.method, {"d": 1, "zz": 2}
    args = (1, 2, 3)
    for i in range(n):
        r += f0(i) + f0(i, 3, 4, d=5) + f0(*args, **kw) + f0(1, *args, x=1, **{"y": 2})
        r += p.method(i) + q.method(i, k=2) + m() + max(i, 3) + min([i, 4], default=0) + len("abc")
        g = lambda z, i=i: z + i + r % 3
        r += g(2)
        r += sum(j for j in range(3)) + (print is None)
    return r

def closures(n):
    total, c = 0, []
    def add(k):
        nonlocal total
        total += k
        return total
    for i in range(n):
        add(i)
        total -= 1
        c = [lambda: i]
    return total, c[0]()

G = 0
def names(n):
    global G
    for i in range(n):
        G = G + i
        if i == 5: globals()["len2"] = len
        if i > 5: G += len2("ab")
    return G

def with_and_match(n):
    r = []
    for i in range(n):
        with P(i) as a:
            match [i, {"k": a}, a][i % 3]:
                case {"k": z}: v = z.x
                case P(x=y): v = y
                case int(w): v = w + 1
                case _: v = None
            match (i, 2, 3):
                case [first, *rest]: v += len(rest) + first
        r = [v, a.x]
    return r, P.count

def raising(n):
    seen = {}
    for i in range(n):
        try:
            k = i % 7
            if k == 0: [][i]
            elif k == 1: {}[i]
            elif k == 2: i.nothing
            elif k == 3: nothing_there
            elif k == 4: f0()
            elif k == 5: i // (k - 5)
            else: a, b = (i, 1, 2)
        except Exception as e:
            tb = e.__traceback__
            key = (type(e).__name__, str(e)[:40] if k not in (1,) else "", tb.tb_lineno - raising.__code__.co_firstlineno, tb.tb_next is None)
            seen[key] = seen.get(key, 0) + 1
        finally:
            seen["f"] = i
    return sorted(seen.items(), key=repr)

def look(k):
    f = sys._getframe(1)
    return f.f_lineno - f.f_code.co_firstlineno, dict(f.f_locals).get("x"), f.f_lasti > 0
def looked_at(n):
    x, y, out = 0, 1.5, None
    for i in range(n):
        x += i
        y *= 1.0001
        out = look(i) if i % 3 else out
        x += 1
    return x, y, out
def write(i):
    if i == 1700: sys._getframe(1).f_locals["x"] = "changed"
    return i
def written(n):
    x = 0
    for i in range(n):
        write(i)
        if x == "changed": x = 10
        x = x + 1
    return x

class Dies:
    log = []
    def __del__(self): Dies.log.append(sys._getframe(1).f_locals.get("i")); del Dies.log[:-3]
def dying(n):
    d = None
    for i in range(n):
        d = Dies()
        t = (d, i)
        d = 5
        t = i
    return Dies.log[-1], t
def unbound(n):
    for i in range(n):
        if i == n - 1: del n
    try: return n
    except UnboundLocalError as e: return str(e)
def unbound_cell(n):
    def g(): return late
    for i in range(n):
        try: g()
        except NameError as e: r = str(e)
    late = 1
    return r, g()
def deep(n): return 0 if n == 0 else 1 + deep(n - 1)
def recursion(n):
    r = [deep(300) for _ in range(20)]
    try: deep(10 ** 6)
    except RecursionError as e: r.append(str(e)[:30])
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(60000)
    r.append(deep(50000))
    sys.setrecursionlimit(old)
    return r[-3:]

for f in (operators, containers, strings, calls, closures, names, with_and_match, raising, looked_at, written, dying, unbound, unbound_cell, recursion):
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
        for n in (3000, 3000, 2500):
            print(f.__name__, f(n), flush=True)
