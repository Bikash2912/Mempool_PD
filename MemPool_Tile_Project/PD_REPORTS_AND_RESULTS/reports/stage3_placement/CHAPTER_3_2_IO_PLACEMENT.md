# Chapter 3.2: I/O Pin Placement (`3_2_place_iop.odb`)

**Created:** `2026-11-29 04:45 IST`  
**ORFS Script:** [io_placement.tcl](../../../RUN_LOGS_ORFS/ORFS_flow_files/io_placement.tcl)  
**Engine:** OpenROAD `IOP` (`place_pins` — Hungarian / Bipartite Assignment Optimizer)

---

## 1. Brief Explanation

In Step **3.1**, all **138,258 standard cells** settled into natural clusters around our 20 SRAMs while top-level I/O pins were ignored (`-skip_io`).

Now Step **3.2 (`place_pins`)** freezes the **1,272 top-level module ports** (`tcdm_req_*`, `tcdm_resp_*`, `clk_i`, `rst_ni`, AXI, DMA, etc.) onto exact physical metal tracks along the die boundary — looking directly at where Step **3.1** placed the cells that connect to each port!

> **Analogy:** Because you already placed your living room, kitchen, and hallway furniture in Step `3.1`, Step `3.2` cuts the front door right beside the hallway instead of at a random wall corner.

---

## 2. Files Involved

| Role | File | Purpose |
| :--- | :--- | :--- |
| **Input DB** | `results/.../hier/3_1_place_gp_skip_io.odb` | Roughly placed logic clusters + 20 SRAMs + PDN grid |
| **Input SDC** | `results/.../hier/2_floorplan.sdc` | `6.8 ns` timing constraints (loaded for design context) |
| **Config (`platform`)** | `/ORFS/flow/platforms/nangate45/config.mk` | Supplies `IO_PLACER_H ?= metal5` and `IO_PLACER_V ?= metal6` |
| **Config (`design`)** | [config_hier.mk](../../../ORFS_NANGATE45/config_hier.mk) | Supplies `PLACE_PINS_ARGS` (`left:300-800` active window) |
| **Script** | `/ORFS/flow/scripts/io_placement.tcl` | Places top-level pins and exports pin locations |
| **Outputs** | `results/.../hier/3_2_place_iop.odb` <br> `results/.../hier/3_2_place_iop.tcl` | DB with snapped I/O pins + standalone reproducible pin-placement Tcl |

---

## 3. Line-by-Line Script Breakdown (`io_placement.tcl`)

| Line(s) | Tcl Code | Senior PD Explanation |
| :---: | :--- | :--- |
| **1–2** | `source load.tcl` / `erase_non_stage_variables place` | Loads ORFS utilities and clears non-stage variables. |
| **4–8** | `if { ![FLOORPLAN_DEF] && ![FOOTPRINT] && ![FOOTPRINT_TCL] }` | Guard: if a fixed floorplan DEF/footprint already froze pins externally, skip pin placement and just copy `3_1` $\rightarrow$ `3_2` (line 20). Here none are set, so it runs `place_pins`. |
| **9–10** | `load_design 3_1_place_gp_skip_io.odb 2_floorplan.sdc` <br> `source_step_tcl PRE IO_PLACEMENT` | Opens Step `3.1` placed database + SDC constraints and runs any optional user hook. |
| **11–13** | `log_cmd place_pins -hor_layers $::env(IO_PLACER_H) -ver_layers $::env(IO_PLACER_V)` | Assigns pin metal layers:<br>• **`metal5` (`IO_PLACER_H`)** for pins on **LEFT / RIGHT** walls (pins point horizontally inward)<br>• **`metal6` (`IO_PLACER_V`)** for pins on **TOP / BOTTOM** walls (pins point vertically inward) |
| **14** | `{*}[env_var_or_empty PLACE_PINS_ARGS]` | Injects our hierarchical abutment rules from `config_hier.mk`:<br>`-exclude left:0-300 -exclude left:800-1000 -exclude right:* -exclude top:* -exclude bottom:*`<br>Forces all **1,272** pins onto the **left wall (`Y = 300..800 µm`)** on **`metal5`**, leaving `0-300`, `800-1000`, top, right, and bottom completely clean for multi-tile abutment! |
| **15–18** | `report_design_area` <br> `orfs_write_db .../3_2_place_iop.odb` <br> `write_pin_placement .../3_2_place_iop.tcl` | Reports area, saves the `3_2` ODB, and dumps **`3_2_place_iop.tcl`** (a standalone `place_pin` Tcl file for reuse/auditing). |
| **23** | `source_step_tcl POST IO_PLACEMENT` | Optional post-step hook. |

---

## 4. Interview Preparation Deep Dive

### Track Capacity Math for Our `left:300-800` Window
* **Active boundary length:** `800 - 300 = 500 µm` on the **left** edge (`metal5`, horizontal direction).
* **`metal5` track pitch** (NanGate45): **`0.28 µm`**.
* **Total available `metal5` tracks:** $500 / 0.28 \approx \mathbf{1,785\ \text{tracks}}$.
* **Pins to place (`1_synth.json`):** **`1,272` I/O pins**.
* **Occupancy:** $1,272 / 1,785 \approx \mathbf{71.3\%}$ (**~`513` spare tracks** left open for spacing/shielding — guarantees every pin snaps onto a unique legal `metal5` track without overflowing onto blocked edges!).

### Common Interview Questions
1. **Q: Why does OpenROAD assign `IO_PLACER_H` (`metal5`) to the LEFT/RIGHT die edges and `IO_PLACER_V` (`metal6`) to TOP/BOTTOM?**
   * **A:** Pins enter perpendicular to the boundary edge so internal routes can attach cleanly without jogging parallel to the chip edge. Left/right pins enter horizontally (`metal5` preferred horizontal); top/bottom pins enter vertically (`metal6` preferred vertical).
2. **Q: Why put hierarchical tile pins on middle metals (`metal5`/`metal6`) instead of `metal1`/`metal2` or `metal9`/`metal10`?**
   * **A:** `M1–M3` are densely crowded by standard-cell pins, local signals, and SRAM `M3` pins; `M7–M10` are thick upper PDN/global highways. `M5/M6` sit cleanly in the intermediate routing layers between cell routing and upper power distribution (and step cleanly above `M1–M4` PDN straps/follow-pins).
3. **Q: How does `place_pins` avoid putting a bus's 32 bits scattered randomly across the wall?**
   * **A:** It solves a minimum-HPWL bipartite assignment (Hungarian algorithm / min-cost flow) matching each pin to the centroid of its connected standard cells in `3_1`, naturally ordering bus bits right opposite the registers/crossbar lanes that drive or sample them.

---

## 5. Actual Run Results

*Run pending — execute `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_2_place_iop.odb` and paste the log output here to populate!*
