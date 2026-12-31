#!/bin/sh
# Tier 1: the same work as `bazel test //hw/counter/...`, as a plain shell script.
# No dependency graph, no cache: every step runs every time. Uses the exact same
# tool binaries Bazel uses (the pinned oss-cad-suite), so only orchestration differs.
#
#   tools/bench/plain.sh <repo-root> <oss-cad-suite-root>
# Exit code: 0 if all compares and the budget check pass.
set -e
REPO=$1; SUITE=$2; N=8
WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT
HW="$REPO/hw/counter"; export PATH="$SUITE/bin:/usr/bin:/bin:/usr/local/bin"

# simulator binary (verilate + compile + link)
verilator --cc --exe --build -j 0 -Wall -CFLAGS -std=c++17 --top-module counter \
  --Mdir "$WORK/obj" -o sim "$HW/counter.sv" "$HW/counter_tb.cpp" >/dev/null 2>&1

# synthesis report + budget
yosys -q -p "read_verilog -sv $HW/counter.sv; synth_xilinx -family xc7 -top counter; tee -q -o $WORK/synth.json stat -json" >/dev/null 2>&1
python3 "$REPO/tools/check_budget.py" "$WORK/synth.json" LUT=53200 FF=106400 DSP=220 BRAM36=140 >/dev/null

# vectors, reference, simulation, compare
fail=0
i=0; while [ $i -lt $N ]; do
  python3 "$HW/gen_vectors.py" $i "$WORK/vec_$i.txt"
  python3 "$HW/ref_counter.py" "$WORK/vec_$i.txt" "$WORK/ref_$i.txt"
  "$WORK/obj/sim" "$WORK/vec_$i.txt" "$WORK/rtl_$i.txt"
  python3 "$HW/compare.py" "$WORK/rtl_$i.txt" "$WORK/ref_$i.txt" >/dev/null || fail=1
  i=$((i+1))
done
exit $fail
