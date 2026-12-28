"""Minimal HDL rules on top of a pinned oss-cad-suite archive.

Two macros, each one genrule:
  verilator_sim  : RTL + C++ testbench -> simulator binary (verilate, compile, link)
  yosys_report   : RTL -> synth_xilinx resource report (JSON from `stat`)
Inputs are declared explicitly so Bazel can hash, cache and distribute them.
"""

_SUITE = "//tools:suite_files"

def verilator_sim(name, top, srcs, tb, vopts = ["-Wall"]):
    native.genrule(
        name = name,
        srcs = srcs + [tb],
        outs = [name + ".bin"],
        tools = ["//tools:verilator", _SUITE],
        executable = True,
        cmd = """
set -e
MDIR=$$(mktemp -d)
$(location //tools:verilator) --cc --exe --build -j 0 {vopts} \\
    -CFLAGS -std=c++17 --top-module {top} --Mdir $$MDIR -o sim $(SRCS)
cp $$MDIR/sim $@
""".format(top = top, vopts = " ".join(vopts)),
    )

def yosys_report(name, top, srcs):
    native.genrule(
        name = name,
        srcs = srcs,
        outs = [name + ".json"],
        tools = ["//tools:yosys", _SUITE],
        cmd = """
$(location //tools:yosys) -q -p \\
  "read_verilog -sv $(SRCS); synth_xilinx -family xc7 -top {top}; tee -q -o $@ stat -json"
""".format(top = top),
    )
