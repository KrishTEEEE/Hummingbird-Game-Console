"""Resource budget check. argv[1] = yosys stat JSON, then LIMIT=N pairs, e.g. LUT=53200 DSP=220 BRAM36=140.
Sums xc7 primitives by family; exits 1 if any limit is exceeded. Prints the counts either way."""
import json, sys

stat = json.load(open(sys.argv[1]))
cells = stat["design"]["num_cells_by_type"] if "design" in stat else next(iter(stat["modules"].values()))["num_cells_by_type"]
fam = {"LUT": 0, "FF": 0, "DSP": 0, "BRAM36": 0, "BRAM18": 0}
for cell, n in cells.items():
    if cell.startswith("LUT"):            fam["LUT"] += n
    elif cell.startswith(("FD", "LD")):   fam["FF"] += n
    elif cell.startswith("DSP48"):        fam["DSP"] += n
    elif cell.startswith("RAMB36"):       fam["BRAM36"] += n
    elif cell.startswith("RAMB18"):       fam["BRAM18"] += n
print(" ".join(f"{k}={v}" for k, v in fam.items()))
bad = False
for arg in sys.argv[2:]:
    k, lim = arg.split("=")
    if fam[k] > int(lim):
        print(f"OVER BUDGET: {k}={fam[k]} > {lim}"); bad = True
sys.exit(1 if bad else 0)
