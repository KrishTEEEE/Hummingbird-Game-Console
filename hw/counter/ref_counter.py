"""Reference model: same contract as the testbench. argv[1] vectors in, argv[2] counts out."""
import sys
count = 0
with open(sys.argv[1]) as f, open(sys.argv[2], "w") as out:
    for line in f:
        rst, en = map(int, line.split())
        if rst:
            count = 0
        elif en:
            count = (count + 1) & 0xF
        out.write(f"{count}\n")
