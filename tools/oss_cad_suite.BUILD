# BUILD file injected into the oss-cad-suite archive.
package(default_visibility = ["//visibility:public"])

filegroup(
    name = "all_files",
    srcs = glob(["**"], exclude = ["**/*.pyc"]),
)

filegroup(name = "verilator", srcs = ["bin/verilator"])
filegroup(name = "yosys", srcs = ["bin/yosys"])
