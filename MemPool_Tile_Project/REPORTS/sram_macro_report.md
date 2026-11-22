# SRAM macro report
| Master | Org | Instances | Bits each | Size (um) | Liberty area (um2) |
|---|---|---|---|---|---|
| fakeram45_256x32 | 256 x 32 | 16 | 8,192 | 60.61 x 169.40 | 10,267.334 |
| fakeram45_64x64 | 64 x 64 | 4 | 4,096 | 56.05 x 102.20 | 5,728.310 |
| fakeram45_64x256 | 64 x 256 | 0 (shipped, unused) | 16,384 | 108.87 x 175.00 | 19,052.250 |
Total used: 20 instances, 147,456 bits = 18 KiB nominal. Aggregate macro area 187,190.5 um2 = 23.1% of the 900x900 DEF die, 18.7% of the 1000x1000 config.mk die.
**Ports (LEF/Liberty)**: clk, ce_in, we_in, addr_in[7:0 or 5:0], wd_in, w_mask_in (bit-wise, 1 bit per data bit), rd_out, VDD, VSS. Single-port. Metal layers metal1-metal4 + OVERLAP. LEF pin counts: 109 (256x32), 203 (64x64).
**Timing (Liberty, fake model)**: 1.1 V, 25 C. clk->rd_out constant 0.265 ns (256x32), 0.237 ns (64x64); setup 0.050 ns, hold values as listed in macro_timing_summary.csv; clk pin cap 0.025 pF; leakage 0. Constant tables = simplified, not foundry-qualified.
**Mapping**: all 20 instances proven from netlist hierarchy (macro_instances.csv, macro_to_memory_mapping.csv); DEF reference placements for all 20 included (coordinates in um).
**Not available**: Verilog model, GDS, polarity of we_in/ce_in (check Liberty/LEF function or upstream tc_sram wrapper before assuming active-high), read-during-write behaviour, latency.
**Notable**: macros use only metal1-4 and the pin counts are large (64x64: 203 pins) - pin access is a likely congestion focus.
