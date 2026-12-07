# MemPool Tile Physical Design — Master Progress Tracker

**Design**: `mempool_tile_wrap` (4-Core RISC-V Snitch Tile, 16 TCDM Banks, 4 I-Cache Slices)  
**Target PDK**: NanGate 45nm (`nangate45`)  
**Tools**: Yosys `0.64+post` | OpenROAD `26Q2-2270-g4c26918f5a`  
**GitHub Repo**: `https://github.com/Bikash2912/Mempool_PD`  
**Debug Journal**: See [debug_log.md](debug_log.md) for the timestamped log of all errors, root causes, and fixes.  
**Learnings & Q&A Index**: See [learnings.md](learnings.md) for the EDA Tool Stack Glossary, trade-off notes, and timestamped Q&A index.  
**Master Metrics Ledger**: See [metrics_ledger.md](metrics_ledger.md) for every exact numerical measurement across all stages in one table.  

---

## 1. Environment & Docker Persistence Map

Because ORFS runs inside Docker (`openroad/orfs:latest`) via `make gui_container`, the filesystem works as follows:

| Location | Persistence Across Container Restarts | Notes |
| :--- | :--- | :--- |
| **`/ORFS/...`** (Maps to `~/ORFS/...` on Ubuntu) | **PERMANENT** | All `designs/`, `results/`, `logs/`, `objects/`, and `Makefile` are saved directly on the Ubuntu hard drive. |
| **`/usr/local/bin/*` & `/ORFS/tools/install/*`** | **RESETS ON NEW CONTAINER** | Tool symlinks inside the container OS reset when `exit` is called. Run `make fix_tools` (and symlink Yosys if needed) on fresh container launch. |
| **`/media/sf_MemPool_Tile_Project`** (Ubuntu Host only) | **PERMANENT (Windows Sync)** | Shared folder linked to `C:\Users\bikas\Downloads\MemPool_Tile_Project`. Add with **Auto-mount + Make Permanent** in VirtualBox. |

---

## 2. Log of All Changes & Fixes Applied

| # | Area | File / Target | Change Made & Reason |
| :---: | :--- | :--- | :--- |
| **1** | **Ubuntu VM RAM** | `/swapfile` & `/etc/fstab` | Added **8 GB swap file** (total working memory: ~13.1 GB) to prevent OpenROAD OOM crashes on 137k cells. |
| **2** | **Flow Makefile** | `~/ORFS/flow/Makefile` | Custom targets `container`, `gui_container` (X11 display forwarding), and `fix_tools`. |
| **3** | **Design Collateral** | `~/ORFS/flow/designs/nangate45/mempool_tile/` | Copied collateral from `orfs_config/` + `mempool_tile_wrap.v` (20.9 MB netlist, SDC, LEFs, LIBs, configs). |
| **4** | **Tool Symlink Fix** | `/ORFS/tools/install/yosys/bin/yosys` | Linked to `/usr/local/bin/yosys` inside container so `scripts/synth.sh` locates Yosys. |
| **5** | **Config Drift Fix** | `designs/nangate45/mempool_tile/config.mk` & `config_hier.mk` | Commented out `export FLOORPLAN_DEF` (`#export FLOORPLAN_DEF = ...`) because OpenROAD `26Q2` rejects defining both `FLOORPLAN_DEF` and `DIE_AREA`/`CORE_AREA`. |
| **6** | **Clock Target Fix** | `mempool_tile_wrap.sdc`, `1_synth.sdc`, `config*.mk` | Relaxed clock period from `4.0 ns` (250 MHz) to **`6.8 ns` (147 MHz)** (original MemPool SDC) to eliminate the Resizer rollback loop at `-0.193 ns` WNS during `2_1_floorplan`. |
| **7** | **Repo Restructure** | Repo Root (`architecture/`, `physical_design/`, `orfs_config/`, `design_source/`, `macros/`, `verification/`) | Unwrapped double nesting, deduplicated `62+ MB` of redundant logs/DEFs/SDCs, renamed `DIAGRAMS/` $\rightarrow$ `architecture/`, removed `CHECKSUMS/` & empty `LOCAL_MODIFICATIONS/`, unified lowercase naming & verified `134/134` links. |
| **8** | **Two-Phase CTS Fix** | `orfs_config/extra_cts.tcl`, `config_hier.mk`, `flow_scripts/cts.tcl` | Added 2-phase `EXTRA_CTS_TCL` sub-process CTS for `16` derived `gen_latch_clk_vld` clock gates (avoiding `CTS-0065` & `placeDummyCell` segfault via `-dont_use_dummy_load`), slashing setup violations `7,903 -> 522 -> 0` and runtime to `8:32.26`. |

---

## 3. Stage-by-Stage Execution Checklist

### ✅ Stage 1: Synthesis & Database Creation (`COMPLETE`)
- **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk synth`
- **Outputs**: `results/nangate45/mempool_tile/hier/1_synth.odb`, `1_synth.sdc` (updated to 6.8 ns / 6800 ps), `1_2_yosys.v`
- **Key Metrics**:
  - Standard Cells: **137,427** ($205,747\ \mu\text{m}^2$) | SRAM Macros: **20** ($187,191\ \mu\text{m}^2$)
  - Total Area: **$392,938\ \mu\text{m}^2$** | Nets: **142,812** | I/O Pins: **1,272**
  - Target Clock: **6.8 ns (147 MHz)** (updated from initial 4.0 ns)
  - Runtime: Yosys 91.08 s (773 MB peak) | OpenROAD link 14.97 s (719 MB peak)

---

### ✅ Stage 2: Manual Floorplanning & Macro Placement (`COMPLETE — 1000 × 1000 µm, 41% Utilization`)

- [x] **Step 2.1: Die, Core, Tracks & Pre-Place Timing Check (`2_1_floorplan.odb`) — COMPLETE ✅ (Updated to `1000 × 1000 µm`)**
  - Command: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/2_1_floorplan.odb`
  - Runtime: **51.23 s** | Peak RAM: **721 MB** | Errors: **0** | Zero site-snapping warnings (`IFP-0028` resolved)
  - Die BBox: `(0, 0)` to `(1000, 1000) um` ($1.0\text{ mm}^2$)
  - Core BBox: `(10.070, 11.200)` to `(989.900, 989.800) um` ($958,861.64\ \mu\text{m}^2$, **699 rows × 5,157 sites**)
  - Tie Cells Inserted: `847 LOGIC0_X1`, `6 LOGIC1_X1`
  - Design Area: **$393,380\ \mu\text{m}^2$** | Effective Utilization: **41%**
  - Setup WNS: **0.000 ns** (`[INFO RSZ-0098] No setup violations found`, `repair_timing`: 3.57 s)

- [x] **Step 2.2: Manual Macro Placement (`2_2_floorplan_macro.odb`) — COMPLETE ✅ (`1000 × 1000 µm` Compact Practical Die)**
  - Script executed in GUI: [manual_macro_1000x1000.tcl](../orfs_config/manual_macro_1000x1000.tcl) (`MY`/`R0` mirrored pairs, `39.90 µm` pin channels, `20.14 µm` back-to-back channels, `94.43 µm` left I/O gutter for `left:300-800`).
  - Visually verified all 20 macros placed cleanly inside `CORE_AREA` (`MPL-0035` auto-snapped Y by `+0.07 µm` to half-track `30.870`/`800.870 µm`; normal `MPL-0002` on 53 off-track `fakeram45` pins).
  - Earlier `2000×2000` manual placement kept archived in `stage2_floorplan/artifacts/2_2_floorplan_macro.tcl` & `.def`.
  - ![Step 2.2 Macro Placement 1000x1000](stage2_floorplan/images/step2_2_macro_placement_1000x1000.jpg)

- [x] **Step 2.3: Tapcell & Welltie Insertion (`2_3_floorplan_tapcell.odb`) — COMPLETE ✅**
  - Command: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/2_3_floorplan_tapcell.odb`
  - Runtime: **4.54 s** | Peak RAM: **293 MB** | Errors: **0**
  - Row Cut (`ODB-0303`): `699` rows (`3,604,743` sites) cut around `20` macros $\rightarrow$ **`3,007` row segments (`2,825,107` sites)**
  - Cells Inserted (`TAP-0004` / `TAP-0005`): **`1,398` endcaps** + **`1,932` tapcells** (`TAPCELL_X1` every `120 µm`)
  - Design Area: **$395,494\ \mu\text{m}^2$** (`+2,114 µm²` from taps/endcaps) | Effective Utilization: **41%**
  - ![Step 2.3 Tapcells & Endcaps Near Macro](stage2_floorplan/images/step2_3_tapcell_macro_edge.png)
  - ![Step 2.3 Single Tapcell Close-Up](stage2_floorplan/images/step2_3_tapcell_zoom.png)

- [x] **Step 2.4: Power Distribution Network (`2_4_floorplan_pdn.odb`) — COMPLETE ✅**
  - Command: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/2_4_floorplan_pdn.odb`
  - Runtime: **13.89 s** (`pdngen`: **2.08 s**) | Peak RAM: **448 MB** | Errors: **0**
  - Grids Built (`PDN-0001`): `grid` (`metal1` follow-pins, `metal4` vert straps, `metal7` horiz highways) + **`CORE_macro_grid_1` on all 20 SRAMs** (`metal5`/`metal6` hooking to `metal4` macro power pins).
  - Design Area: **$395,494\ \mu\text{m}^2$** | Effective Utilization: **41%**
  - *(Routing bounds verified: `MIN_ROUTING_LAYER = metal2`, `MIN_CLK_ROUTING_LAYER = metal4`, `MAX_ROUTING_LAYER = metal10`)*
  - ![Step 2.4 PDN Power Grid 1000x1000](stage2_floorplan/images/step2_4_pdn_1000x1000.jpg)

---

### ✅ Stage 3: Standard-Cell & I/O Pin Placement (`COMPLETE ✅ — 1000 × 1000 µm, 41% Util, 0 Violations`)
- [x] **Step 3.1: Global Placement Skip I/O (`3_1_place_gp_skip_io.odb`) — COMPLETE ✅** ([Chapter 3.1 Guide](stage3_placement/chapter_3_1_global_place_skip_io.md))
  - Command: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_1_place_gp_skip_io.odb`
  - Runtime: **121 s** (`RePlAce`: **107 s**, `522` Nesterov iterations) | Peak RAM: **640 MB** | Errors: **0**
  - Target Density: **`0.4580`** (from lower bound `0.31` + `ADDON 0.20`, `pad=0`) | StdCell Core Util: **`30.255%`**
  - Final Convergence: `Overflow = 0.0993` (`< 0.10`), `HPWL = 2,818,713 µm` (`2.82 m`), `Movable = 138,258`
  - ![Step 3.1 Global Placement Skip I/O 1000x1000](stage3_placement/images/step3_1_global_place_skip_io_1000x1000.jpg)
  - ![Step 3.1 Placement Density Heatmap 1000x1000](stage3_placement/images/step3_1_density_heatmap_1000x1000.jpg)
- [x] **Step 3.2: I/O Pin Placement (`3_2_place_iop.odb`) — COMPLETE ✅** ([Chapter 3.2 Guide](stage3_placement/chapter_3_2_io_placement.md))
  - Command: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_2_place_iop.odb`
  - Runtime: **4.85 s** | Peak RAM: **384 MB** | Errors: **0** | Left window updated to `left:50-950` (`900 µm`) after `PPL-0024`
  - Slots (`PPL-0001`): **`1,607`** (`metal5`, `2-track` `0.56 µm` spacing) for **`1,272`** pins (`1,228` w/ sink + `44` w/o sink)
  - I/O Nets HPWL (`PPL-0012`): **`820,308.50 µm`** (`0.82 m`) | Output SHA1: `b7b36c153b9ecb3e672b`
  - ![Step 3.2 I/O Placement 1000x1000](stage3_placement/images/step3_2_io_placement_1000x1000.jpg)
- [x] **Step 3.3: Global Placement w/ I/O (`3_3_place_gp.odb`) — COMPLETE + GUI CHECKED ✅** ([Chapter 3.3 Guide](stage3_placement/chapter_3_3_global_place.md))
  - Command: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_3_place_gp.odb`
  - Runtime: **622 s (`10:22.90`)** (`RePlAce 567 s`, `estimate_parasitics 5 s`) | Peak RAM: **1,751 MB** | Errors: **0** | SHA1: `2bf273385ce73abf343b`
  - Pre-GP Port Buffers: Removed `9,376` Yosys buffers; inserted **`1,149` `BUF_X1`** (`525` in + `624` out)
  - Convergence & Routability: **`1,412` iterations** (`1,020` routability iters; weighted congestion `1.1571` $\rightarrow$ **`1.0676`**), `Overflow = 0.0995`, `HPWL = 3,213,394 µm` (`3.21 m`)
  - Extracted Timing & Power (`3_global_place.rpt`): **Setup WNS `0.00 ns` (`Fmax = 258.69 MHz`)** | Hold `-0.0355 ns` | Power **`95.19 mW`** | Design Area **`395,873 µm²`** (`41.29%` util)
  - ![Step 3.3 Global Placement Heatmap 1000x1000](stage3_placement/images/step3_3_global_place_heatmap_1000x1000.jpg)
- [x] **Step 3.4: Timing Repair & Resizing (`3_4_place_resized.odb`) — COMPLETE + GUI CHECKED ✅** ([Chapter 3.4 Guide](stage3_placement/chapter_3_4_resize.md))
  - Command: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_4_place_resized.odb`
  - Runtime: **156 s (`2:36.45`)** (`parasitics 16 s`, `repair_design 37.55 s`) | Peak RAM: **848 MB** | Errors: **0** | SHA1: `351fb3a5c6d6d9a2b174`
  - Electrical DRVs Fixed: Found only **`1` slew + `18` cap** violations (`0` fanout, `0` long wires); resized **`1`**, inserted **`18` buffers** (`146,088 -> 146,106`, `+36` pins) $\rightarrow$ **`0` slew / `0` cap / `0` fanout / `0` floating**
  - Extracted Timing & Power (`3_resizer.rpt`): **Setup WNS `0.00 ns` (`Fmax = 258.69 MHz`)** | Hold `-0.0355 ns` (`354` viols) | Power **`95.21 mW`** | Area **`395,902 µm²`** (`41.29%` util)
  - ![Step 3.4 Pre-Legalization StdCells Zoom](stage3_placement/images/step3_4_before_legalization_zoom.jpg)
- [x] **Step 3.5: Detailed Placement / Legalization (`3_5_place_dp.odb`) — COMPLETE + GUI VERIFIED ✅** ([Chapter 3.5 Guide](stage3_placement/chapter_3_5_detail_place.md))
  - Command: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_5_place_dp.odb`
  - Runtime: **178 s (`2:58.36`)** (`detailed_placement 5 s`, `improve_placement 73 s`, `parasitics 15 s`) | Peak RAM: **1,147 MB** | Errors: **0** | SHA1: `bffdb51a2116ac0771e1`
  - Legalization (`OpenDP`): **`138,140` cells (`100.00%` success)** snapped onto `0.19 × 1.40 µm` rows (`0.93 µm` avg shift, `32.47 µm` max, **`0` violations** across overlaps/rows/sites/edges/padding)
  - Wirelength Polishing (`DPO + Mirroring`): `3,321,343.5` $\rightarrow$ `3,210,947.5 µm` (`-3.3%`, via swaps + `46,274` flips) $\rightarrow$ **`3,210,299.5 µm`** (`5,337` mirrored instances)
  - Extracted Final Stage 3 Signoff (`3_detailed_place.rpt`): **Setup WNS `0.00 ns` (`0` viols, `Fmax = 259.92 MHz`)** | Hold `-0.0353 ns` (`351` pre-CTS viols) | **`0` slew/cap/fanout/floating DRVs** | Power **`95.19 mW`** (`Seq 19.6%`, `Comb 48.2%`, `SRAMs 32.2%`) | Area **`395,902 µm²`** (`41.29%` util)
  - ![Step 3.5 Legalized StdCells Row Alignment Zoom](stage3_placement/images/step3_5_after_legalization_zoom.jpg)
  - ![Step 3.5 SRAM Macro Channels Zoom](stage3_placement/images/step3_5_macro_channel_zoom.jpg)
  - ![Step 3.5 I-Cache Macro Halo Zoom](stage3_placement/images/step3_5_icache_macro_halo_zoom.jpg)

---

## 4. Current Status & Next Steps (`2026-12-07 12:42 IST`)

* **ALL 6 STAGES (`1_synth` $\rightarrow$ `6_final.gds`) ARE 100% COMPLETE — `mempool_tile_wrap` TAPED OUT! 🎉✅**
  * **Total RTL-to-GDSII Runtime:** **`9,616 s` (~`2h 40m`)**, Peak RAM **`4,479 MB`**, **`0` errors**.
  * **Final `.spef` Signoff (`6_finish.rpt` / `6_report.json`):** `255.27 MHz` Fmax (`3.92 ns` vs `6.80 ns`), `-26 ps` setup / `-27 ps` hold against `80 ps` uncertainty (`+54 ps` / `+53 ps` margin without uncertainty), `0.491 ns` skew, **`0` DRCs**, **`0` antennas**, **`0.70%` VDD / `0.58%` VSS IR drop**, **`109.69 mW` total power**, **`6_final.gds` (`193.4 MB`)**.
* **Post-Tapeout Visualizations:**
  * Open `6_final.gds` in Windows KLayout with [`freepdk45_3d.lyd25`](stage6_final/gds/freepdk45_3d.lyd25) for 2.5D/3D transistor + via + metal extrusion!

---

### ✅ Stage 4: Clock Tree Synthesis (`cts` — *100% COMPLETE & GUI-Verified ✅*)
- [x] **Step 4.1: Two-Phase `TritonCTS` + Post-CTS Setup/Hold Closure (`4_1_cts.odb`)** ([Chapter 4.1 Guide](stage4_cts/chapter_4_1_cts.md)) — *`0` Setup (`260.7 MHz`), `0` Hold (`3,924` bufs), `0.42 ns` skew, `0` slew/cap DRVs, `8:32.26`*
  - ![Step 4.1 Full-Die Clock Tree Distribution](stage4_cts/images/step4_1_clock_tree_die_flylines.jpg)
  - ![Step 4.1 Clock Tree Viewer](stage4_cts/images/step4_1_clock_tree_viewer.png)
  - ![Step 4.1 Placement Density Heatmap](stage4_cts/images/step4_1_placement_density.jpg)
- [x] **Step 4.2: Final `4_cts.odb` Handoff Copy** — *Verified up to date ✅*
### ✅ Stage 5: Global & Detailed Routing (`route` — *100% COMPLETE & GUI-Verified ✅*)
- [x] **Step 5.1: Global Route, 3D Timing/Power Recovery & Antenna Repair (`5_1_grt.odb`)** ([Chapter 5.1 Guide](stage5_routing/chapter_5_1_global_route.md)) — *`0/0/0` overflow (`28.73%` usage), `0` antennas, `259.0 MHz`, `21:44.51`, 5 GUI views archived*
  - ![Step 5.1 Full-Die Global Route & PDN](stage5_routing/images/step5_1_global_route_die_and_pdn.jpg)
  - ![Step 5.1 Routing Congestion Heatmap](stage5_routing/images/step5_1_routing_congestion.jpg)
  - ![Step 5.1 Left I/O Pins Before Detailed Route](stage5_routing/images/step5_1_io_pins_before_detail_route.png)
- [x] **Step 5.2: Detailed Routing & DRC Closure (`5_2_route.odb`)** ([Chapter 5.2 Guide](stage5_routing/chapter_5_2_detail_route.md)) — *`38,872 -> 0` DRCs in `6` iters, `0` antennas, `3.97 m` wirelength, `1,050,577` vias, `1:33:05.98`*
  - ![Step 5.2 Physical Metal Layers Stack](stage5_routing/images/step5_2_metal_layers_die.jpg)
  - ![Step 5.2 Physical Clock Tree Copper](stage5_routing/images/step5_2_clock_metal_routes.jpg)
  - ![Step 5.2 Full-Die Routed Layout](stage5_routing/images/step5_2_full_die_routed.jpg)
- [x] **Step 5.3: Filler Cell Insertion (`5_3_fillcell.odb` $\rightarrow$ `5_route.odb`)** ([Chapter 5.3 Guide](stage5_routing/chapter_5_3_fillcell.md)) — *`202,085` `FILLCELL_X*` placed, `0` viols, `0:30.17`*
### ✅ Stage 6: Final Signoff Extraction, IR Drop & GDSII Export (`finish` — *100% COMPLETE ✅*)
- [x] **Step 6.1–6.3: `6_1_fill` + `OpenRCX` (`.spef`) + `PSM` IR Drop + `KLayout` `6_final.gds` Export** ([Chapter 6 Guide](stage6_final/chapter_6_1_finish.md)) — *`1.71M` coupling caps, `0.70%` VDD IR drop, `255.27 MHz` Fmax, `109.69 mW`, `6_final.gds` (`193.4 MB`)*
  - ![Stage 6 Final Full-Die Layout](stage6_final/images/final_all.webp)
  - ![Stage 6 Static IR Drop Map](stage6_final/images/final_ir_drop.webp)
  - ![Stage 6 Final Critical Path](stage6_final/images/final_worst_path.webp)
