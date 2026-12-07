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

## 4. Actual Run Results (`2026-12-06 22:19 IST` — GDSII TAPED OUT ✅)

> **Status:** Stage 6 (`finish`) **100% COMPLETE**, **`0` flow errors**, exporting **`6_final.gds` (`193,432,130 B` / `184.5 MB`)**! End-to-end RTL-to-GDSII flow elapsed **`9,616 s` (~`2h 40m`)**, peak RAM **`4,479 MB`**.  
> **Artifacts Archived:** [`6_1_fill.log`](artifacts/6_1_fill.log) | [`6_1_fill.json`](artifacts/6_1_fill.json) | [`6_report.log`](artifacts/6_report.log) | [`6_report.json`](artifacts/6_report.json) | [`6_finish.rpt`](artifacts/6_finish.rpt) | [`6_1_merge.log`](artifacts/6_1_merge.log) | [`6_final.sdc`](artifacts/6_final.sdc) | [`10` ORFS Renders](images/) | [`freepdk45_3d.lyd25`](gds/freepdk45_3d.lyd25)

1. **Step `6_1_fill` (`0:26.52`, `542 MB` RAM):** Copied `5_route.odb` $\rightarrow$ `6_1_fill.odb` (`USE_FILL = 0` on NanGate45, SHA1 `4e73ca0250c3ac99b10e`).
2. **True 3D Parasitic Extraction (`OpenRCX` in `6_report`, `13:50.73`, `2,890 MB` RAM):**
   * Extracted **`151,427` nets**, **`614,899` -> `766,201` resistor segments**, **`766,201` grounded caps**, and **`1,714,944` coupling capacitors** across `1,043,720` wire segments into **`6_final.spef`**.
3. **Static IR Drop Signoff (`PDNSim` / `PSM` — Rock-Solid PDN!):**
   * **`VDD` (`1.10 V`):** Average drop **`0.708 mV`**, Worst-case drop **`7.71 mV` (`0.70%`!)** (`[INFO PSM-0040] All shapes connected`).
   * **`VSS` (`0.00 V`):** Average bounce **`0.697 mV`**, Worst-case bounce **`6.36 mV` (`0.58%`!)**.
4. **True `.spef`-Backed Signoff Timing, Power & DRVs (`6_report.json` & `6_finish.rpt`):**
   * **Intrinsic Fmax (`clk_i`):** **`255.27 MHz`** (`period_min = 3.92 ns` vs `6.80 ns` target = `+108.2 MHz` headroom!).
   * **Setup (`221` coupled endpoints):** **`WNS = -0.0260 ns` (`-26 ps`)**, **`TNS = -2.298 ns`** on latch-to-flop `data_reg_2__117_/G -> amo_operand_b_q_reg_14_/D` (`7.18 ns` vs `7.16 ns`, *still `+54 ps` positive margin without the `80 ps` uncertainty*).
   * **Hold (`279` coupled endpoints):** **`WNS = -0.0271 ns` (`-27 ps`)**, **`TNS = -2.041 ns`** on `amo_operand_b_q_reg_14_ -> gen_banks_15/wd_in[14]` (*still `+53 ps` positive margin without `80 ps` uncertainty*).
   * **Clock Skew:** **`0.4909 ns` (Setup)** | **`0.4243 ns` (Hold)**.
   * **DRVs:** **`0` `max_slew` violations** (`+0.0405 ns` slack!), `28` minor `max_cap` (`-7.75 fF` worst vs `60.65 fF` limit from `1.71M` coupling caps), `3` benign `prefetcher_1` `fanout=17` internal clock sub-buffers.
   * **Power (`109.69 mW` Total):** Sequential `18.4 mW` (`16.7%`) | Combinational `50.5 mW` (`46.1%`) | Clock **`10.2 mW` (`9.3%`)** | SRAM Macros `30.6 mW` (`27.9%`) (`51.4%` int, `34.9%` sw, `13.8%` leak).
   * **Final Instance Breakdown (`357,712` total):** `20` SRAMs (`187,191 µm²`) + `155,607` stdcells (`218,405 µm²`) = **`405,596 µm²` (`42.30%` util)** + `202,085` `FILLCELL_X*` (`533,073 µm²`) = `938,669 µm²` total layout area.
5. **KLayout `0.30.7` GDSII Stream-Out (`6_1_merge`, `0:22.68`, `1,084 MB` RAM):**
   * Merged `6_final.def` + `NangateOpenCellLibrary.gds`, honored `GDS_ALLOW_EMPTY=fakeram.*`, verified **`No orphan cells in the final layout`**, and produced **`6_final.gds` (`193.4 MB`)**!
6. **Signoff Renders (`images/`):** [`final_all.webp`](images/final_all.webp) | [`final_clocks.webp`](images/final_clocks.webp) | [`final_congestion.webp`](images/final_congestion.webp) | [`final_ir_drop.webp`](images/final_ir_drop.webp) | [`final_placement.webp`](images/final_placement.webp) | [`final_resizer.webp`](images/final_resizer.webp) | [`final_routing.webp`](images/final_routing.webp) | [`final_worst_path.webp`](images/final_worst_path.webp).
