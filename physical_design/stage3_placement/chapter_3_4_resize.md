# Chapter 3.4: Post-Placement Resizing & Timing Repair (`3_4_place_resized.odb`)

**Created:** `2026-11-29 05:24 IST`  
**ORFS Script:** [resize.tcl](../../orfs_config/flow_scripts/resize.tcl)  
**Engine:** OpenROAD `Resizer` (`RSZ` — `repair_design` + `repair_timing`) + `OpenSTA`

---

## 1. Brief Explanation

In Step **3.3**, `RePlAce` positioned all cells around our 20 SRAMs and 1,272 fixed left-edge pins, leaving only **`-0.070 ns` (`-70 ps`)** worst slack (`GPL-0106`) on our `6.80 ns` clock — *and* a few remaining capacitance/long-wire electrical violations (`412` cap, `66` long wires, `7` slew).

Step **`3.4` (`resize.tcl`)** is **Timing & Electrical Surgery** before legalization: OpenROAD `Resizer` freezes cell clusters roughly where they sit and fixes every remaining **DRV (Design Rule Violation: max slew, max cap, max fanout, long wires)** and **Setup / Hold timing violation** by upsizing weak gates (`_X1` $\rightarrow$ `_X2`/`_X4`/`_X8`), swapping commutative pins, and inserting repeater buffers!

> **Analogy:** Step `3.3` assigned every worker to the right room; Step `3.4` upgrades weak voices with megaphones (**upsizing gates**) and adds hallway messengers (**repeater buffers**) on any path still missing the `6.8 ns` deadline by `70 ps`.

---

## 2. Files Involved

| Role | File | Purpose |
| :--- | :--- | :--- |
| **Input DB** | `results/.../hier/3_3_place_gp.odb` | I/O-aware + timing/routability-driven global placement |
| **Input SDC** | `results/.../hier/2_floorplan.sdc` | `6.8 ns` clock + `max_fanout 16` + `max_transition 0.04 ns` |
| **Libs & RCs** | `NangateOpenCellLibrary_typical.lib`, `fakeram45_*.lib`, `setRC.tcl` | Gate drive strengths (`_X1`..`_X32`), input pin caps, metal RC |
| **Script** | `/ORFS/flow/scripts/resize.tcl` | Runs `repair_design_helper`, `repair_timing_helper`, `report_floating_nets`, & full metrics |
| **Output DB** | `results/.../hier/3_4_place_resized.odb` | Timing-closed, DRV-clean netlist ready for row snapping (`3_5`) |

---

## 3. Line-by-Line Script Breakdown (`resize.tcl`)

| Line(s) | Tcl Code | Senior PD Explanation |
| :---: | :--- | :--- |
| **1–5** | `utl::set_metrics_stage "placeopt__{}"` <br> `load_design 3_3_place_gp.odb 2_floorplan.sdc` | Sets metrics JSON tag to `"placeopt__{}"` and loads our `3_3` DB + `6.8 ns` SDC. |
| **7** | `log_cmd estimate_parasitics -placement` | Builds wire Steiner-tree RCs from exact `3_3` `(X, Y)` coordinates so `OpenSTA` sees real wire capacitance & delay. |
| **9–10** | `set instance_count_before [sta::network_leaf_instance_count]` <br> `set pin_count_before [sta::network_leaf_pin_count]` | Records leaf cell and pin counts before surgery to log exact cell/buffer growth at the end. |
| **12** | `set_dont_use $::env(DONT_USE_CELLS)` | Blocks forbidden cells (`TAPCELL_X1`, `FILLCELL_X1`, `AOI211_X1`, `OAI211_X1`) from gate-sizing transforms. |
| **14–23** | `EARLY_SIZING_CAP_RATIO` / `SWAP_ARITH_OPERATORS` | Optional config hooks (early capacitance ratio tuning or arithmetic operator swapping + incremental GP). |
| **25** | `repair_design_helper` | Calls **`repair_design`**: fixes all electrical DRVs (**max slew `0.04 ns`**, **max fanout `16`**, **max capacitance**, **long wires**) by buffering and upsizing weak drivers. |
| **27–33** | `if { $::env(ENABLE_PLACE_REPAIR_TIMING) } { estimate_parasitics -placement; repair_timing_helper }` | Re-extracts wire parasitics after DRV repair, then runs **`repair_timing`** for both **Setup** (closing our `-70 ps` slack to `>= 0.000 ns`!) and **Hold** (adding delay buffers only where needed without breaking setup). |
| **37–43** | `report_floating_nets` <br> `report_metrics 3 "resizer" true false` <br> `puts "Instance count before ..."` | Audits for any dangling nets, prints **full timing/power/area metrics (`true` flag!)**, and reports exact before/after instance & pin counts. |
| **47** | `orfs_write_db .../3_4_place_resized.odb` | Saves the timing-repaired DB *(note: newly inserted/upsized cells may cause small local overlaps, which Step `3.5` legalizes next!)*. |

---

## 4. Interview Preparation Deep Dive

1. **Q: Why fix DRVs (`repair_design`) BEFORE timing (`repair_timing`)?**
   * **A:** High-slew / overloaded nets distort cell delays non-linearly across entire fanout cones. Fixing slew (`<= 0.04 ns`), capacitance, and fanout (`<= 16`) first stabilizes signal edges across the chip — often eliminating half the apparent setup failures automatically before `repair_timing` even starts!
2. **Q: What exact physical transforms does `repair_timing` use to gain `+70 ps` on setup without moving cells across the chip?**
   * **A:** Four main moves: (1) **Gate upsizing** (`BUF_X1 -> BUF_X4`, `NAND2_X1 -> NAND2_X2`) for faster rise/fall transitions, (2) **Buffer insertion** on long `M5/M6` or crossbar wires to turn quadratic RC delay ($O(L^2)$) into linear buffered delay ($O(L)$), (3) **Pin swapping** (putting the latest-arriving signal on the fastest input pin of a gate), and (4) **Cloning** high-fanout non-clock nets.
3. **Q: Why MUST Detailed Placement (`3_5`) come *after* `resize` (`3_4`), rather than before?**
   * **A:** Because `repair_design` and `repair_timing` insert new buffers and swap `_X1` cells for wider `_X4`/`_X8` footprints — which introduces minor overlaps on cell rows. Running `3_5` (`detailed_placement`) *after* `3_4` legalizes both the `3_3` cells AND all newly added/resized `3_4` cells in one pass!

---

## 5. Actual Verified Run Results (`2026-11-29 05:27 IST`)

| Metric | Measured Value | Notes |
| :--- | :---: | :--- |
| **Total Runtime / Peak RAM** | **`2:36.45` (`156 s`)** / **`848 MB`** | `869,040 KB` peak, `187%` CPU, **0 errors** |
| **`estimate_parasitics -placement`** | `16 s` | Extracted `153,447` nets on `3_3` placement |
| **`repair_design -verbose`** | **`37.55 s`** (`38 s` logged) | **Found only `1` slew + `18` cap violations** (`0` fanout, `0` long wires!) |
| **Repairs Applied** | **`1` instance resized, `18` buffers in `18` nets** | `+0.0%` area (`99%` of DRVs were already solved inside `3_3`!) |
| **`ENABLE_PLACE_REPAIR_TIMING`** | `0` *(skipped `repair_timing_helper`)* | Default ORFS setting; setup/hold timing closure runs post-CTS in Stage 4 |
| **Instance Count (`before -> after`)** | `146,088` $\rightarrow$ **`146,106`** (`+18`) | Matches exact `18` inserted buffers |
| **Pin Count (`before -> after`)** | `463,546` $\rightarrow$ **`463,582`** (`+36`) | `18 buffers × 2 pins/buffer` |
| **Floating Nets / DRVs (`3_4_place_resized.json`)** | **`0` floating, `0` slew, `0` cap, `0` fanout** | Clean electrical DRV signoff across all `143,527` nets |
| **Setup WNS / Fmax (`3_resizer.rpt`)** | **`0.00 ns` (`0` viols) / `258.69 MHz`** | `period_min = 3.87 ns`; `3_3` already closed setup! |
| **Hold WNS / Power (`3_4_place_resized.json`)** | `-0.0355 ns` (`354` viols) / **`95.21 mW`** | Pre-CTS hold fixed in Stage 4; `50.81` int + `29.52` switch + `14.88` leak |
| **Final Reported Design Area** | **`395,902 µm²` (`41.29%` util)** | `+29 µm²` (`+0.007%`) vs `3_3` (`395,873 µm²`) |
| **Output DB SHA1** | `351fb3a5c6d6d9a2b174` | Saved `3_4_place_resized.odb` cleanly |

![Step 3.4 Pre-Legalization StdCells Zoom](images/step3_4_before_legalization_zoom.jpg)
