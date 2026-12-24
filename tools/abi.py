"""Writes src/abi.coil from the host's Include/pyjitplugin.h: its structures and
constants under Coil names, and a table of what the C compiler says each
structure's size and field offsets are, which `plugin.coil` checks at start.

    python3 tools/abi.py PATH/TO/pyjitplugin.h > src/abi.coil
"""
import re, subprocess, sys, tempfile, os

path = sys.argv[1]
text = re.sub(r'/\*.*?\*/', '', open(path).read(), flags=re.S)
SCALARS = {'uint32_t': 'u32', 'int32_t': 'i32', 'int': 'i32', 'uint16_t': 'u16', 'uint8_t': 'u8', 'uint64_t': 'u64',
           'size_t': 'u64', 'PyJitRef': 'u64', 'PyJitHotKind': 'i32', 'double': 'f64', 'long long': 'i64', 'uintptr_t': 'u64', 'intptr_t': 'i64'}
# A Coil name of a C one: no underscore at its end, dashes within.
def name(c): return c.strip('_').replace('_', '-')
structs = []
for m in re.finditer(r'(?:typedef )?struct(?: \w+)? \{(.*?)\n\} ?(\w+);', text, flags=re.S):
    fields = []
    body = re.sub(r'\s+', ' ', m.group(1))
    for d in filter(None, (x.strip() for x in body.split(';'))):
        fn = re.match(r'.*?\(\*(\w+)\)\s*\(', d)
        if fn:
            fields.append((fn.group(1), 'u64')); continue
        if '*' in d:
            fields.append((re.search(r'(\w+)$', d).group(1), 'u64')); continue
        a = re.match(r'(?:const )?(.+?) (\w+)(?:\[(\d+)\])?$', d)
        t, n, k = a.groups()
        if t == 'PyJitRunFunction': t = 'u64'
        t = SCALARS.get(t, t)
        fields.append((n, f'(array {t} {k})' if k else t))
    structs.append((m.group(2), fields))
short = lambda s: s.replace('PyJit', '')
out = [';;; What Include/pyjitplugin.h of the host says, in Coil: made by tools/abi.py, not by hand.',
       ';;; Pointers are words here.', '(module py.abi)', '(import "coil.primitive" :as p)', '']
for m in re.finditer(r'(PYJIT_\w+)\s*=?\s+(-?(?:0x)?[0-9A-Fa-f]+)\b', text):
    out.append(f'(const {name(m.group(1)[6:])} {int(m.group(2), 0)})')
for s, fs in structs:
    out.append(f'\n(defstruct {short(s)}\n  [' + '\n   '.join(f'({name(n)} {t})' for n, t in fs) + '])')
probe = '#include <stdio.h>\n#include "%s"\nint main(void){\n' % os.path.abspath(path)
for s, fs in structs:
    probe += f'printf("{s} %zu", sizeof({s}));' + ''.join(f'printf(" %zu", offsetof({s},{n}));' for n, _ in fs) + 'puts("");\n'
with tempfile.TemporaryDirectory() as d:
    open(d + '/p.c', 'w').write(probe + '}')
    subprocess.check_call(['cc', d + '/p.c', '-o', d + '/p'])
    said = {l.split()[0]: l.split()[1:] for l in subprocess.check_output([d + '/p'], text=True).splitlines()}
out.append('\n;;; Whether the structures here lie as C has them.\n(defn place [T] [(at (ptr T))] (-> i64) (p/cast i64 at))')
tests = []
for s, fs in structs:
    c = short(s)
    for (n, _), o in zip(fs, said[s][1:]):
        tests.append(f'(= (place (field (p/cast (ptr {c}) 0) {name(n)})) {o})')
    tests.append(f'(= (primitive-size [{c}]) {said[s][0]})')
out.append('(defn primitive-size [T] [] (-> i64) (p/cast i64 (p/index (p/cast (ptr T) 0) 1)))')
out.append('(defn as-in-c? [] (-> bool)\n  (and ' + '\n       '.join(tests) + '))')
print('\n'.join(out))
