"""Compare two line-oriented output files. Exit 0 if identical, 1 with the first mismatch otherwise."""
import sys
a = open(sys.argv[1]).read().split()
b = open(sys.argv[2]).read().split()
for i, (x, y) in enumerate(zip(a, b)):
    if x != y:
        print(f"mismatch at cycle {i}: rtl={x} ref={y}"); sys.exit(1)
if len(a) != len(b):
    print(f"length mismatch: rtl={len(a)} ref={len(b)}"); sys.exit(1)
