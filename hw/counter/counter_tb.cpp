// Generic driver: reads one (rst, en) pair per line from argv[1],
// clocks the DUT once per line, writes count after each cycle to argv[2].
#include "Vcounter.h"
#include "verilated.h"
#include <fstream>

int main(int argc, char** argv) {
    Verilated::commandArgs(argc, argv);
    Vcounter dut;
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    dut.clk = 0; dut.rst = 1; dut.en = 0; dut.eval();
    int rst, en;
    while (in >> rst >> en) {
        dut.rst = rst; dut.en = en;
        dut.clk = 1; dut.eval();
        dut.clk = 0; dut.eval();
        out << int(dut.count) << '\n';
    }
    dut.final();
    return 0;
}
