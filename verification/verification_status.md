# Verification status

| Item | Status |
|---|---|
| Functional simulation of the TILOS tile netlist | **NOT RUN**, no testbench for the netlist found |
| Upstream RTL regression (riscv-tests, apps) | **NOT RUN** - verilator, vsim, iverilog, yosys, openroad are not installed in this environment and toolchains/submodules were not fetched |
| Upstream CI results | Workflow file inspected; CI results for this commit **not retrieved**; no claim made |
| Evidence that the exact testcase (2022 netlist) passed any functional test | **None found** |
| Structural checks done | Hierarchical parse of the netlist: 4 cores, 20 macros, instance paths, flop/latch counts (see [`parse_netlist.py`](parse_netlist.py)) - structural, not functional |

No functional verification claim is made for this package.
