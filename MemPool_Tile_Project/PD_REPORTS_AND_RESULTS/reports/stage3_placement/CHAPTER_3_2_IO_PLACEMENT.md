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
| **Config (`design`)** | [config_hier.mk](../../../ORFS_NANGATE45/config_hier.mk) | Supplies `PLACE_PINS_ARGS` (`left:50-950` active window) |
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
| **14** | `{*}[env_var_or_empty PLACE_PINS_ARGS]` | Injects our hierarchical abutment rules from `config_hier.mk`:<br>`-exclude left:0-50 -exclude left:950-1000 -exclude right:* -exclude top:* -exclude bottom:*`<br>Forces all **1,272** pins onto the **left wall (`Y = 50..950 µm`)** on **`metal5`**, keeping `50 µm` corner keep-outs and leaving top, right, and bottom completely clean for multi-tile abutment! |
| **15–18** | `report_design_area` <br> `orfs_write_db .../3_2_place_iop.odb` <br> `write_pin_placement .../3_2_place_iop.tcl` | Reports area, saves the `3_2` ODB, and dumps **`3_2_place_iop.tcl`** (a standalone `place_pin` Tcl file for reuse/auditing). |
| **23** | `source_step_tcl POST IO_PLACEMENT` | Optional post-step hook. |

---

## 4. Interview Preparation Deep Dive

### Track Capacity Math for Our `left:50-950` Window (Why `left:300-800` Hit `PPL-0024`!)
* **Previous (`500 µm`) vs Updated (`900 µm`) Active Left Boundary:** `950 - 50 = 900 µm` on the **left** edge (`metal5`, horizontal direction).
* **`metal5` track pitch** (NanGate45): **`0.28 µm`**.
* **Default OpenROAD Pin Spacing:** `place_pins` enforces **`2 tracks` minimum distance** between adjacent pins ($2 \times 0.28 = \mathbf{0.56\ \mu\text{m}}$ center-to-center) so neighboring `via4`/`via5` drops don't trigger DRC spacing shorts.
* **Why `left:300-800` failed with `[ERROR PPL-0024]`:** $500 / 0.56 = \mathbf{893}$ **legal slots** $< \mathbf{1,272}$ pins (which require at least $1,272 \times 0.56 = \mathbf{712.32\ \mu\text{m}}$).
* **Total Legal Slots with `left:50-950` (`900 µm`):** $900 / 0.56 \approx \mathbf{1,607\ \text{legal positions}}$ (**`3,214`** raw `metal5` tracks).
* **Occupancy:** $1,272 / 1,607 \approx \mathbf{79.2\%}$ (**335 spare legal slots** + `50 µm` corner safety margins!).
* **Why We Kept Single-Edge Left Pins (Rejected Opening Top/Bottom/Right Edges):** `mempool_tile` is a **hierarchical tiled block** meant to be abutted edge-to-edge alongside sibling tiles inside a MemPool Group cluster. Leaving top, right, and bottom edges 100% pin-free allows tiles to butt cleanly against each other without boundary pin collisions, routing all `1,272` tile interface signals cleanly out the dedicated left wall.

### Common Interview Questions
1. **Q: Why does OpenROAD assign `IO_PLACER_H` (`metal5`) to the LEFT/RIGHT die edges and `IO_PLACER_V` (`metal6`) to TOP/BOTTOM?**
   * **A:** Pins enter perpendicular to the boundary edge so internal routes can attach cleanly without jogging parallel to the chip edge. Left/right pins enter horizontally (`metal5` preferred horizontal); top/bottom pins enter vertically (`metal6` preferred vertical).
2. **Q: Why put hierarchical tile pins on middle metals (`metal5`/`metal6`) instead of `metal1`/`metal2` or `metal9`/`metal10`?**
   * **A:** `M1–M3` are densely crowded by standard-cell pins, local signals, and SRAM `M3` pins; `M7–M10` are thick upper PDN/global highways. `M5/M6` sit cleanly in the intermediate routing layers between cell routing and upper power distribution (and step cleanly above `M1–M4` PDN straps/follow-pins).
3. **Q: How does `place_pins` avoid putting a bus's 32 bits scattered randomly across the wall?**
   * **A:** It solves a minimum-HPWL bipartite assignment (Hungarian algorithm / min-cost flow) matching each pin to the centroid of its connected standard cells in `3_1`, naturally ordering bus bits right opposite the registers/crossbar lanes that drive or sample them.

---

## 5. Actual Verified Run Results (`2026-11-29 04:56 IST`)

| Metric | Measured Value | Notes |
| :--- | :---: | :--- |
| **Total Runtime / Peak RAM** | **`4.85 s`** (`4 s` logged) / **`384 MB`** | `394,004 KB` peak, `99%` CPU, **0 errors** |
| **Pin Layer / Active Edge** | **`metal5`** / `left:50-950` (`900 µm`) | Top/Right/Bottom + `50 µm` corners excluded |
| **Pin-to-Pin Default Distance** | `2 tracks` (`0.56 µm`) | `0.28 µm` M5 pitch $\times 2$ |
| **Available Legal Slots (`PPL-0001`)** | **`1,607`** | Matches `900 / 0.56 = 1,607` (`79.2%` slot usage) |
| **Total I/O Pins (`PPL-0002`)** | **`1,272`** | `1,228` w/ sink (`PPL-0003`) + `44` w/o sink (`PPL-0004`) |
| **Slots per Section (`PPL-0005`)** | `200` | `place_pins` partitioned wall into sections cleanly |
| **I/O Nets HPWL (`PPL-0012`)** | **`820,308.50 µm`** (`0.82 m`) | Wirelength from left-wall pins to `3_1` cell clusters |
| **Reported Design Area** | `395,494 µm²` (**`41%` util**) | Unchanged; pins sit on die boundary |
| **Output DB SHA1** | `b7b36c153b9ecb3e672b` | `3_2_place_iop.odb` + `3_2_place_iop.tcl` |

![Step 3.2 I/O Pin Placement Left Wall 1000x1000](images/step3_2_io_placement_1000x1000.jpg)
