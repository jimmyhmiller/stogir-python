"""Functions in place of their calls: what can be seen of them is as if they were called."""
import sys, traceback
def add(a, b): return a + b
def twice(x): return add(x, x)
def deflt(a, b=3, c=4.5): return a * b + c
def pick(x):
    if x % 3 == 0: return x
    if x % 3 == 1: return None
    return 'two'
def total(n):
    t = 0
    for i in range(n): t += i
    return t
def fact(n): return 1 if n < 2 else n * fact(n - 1)
def boom(i):
    v = i * 2
    if i % 500 == 499: raise ValueError(v)
    return v
def outer_boom(i): return boom(i) + 1
def who():
    f = sys._getframe()
    return f.f_code.co_name, f.f_back.f_code.co_name, f.f_back.f_lineno - f.f_back.f_code.co_firstlineno, f.f_back.f_locals.get('i')
def ask(i):
    if i % 700 == 0: return who()
    return i
SEEN = []
class Fin:
    def __del__(self):
        f = sys._getframe(1); SEEN.append((f.f_code.co_name, f.f_lineno - f.f_code.co_firstlineno))
def drop(x):
    x = 0
    return x
def make(k):
    def inner(y): return y * k + 1
    return inner
def cellular(x):
    def g(): return x + 1
    x += 1
    return g()
class P:
    def __init__(self, x): self.x = x
    def get(self): return self.x
    def move(self, d): self.x += d; return self
class Q(P):
    def get(self): return self.x * 10
def poke(i):
    if i % 900 == 5: sys._getframe(1).f_locals['z'] = 'poked'
    return i

def t_simple(n):
    t = 0; f = 0.0
    for i in range(n): t += twice(i); f += deflt(i) + deflt(i, 2) + deflt(i, 2, 1.5)
    return t, f
def t_ways(n):
    c = [0, 0, 0]
    for i in range(n):
        v = pick(i)
        c[0 if v is None else 1 if v == 'two' else 2] += 1
    return c
def t_loops(n):
    t = 0
    for i in range(n): t += total(i % 7) + fact(i % 6)
    return t
def t_raise(n):
    out = []
    t = 0
    for i in range(n):
        try: t += outer_boom(i)
        except ValueError as e: out.append((str(e), [(f.name, f.lineno) for f in traceback.extract_tb(e.__traceback__)]))
    return t, out
def t_look(n):
    out = []
    for i in range(n):
        v = ask(i)
        if type(v) is tuple: out.append(v)
    return out
def t_drop(n):
    del SEEN[:]
    for i in range(n): drop(Fin() if i % 400 == 0 else i)
    return list(SEEN)
def t_closures(n):
    f = make(3); g = make(4); t = 0
    for i in range(n): t += f(i) + g(i) + cellular(i)
    return t
def t_methods(n):
    ps = [P(1), Q(2), P(3.5)]; t = 0
    for i in range(n):
        p = ps[0]; t += p.get(); p.move(1)
        if i > n // 2: t += ps[i % 3].get()
    return t, [p.x for p in ps]
def t_changed(n):
    global add
    old = add; t = 0
    for i in range(n):
        t += twice(i)
        if i == n // 2: add = lambda a, b: a - b - 1
    add = old
    for i in range(n):
        if i == n // 2: deflt.__defaults__ = (5, 6)
        t += deflt(i)
    deflt.__defaults__ = (3, 4.5)
    return t
def t_poked(n):
    out = 0
    for i in range(n):
        z = i
        poke(i)
        if z == 'poked': out += 1
    return out
class Odd:
    def __init__(self, n): self.n = n
    def __len__(self): return self.n
    def __str__(self): return 'odd%d' % self.n
    def __hash__(self): return self.n
    def __eq__(self, o): return isinstance(o, Odd) and o.n == self.n
def words(text, out, seen):
    if text.isdigit() is True: out.append(int(text))
    elif text[0:1].isalpha(): out.append(text.upper().lower())
    if text.startswith('a') is False and not isinstance(text, bytes): seen.add(text)
    return len(out) + len(seen) + len(Odd(3)) + len(str(Odd(4)))
def t_native(n):
    out = []; seen = set(); d = {}; x = 0; bad = 0
    for i in range(n):
        x += words(('12', 'ab', 'c7', '', '9')[i % 5], out, seen)
        if len(out) > 50: out.clear()
        d.setdefault(i % 7, []).append(i)
        x += len(d) + (type(x) is int) + max(i, 3) + min(i, 3, 2) + abs(-i)
        try: x += int('x' if i % 97 == 5 else '4')
        except ValueError: bad += 1
        try: x += len(i if i % 89 == 5 else 'abc')
        except TypeError: bad += 1
    s = sorted(d, key=lambda k: -k)
    return x, bad, out, sorted(seen), s, d.get(3)[:3], hash(Odd(2)) , sum(d[1][:10])
def fib(n): return n if n < 2 else fib(n - 1) + fib(n - 2)
def fact(n): return 1 if n < 2 else n * fact(n - 1)
def depth(n, say=None):
    if n == 0: return say() if say else 0
    return 1 + depth(n - 1, say)
def names():
    f = sys._getframe(1); out = []
    while f and len(out) < 6: out.append((f.f_code.co_name, f.f_locals.get('n'))); f = f.f_back
    seen.append(out); return 0
seen = []
def same(x, k):
    if k: return same(x, k - 1)
    return x
def ack(m, n):
    if m == 0: return n + 1
    if n == 0: return ack(m - 1, 1)
    return ack(m - 1, ack(m, n - 1))
def climb(n):
    if n == 0: raise KeyError(n)
    try: return climb(n - 1) + 1
    finally: seen.append(n)
def forever(n): return forever(n + 1)
def walk(t):
    if t is None: return 0.0
    l, v, r = t
    return walk(l) + v + walk(r)
def tree(k): return None if k == 0 else (tree(k - 1), k * 0.5, tree(k - 1))
def t_direct(n):
    seen.clear(); out = []
    o = object(); before = sys.getrefcount(o)
    for i in range(n // 10 + 1):
        a = same(o, 5); b = same([i], 3); a = None
        if i % 100 == 0: depth(4, names)
        if i % 150 == 1:
            try: climb(3)
            except KeyError as e: out.append((e.args, len(traceback.extract_tb(e.__traceback__))))
    out.append(sys.getrefcount(o) - before)
    try: forever(0)
    except RecursionError as e: out.append(str(e)[:40])
    return fib(17), fact(30), depth(50), ack(2, 6), walk(tree(8)), out[-3:], seen[-4:], b
class Pt:
    def __init__(self, x, y=2.5): self.x = x; self.y = y
class Sub(Pt):
    def __init__(self, x):
        super().__init__(x, 4)
        self.z = [x]
class Bare: pass
class Wrong:
    def __init__(self, v): self.v = v; return self.back()
    def back(self): return 5 if self.v == 77 else None
class Fails:
    def __init__(self, v):
        if v % 500 == 3: raise ValueError(v)
        self.v = v
class Looks:
    def __init__(self, v):
        self.v = v
        if v % 700 == 0: names_of(v)
class Turns:
    def __init__(self, v): self.__class__ = Bare if v % 3 else Turns; self.v = v
class Slots:
    __slots__ = ('a', 'b')
    def __init__(self, a, b): self.a = a; self.b = b
class Chain:
    def __init__(self, n): self.n = n; self.next = Chain(n - 1) if n else None
def names_of(v):
    f = sys._getframe(1); out = []
    while f and len(out) < 3: out.append((f.f_code.co_name, f.f_lineno, f.f_locals.get('v'), sorted(f.f_locals))); f = f.f_back
    seen.append(out)
def t_classes(n):
    seen.clear(); t = 0; out = []; kinds = {}
    for i in range(n):
        p = Pt(i); q = Pt(i, y=1) if i % 50 == 0 else Pt(1, i); s = Sub(i); b = Bare(); b.k = i
        t += p.x + p.y + q.y + s.y + s.z[0] + b.k
        try: Wrong(i if i % 400 != 77 else 77)
        except TypeError as e: out.append(str(e))
        try: t += Fails(i).v
        except ValueError as e: out.append((e.args, len(traceback.extract_tb(e.__traceback__))))
        w = Slots(Looks(i).v, i); t += w.a - w.b * 2
        k = type(Turns(i)).__name__; kinds[k] = kinds.get(k, 0) + 1
        if i % 100 == 0: c = Chain(20); t += c.next.next.n
        if i == n - 5: Pt.__init__ = lambda self, x, y=1: (setattr(self, 'x', -x), setattr(self, 'y', y))[2:] or None
    r = (Pt(3).x, Pt(3).y)
    Pt.__init__ = PT_INIT
    return t, r, out[-4:], len(out), kinds, seen[-2:], len(seen), sys.getrefcount(p)
PT_INIT = Pt.__init__
class Key:
    def __init__(self, v): self.v = v
    def __lt__(self, o): return self.v < o.v
    def __eq__(self, o): return self.v == o.v
    def __hash__(self): return hash(self.v) % 7
    def __len__(self): return self.v % 9
    def __getitem__(self, i):
        if i >= 5: raise IndexError(i)
        return self.v + i
    def __repr__(self): return 'K%d' % self.v
def key_of(x): return -x % 13
def raises_at(x):
    if x == 37: raise KeyError(x)
    return x + 0.5
def looks(v):
    if v % 97 == 0: names_of(v)
    return v
def through_c(n): return n if n <= 0 else sum(map(through_c, (n - 1,))) + 1
def endless(n): return list(map(endless, (n + 1,)))
def with_default(a, b=3): return a * b
def itself(x): return x
def t_from_c(n):
    seen.clear(); t = 0; out = []; marker = object(); before = sys.getrefcount(marker)
    for i in range(n // 40):
        xs = [(i * 7 + k * 5) % 60 for k in range(40)]
        ks = sorted([Key(x) for x in xs]); t += ks[0].v + ks[-1].v * 3 + len(ks[3]) + sum(ks[5])
        t += sum(sorted(xs, key=key_of)[:5]) + sum(map(with_default, xs)) + sum(map(with_default, xs, xs))
        try: t += sum(map(raises_at, xs))
        except KeyError as e: out.append((e.args, [f.name for f in traceback.extract_tb(e.__traceback__)]))
        t += len({Key(x) for x in xs}) + max(map(looks, xs)) + through_c(30)
        out.append(repr(ks[:3])); list(map(itself, [marker] * 5))
        try: with_default(*map(itself, (1, 2, 3)))
        except TypeError as e: out.append(str(e))
    try: endless(0)
    except RecursionError as e: out.append('deep')
    return t, out[-6:], len(out), seen[-2:], len(seen), sys.getrefcount(marker) - before
import enum
class Hue(enum.Enum): RED = 1; BLUE = 2
class Meta(type):
    def __iter__(cls): return iter((cls.top, 1))
class Has(metaclass=Meta): top = 5
class Own:
    def __init__(self, n): self.n = n
    def __iter__(self): return self
    def __next__(self):
        if self.n == 0: raise StopIteration
        self.n -= 1; return self.n
def count_down(n):
    while n: n -= 1; yield n
def goes_over(xs):
    t = 0
    for x in xs: t += x
    return t
def t_over(n):
    t = 0; out = []
    for i in range(n):
        h = Hue.RED if i & 1 else Hue.BLUE
        if h is Hue.RED: t += Has.top
        if i == n - 9: Has.top = 7.5
        if i == n - 5: Meta.top = property(lambda c: 100)
        t += goes_over([i, 1]) + goes_over((2, i, 3))
        if i % 3 == 0: t += goes_over(Own(3)) + goes_over(count_down(4)) + goes_over({1: 2, 3: 4}) + goes_over(Has)
        if i % 500 == 1:
            try: goes_over(i)
            except TypeError as e: out.append(str(e))
    del Meta.top; Has.top = 5
    e = iter([1, 2, 3]); xs = [e, 4]; before = sys.getrefcount(xs)
    for k in range(50): goes_over(e)
    for y in xs: pass
    return t, out[-2:], len(out), sys.getrefcount(xs) - before
def g_simple(n):
    a = 0; b = 1.5
    for i in range(n):
        a += i; b *= 1.001
        yield a if i & 1 else b
    return 'end'
def g_send(x):
    got = []; t = 0
    while True:
        v = yield t
        if v is None: v = 1
        if v == 'stop': return got
        t += v
        if t % 50 == 0: got.append(t)
def g_outer(n):
    r = yield from g_simple(n)
    s = yield from [1, 2, n]
    yield r; yield s
    yield from (k * 2 for k in range(n))
def g_try(n, log):
    try:
        for i in range(n):
            try: yield i
            except ValueError as e: log.append((i, str(e))); yield -i
    finally: log.append('closed')
def g_fails(n):
    for i in range(n): yield i
    raise OSError(n)
def g_look(n, box):
    v = n
    for i in range(n):
        v = i * 2
        if i == 3: names_of(v)
        box.append(i)
        yield v
def g_tree(d):
    if d:
        yield from g_tree(d - 1)
        yield d
        yield from g_tree(d - 1)
def g_closure(k):
    def inner(n):
        for i in range(n): yield i + k
    return inner
def g_args(*a, k=2, **kw):
    for x in a: yield x * k + len(kw)
class Await:
    def __init__(self, v): self.v = v
    def __await__(self): r = yield self.v; return (r or 0) + self.v
async def co_leaf(i): return await Await(i)
async def co(n):
    t = 0
    for i in range(n): t += await co_leaf(i)
    return t
async def ag(n):
    for i in range(n):
        yield i
        await Await(1)
async def co_for(n):
    t = 0
    async for x in ag(n): t += x
    return t + sum([y async for y in ag(4)])
def drive(c):
    t = 0; v = None
    try:
        while True: v = c.send(v); t += v
    except StopIteration as e: return t, e.value
def t_gens(n):
    seen.clear(); t = 0; out = []; log = []; box = []; m = object(); before = sys.getrefcount(m)
    for i in range(n // 20):
        for x in g_simple(12): t += x
        t += sum(g_simple(5)) + sum(x for x in range(10) if x & 1)
        g = g_send(i); next(g)
        for k in range(20): t += g.send(k if k % 3 else None)
        try: g.send('stop')
        except StopIteration as e: t += len(e.value)
        out.append(len(repr(list(g_outer(4)))))
        g = g_try(6, log); next(g); next(g); t += g.throw(ValueError('v%d' % i)); next(g); g.close(); del log[:-4]
        try:
            for x in g_fails(5): t += x
        except OSError as e: out.append((e.args, [f.name for f in traceback.extract_tb(e.__traceback__)]))
        for x in g_look(5, box): t += x + g_look.__code__.co_argcount
        g = g_look(9, box); [next(g) for _ in range(4)]; t += g.gi_frame.f_locals['v'] + g.gi_frame.f_lineno; g.gi_running; del g
        t += sum(g_tree(5)) + sum(g_closure(i)(3)) + sum(g_args(1, 2.5, 3)) + sum(g_args(1, k=3, z=1)) + sum(g_args(*[1, 2], k=5))
        t += sum(drive(co(4))) + sum(drive(co_for(5)))
        for y in (m for _ in range(3)): pass
        try: g_simple()
        except TypeError as e: out.append(str(e))
        g = g_simple(3)
        try:
            for x in g: next(g); next(g); next(g)
        except StopIteration as e: out.append(e.value)
        del y, out[:-8], box[:-3]
    return t, out, log, box, seen[-2:], len(seen), sys.getrefcount(m) - before
def t_count(n):
    o = object(); before = sys.getrefcount(o)
    def ident(x): return x
    for i in range(n): p = ident(o); q = ident(p); add([o], [q])
    p = q = None
    return sys.getrefcount(o) - before
for name, f in list(globals().items()):
    if name.startswith('t_') and (len(sys.argv) < 2 or sys.argv[1] in name):
        for n in (10, 3000, 3000, 5000): print(name, f(n))
