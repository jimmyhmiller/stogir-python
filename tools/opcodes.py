"""Writes src/opcodes.coil from the host's Include/opcode_ids.h; plugin.coil checks each
number against what the running host says.

    python3 tools/opcodes.py PATH/TO/opcode_ids.h > src/opcodes.coil
"""
import re, sys

print(";;; The host's instructions: made by tools/opcodes.py from Include/opcode_ids.h, not by hand.")
print("(module py.opcodes)")
ops = [(n, int(v)) for n, v in re.findall(r"^#define ([A-Z][A-Z0-9_]*)\s+(\d+)$", open(sys.argv[1]).read(), re.M)
       if int(v) < 255 and not n.startswith(("INSTRUMENTED", "HAVE_ARGUMENT", "MIN_"))]
for n, v in ops:
    print(f"(const {n.replace('_', '-')} {v})")
print("(defstruct Named [(name (ptr i8)) (number i64)])")
print("(def ALL [" + "\n          ".join(f'(Named :name c"{n}" :number {v})' for n, v in ops) + "])")
