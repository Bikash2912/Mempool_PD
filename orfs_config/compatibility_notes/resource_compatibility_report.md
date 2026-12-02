# ORFS / resource compatibility report
**Could not be tested here**: the user's ORFS install and tools are not accessible from this environment; no ORFS, OpenROAD or Yosys binary is present. Nothing was run.
## Findings from static inspection
1. **Config variable drift (likely blocker)**: compared with ORFS master `flow/scripts/variables.yaml` (fetched 2026-11-12), the names `RTLMP_FLOW`, `MACRO_PLACE_HALO`, `MACRO_PLACE_CHANNEL` and `ABC_CLOCK_PERIOD_IN_PS` have **no mention** in that file. Present: RTLMP_MAX/MIN_INST, RTLMP_MAX/MIN_MACRO, RTLMP_MIN_CHANNEL_SIZE, MACRO_ROWS_HALO_X/Y, PLACE_DENSITY_LB_ADDON, ABC_AREA etc. The 2022 configs likely need adapting to your ORFS version; check your own variables.yaml (or flow/Makefile help) before running. Presence/absence there is evidence, not proof of behaviour.
2. **Floorplan inconsistency**: config.mk DIE 1000x1000 um, CORE 10.07 9.94 990 990; config_hier.mk DIE **2000x2000**, CORE 10 10 1990 1990 (halo 5, channel 10, different pin exclusion); the reference DEF die is **900.03 x 900.06 um**. Three different floorplans.
3. **Lib/LEF list**: config.mk lists only 256x32 and 64x64 (correct for this netlist); 64x256 files unused.
4. **Netlist-as-input**: VERILOG_FILES points at the Synopsys DC gate-level netlist; CACHED_NETLIST line is commented out. With SYNTH_HIERARCHICAL=1 the synth step re-processes it in Yosys (hierarchy kept). Expect the netlist's 632 modules / 137k cells.
5. **Path layout**: platform key in ORFS is `nangate45`; TILOS dir is `NanGate45`; design dir must be `mempool_tile`.
## Resource assessment (UNMEASURED; assumptions)
~137k leaf cells + 20 macros on 900-1000 um die is a mid-size ORFS job; I have no measured RAM figure. Likely peaks: global placement and detailed routing. Run one job at a time, with `/usr/bin/time -v` per stage and `free -h` / `swapon` monitoring; consider `NUM_CORES=4` and add swap before the first run. Report the first failing stage rather than shrinking the design.
## Recommended command for the later baseline run (convention, unverified)
```
cd <ORFS>/flow
make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk clean_all   # only after you confirm
/usr/bin/time -v make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk 2>&1 | tee mempool_hier_run1.log
```
Start with one config only, and first run only up to floorplan (`make ... do-floorplan` style targets differ by version - check `make help`).
