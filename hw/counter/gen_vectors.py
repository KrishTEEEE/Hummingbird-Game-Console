"""Constrained-random vector generator. argv[1] seed, argv[2] output path. 64 cycles, reset ~5%, enable ~70%."""
import random, sys
rng = random.Random(int(sys.argv[1]))
with open(sys.argv[2], "w") as out:
    for _ in range(64):
        out.write(f"{int(rng.random() < 0.05)} {int(rng.random() < 0.7)}\n")
