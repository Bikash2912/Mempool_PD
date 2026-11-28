# Chapter 3.1: Initial Global Placement (`3_1_place_gp_skip_io.odb`)

**Created:** `2026-11-29 04:09 IST`  
**ORFS Script:** [global_place_skip_io.tcl](../../../RUN_LOGS_ORFS/ORFS_flow_files/global_place_skip_io.tcl)  
**Engine:** OpenROAD `RePlAce` (Analytic Nesterov Global Placer)

---

## 1. Brief Explanation

Up until Stage 2.4, all **138,258 standard cells** (including 853 tie cells) are still **`UNPLACED`** — they have no `(X, Y)` coordinates. Only your 20 SRAMs, 1,932 tapcells, 1,398 endcaps, and the PDN mesh exist physically.

Step **3.1** runs **Global Placement (`RePlAce`) while deliberately ignoring (`-skip_io`) the `1,272` unplaced top-level I/O pins**.  
Why? So the 4 Snitch cores, crossbar (`stream_xbar`), and register files arrange themselves naturally around the **20 placed SRAMs** without being dragged toward `(0, 0)` where unplaced pins sit. Next, Step **3.2** will look at where these logic clusters landed and drop the `1,272` I/O pins cleanly on the left wall right beside them!

> **Analogy:** Arranging furniture inside a house *before* cutting the front door — first you group the sofa, dining table, and kitchen naturally (`3_1`), then you see where the hallway faces and place the door (`3_2`), then you fine-tune the furniture (`3_3`).

---

## 2. Files Involved

| Role | File | Purpose |
| :--- | :--- | :--- |
| **Input DB** | `results/.../hier/2_floorplan.odb` | Completed Stage 2 layout (20 SRAMs, 3,007 cut rows, taps, PDN grid) |
| **Input SDC** | `results/.../hier/2_floorplan.sdc` | `6.8 ns` (`147 MHz`) timing constraints |
| **Libs** | `NangateOpenCellLibrary_typical.lib`, `fakeram45_*.lib` | Cell areas & timing |
| **Script** | `/ORFS/flow/scripts/global_place_skip_io.tcl` | Orchestrates `-skip_io` global placement |
| **Config** | [config_hier.mk](../../../ORFS_NANGATE45/config_hier.mk) + [config.mk](../../../ORFS_NANGATE45/config.mk) | Supplies `PLACE_DENSITY_LB_ADDON ?= 0.20` |
| **Output** | `results/.../hier/3_1_place_gp_skip_io.odb` | First rough `(X, Y)` coordinates of all stdcells *(overlaps still allowed here!)* |

---

## 3. Line-by-Line Script Breakdown (`global_place_skip_io.tcl`)

| Line(s) | Tcl Code | Senior PD Explanation |
| :---: | :--- | :--- |
| **1–2** | `source load.tcl` / `erase_non_stage_variables place` | Loads ORFS helper procs and clears leftover variables from Stage 2. |
| **3** | `load_design 2_floorplan.odb 2_floorplan.sdc` | Opens the finished Stage 2 database and timing constraints. |
| **4** | `source_step_tcl PRE GLOBAL_PLACE_SKIP_IO` | Optional pre-step hook for custom user Tcl tweaks. |
| **6–9** | `if { FLOORPLAN_DEF } ... elseif { [all_pins_placed] }` | Safety guard: skips `3_1` if pins were *already* frozen in a pre-made DEF or already placed manually. In our flow, neither is true $\rightarrow$ enters `else`. |
| **11** | `log_cmd global_placement -skip_io` | Runs **`RePlAce`** while ignoring all connections to top-level chip I/O pins (`-skip_io`). |
| **11** | `-density [place_density_with_lb_addon]` | Sets target cell clustering density = **`stdcell lower-bound utilization + PLACE_DENSITY_LB_ADDON (0.20)`** so cells cluster reasonably instead of scattering thinly across empty whitespace. |
| **12–13** | `-pad_left $::env(CELL_PAD_IN_SITES_GLOBAL_PLACEMENT)` <br> `-pad_right $::env(CELL_PAD_IN_SITES_GLOBAL_PLACEMENT)` | **Cell Padding:** Adds invisible whitespace padding (`N` sites of `0.19 µm`) to the left and right of every standard cell during global placement so `RePlAce` doesn't pack complex gates (`AOI`, `MUX`, `DFF`) bumper-to-bumper and choke `M1/M2` pin routing! |
| **14** | `{*}[env_var_or_empty GLOBAL_PLACEMENT_ARGS]` | Appends any extra design-specific `global_placement` flags if set. |
| **17–21** | `source_step_tcl POST ...` / `report_design_area` / `orfs_write_db 3_1_place_gp_skip_io.odb` | Prints area report and saves the Stage 3.1 database. |

---

## 4. Interview Preparation Deep Dive

1. **Q: How does Global Placement (`RePlAce`) actually move 138,000 cells mathematically?**
   * **A:** OpenROAD's `RePlAce` is an **electrostatic / Nesterov analytic placer**. It models cells like charged particles pulling toward each other via **Wirelength springs (HPWL — Half-Perimeter Wirelength)** while simultaneously repelling each other via an **electrostatic density potential** so they spread smoothly until density matches `-density` everywhere without piling on top of SRAM macros!
2. **Q: Are cells snapped cleanly to rows without overlaps after Step 3.1?**
   * **A:** **NO!** Global Placement produces a *continuous, approximate* placement where cells can float slightly between rows or overlap slightly. Exact row-snapping and zero-overlap legalization happen later in **Step 3.5 (`detail_place` / `OpenDP`)**.
3. **Q: Why does cell padding (`-pad_left` / `-pad_right`) exist?**
   * **A:** High-pin-count cells (`DFF_X1`, `MUX4_X1`, `FA_X1`) need extra adjacent empty sites so vertical `metal2` vias and horizontal `metal1/3` signal tracks can drop onto their pins without triggering DRC spacing shorts during Stage 5 Detailed Routing.
4. **Q: What happens if `-density` is set too high (e.g., `0.90`) vs too low (`0.20`)?**
   * **Too high:** Cells pack into tight blobs $\rightarrow$ severe routing congestion & DRC shorts + no room for Stage 3.4/4 buffers.
   * **Too low:** Cells spread far apart $\rightarrow$ long wires $\rightarrow$ higher RC delay & timing violations.

---

## 5. Actual Verified Run Results (`2026-11-29 04:26 IST`)

| Metric | Measured Value | Notes |
| :--- | :---: | :--- |
| **Total Runtime / RePlAce** | `121 s` (`107 s`) | Peak RAM: `640 MB`, **0 errors** |
| **Iterations to Converge** | **`522`** | Stopped cleanly when `Overflow` crossed `< 0.10` (**`0.0993`**) |
| **Target Density / Padding** | **`0.4580`** / `pad = 0` | From lower bound `0.3100` + `ADDON 0.20` |
| **Virtual Movable Area** | `226,719.00 µm²` | `206,189.37` real + `20,529.63` pin-density adjust (`GPL-0035`) |
| **Free Core Area / StdCell Util** | `749,364.83 µm²` / **`30.255%`** | `138,258` movable + `7,966` fixed + `4,556` dummy tiles |
| **Final HPWL** | **`2,818,713 µm`** (`2.82 m`) | Dropped `-3.6%` from iter 390 peak (`2.92 m`) as cells settled |
| **Suggested Densities (`GPL-1006`)** | `0.3362` (90% free) / `0.3782` (80%) / `0.6051` (50%) | Our `0.4580` sits cleanly in the sweet spot |
| **Final Reported Design Area** | `395,494 µm²` (**`41%` util**) | Same real silicon area; `RePlAce` inflation is temporary |

![Step 3.1 Global Placement Skip I/O Layout](images/step3_1_global_place_skip_io_1000x1000.jpg)

![Step 3.1 Placement Density Heatmap](images/step3_1_density_heatmap_1000x1000.jpg)
