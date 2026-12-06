# Chapter 6: Signoff Extraction, IR Drop, Final Reports & GDSII Stream-Out (`6_report` $\rightarrow$ `6_final.gds`)

**Created:** `2026-12-06 21:30 IST`  
**ORFS Scripts:** [`density_fill.tcl`](../../orfs_config/flow_scripts/density_fill.tcl) | [`final_report.tcl`](../../orfs_config/flow_scripts/final_report.tcl) | [`klayout.sh`](../../orfs_config/flow_scripts/klayout.sh) | [`def2stream.py`](../../orfs_config/flow_scripts/def2stream.py)  
**Platform Config:** [`nangate45_platform_config.mk`](../../orfs_config/flow_scripts/nangate45_platform_config.mk)  
**Engines:** OpenROAD `OpenRCX` (`.spef`), `OpenSTA` (Signoff Timing/Power), `PSM`/`PDNSim` (Static IR Drop), and `KLayout` (`def2stream.py`)

---

## 1. Stage 5 $\rightarrow$ Stage 6 Handoff Summary

* **Inputs Entering Stage 6:**
  * [`5_route.odb`](../stage5_routing/chapter_5_3_fillcell.md) *(copy of `5_3_fillcell.odb`: `155,627` active cells + `20` FakeRAM macros + `202,085` `FILLCELL_X*` silicon gap fillers + `3.97 m` detailed-routed copper wires + `1,050,577` vias + `M1/M4/M7/M5/M6` PDN)*
  * [`5_route.sdc`](../stage5_routing/artifacts/5_1_grt.sdc) *(copy of `5_1_grt.sdc`: `6.80 ns` target period + propagated clock network)*

---

## 2. Exact Step-by-Step Execution Inside `make finish`

### Step 6.1 — Metal Density Fill (`density_fill.tcl` $\rightarrow$ `6_1_fill.odb`)
* Checks `$::env(USE_FILL)`. On NanGate45 (`nangate45_platform_config.mk` omits metal `FILL_CONFIG`), dummy metal fill is skipped (`USE_FILL=0`) and `5_route.odb` is cleanly copied to **`6_1_fill.odb`** along with `6_1_fill.sdc` and `6_final.sdc`.

### Step 6.2 — Parasitic Extraction, Static IR Drop & Final Signoff (`final_report.tcl`)
1. **`load_design 6_1_fill.odb 6_1_fill.sdc` & `global_connect`:** Ensures all CTS, Resizer, and `FILLCELL` instances have clean `VDD`/`VSS` connections.
2. **Physical & Netlist Tape-Out Exports:**
   * Writes **`6_final.odb`**, runs `deleteRoutingObstructions` so clean GDS geometry emerges, and exports **`6_final.def`** (consumed by KLayout) and **`6_final.v`** (`-remove_cells [find_physical_only_masters]` strips `TAPCELL_X1` & `FILLCELL_X*` so the gate netlist stays pure logical RTL-equivalent!).
3. **True 3D Parasitic Extraction (`OpenRCX`):**
   * Loads `RCX_RULES = platforms/nangate45/rcx_patterns.rules`.
   * Extracts exact metal width, spacing, fringe, and inter-layer coupling capacitance across all `3.97 m` copper tracks & `1,050,577` vias $\rightarrow$ writes **`6_final.spef`** and reads it back into OpenSTA (`read_spef`).
4. **Static IR-Drop Analysis (`PDNSim` / `PSM`):**
   * Analyzes both **`VDD` (`1.1 V`)** and **`VSS` (`0.0 V`)** across the `M7 → M4 → M1` and macro `M5/M6` power grids using real switching power currents (`analyze_power_grid` $\rightarrow$ `VDD.rpt`, `VSS.rpt`).
5. **Final Signoff Reports & Snapshots:**
   * Prints **`report_cell_usage`** and **`report_metrics 6 "finish"`** (true `.spef`-backed Setup/Hold WNS, TNS, `Fmax`, Clock Skew, Slew/Cap/Fanout DRVs, Power $\rightarrow$ `6_finish.rpt`, `6_report.json`, `6_report.log`).
   * Calls `save_images.tcl` via `gui::show` if OpenROAD was compiled with `+GUI`.

### Step 6.3 — KLayout GDSII Stream-Out (`def2stream.py` $\rightarrow$ `6_final.gds`)
* Runs `klayout -zz` (headless batch mode) with **`FreePDK45.lyt`**, layer map, **`6_final.def`**, and Nangate45 standard-cell GDS (`platforms/nangate45/gds/*.gds`).
* **`GDS_ALLOW_EMPTY ?= fakeram.*`:** Cleanly permits FakeRAM45 black-box SRAM cells (`fakeram45_256x32`, `fakeram45_64x64`, which ship `.lef`/`.lib` only without `.gds`) without failing cell completeness, verifies zero orphan cells, and writes **`6_final.gds`**!

---

## 3. Command to Run (`NUM_CORES=4`, GUI Apps Closed)

```bash
make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk NUM_CORES=4 finish
```
*(Optional afterward: `make ... drc` / `lvs` exist in `ORFS_Makefile` lines 681–710 if KLayout DRC/LVS ruledecks are present.)*

---

## 4. Actual Run Results

* **Status:** **Ready to Launch (`2026-12-06 21:30 IST`)** — awaiting `make ... finish` execution & `6_*` artifacts.
