# Chapter 5.2: Detailed Routing & Foundry DRC Closure (`5_2_route.odb`)

**Created:** `2026-12-06 10:33 IST`  
**ORFS Script:** [`detail_route.tcl`](../../orfs_config/flow_scripts/detail_route.tcl)  
**Engine:** OpenROAD `TritonRoute` (`DRT`) + `AntennaChecker`

---

## 1. Brief Explanation

In Step `5_1_grt`, `FastRoute` reserved 3D highway corridors (`route.guide`) across `metal2`–`metal10` with **`0 / 0 / 0` overflow** and **`28.73%` overall track usage**. Now **Step `5_2_route` (`detail_route.tcl`)** hands the entire chip to **`TritonRoute` (`DRT`)** to lay down the actual physical metal wire tracks and vias (`via1`–`via9`) for all **`150,900+` nets**:

1. **Follows `route.guide`:** Keeps each net inside its assigned GCell corridor while choosing exact legal track coordinates (`0.19 µm` `M2`, `0.14 µm` `M3`, `0.28 µm` `M4–M6`, etc.).
2. **Handles Half-Grid FakeRAM Pins (`[WARNING DRT-0418]`):** Remember those `848` off-track SRAM pin warnings on our `fakeram45` macros (`1.47 µm` pitch = `10.5 × 0.14 µm`)? `TritonRoute` builds short local planar access stubs & off-track via landings cleanly without creating shorts.
3. **Iterative Rip-Up & DRC Cleanup:** Runs multiple passes (Iteration `0`, `1`, `2`, ...) counting every physical Design Rule Violation (**Shorts**, **Min Spacing**, **Min Area / Step**, **End-of-Line Spacing**, **Via Enclosure / Cut Spacing**) until **Violations = `0`**!
   * Every 5 iterations (`-drc_report_iter_step 5`), writes [`5_route_drc.rpt`](artifacts/5_route_drc.rpt) so you can inspect any stubborn DRC hotspots even mid-run.
4. **Post-DRT Antenna Check & Verification:** Runs `check_antennas -report_file drt_antennas.log`, asserts `design_is_routed` (fails immediately if *any* net stays unrouted/open), reports area, and writes **`5_2_route.odb`**.
   * *(Note: `detail_route.tcl` deliberately skips final timing/power reporting here because true 3D metal RC extraction `.spef` happens next in Stage 6 `finish`!)*

> **Analogy:** Step `5_1_grt` planned which neighborhood streets and bridges every utility cable would take; Step `5_2_route` sends out the actual robotic trench-diggers to lay every copper wire and vertical staircase (`via1`–`via9`) millimeter-by-millimeter until zero wires cross, touch, or break foundry spacing rules (**`0` DRC violations**)!

---

## 2. Key Commands Inside `detail_route.tcl`

| Line(s) | Tcl / OpenROAD Command | What It Does |
| :---: | :--- | :--- |
| `3–8` | `load_design 5_1_grt.odb 5_1_grt.sdc` + `grt::have_routes` | Loads 3D GRT DB & confirms `route.guide` exists |
| `16` | `set_propagated_clock [all_clocks]` | Preserves real CTS + GRT clock tree delays |
| `44–54` | `detailed_route -output_drc 5_route_drc.rpt -output_maze maze.log -drc_report_iter_step 5 -verbose 1` | Runs `TritonRoute` physical metal + via synthesis & DRC cleanup |
| `56–75` | Post-DRT `repair_antennas` / `check_antennas -> drt_antennas.log` | Verifies zero antenna failures after real polygons are drawn |
| `77–86` | `design_is_routed`, `report_design_area`, `orfs_write_db 5_2_route.odb` | Verifies 100% routed connectivity & saves detailed-routed DB |

---

## 3. What to Watch While `5_2_route.odb` Runs Live (`NUM_CORES=4`)

* **`Init` $\rightarrow$ `Start routing` $\rightarrow$ `Iteration 0`, `1`, `2`...:** Watch `number of violations = ...` drop steeply every iteration!
* **Important VM Rule:** Detailed routing is the heaviest compute step in the entire ORFS flow (`155k+` cells, `~1.1M+` vias). Keep **`NUM_CORES=4`** (never let it grab all 7 cores!) and keep `openroad -gui` / browsers closed so Ubuntu stays responsive and avoids kernel starvation.

---

## 4. Actual Run Results (`2026-12-06 13:13 IST` — CLOSED WITH `0` DRCs ✅)

> **Status:** `5_2_route.odb` **COMPLETE** in **`1:33:05.98` (`5,585 s`)**, Peak RAM **`4,479 MB`** (`4,586,904 KB`), **`0` DRC violations**, **`0` antenna violations**, **`0` errors**, SHA1 `c0fac9cccd570430a187` (`NUM_CORES=4`, `292%` CPU).  
> **Artifacts Archived:** [`5_2_route.json`](artifacts/5_2_route.json) | [`5_2_route.log`](artifacts/5_2_route.log) | [`5_route_drc.rpt`](artifacts/5_route_drc.rpt) (`0 B`) | [`5_route_drc.rpt-5.rpt`](artifacts/5_route_drc.rpt-5.rpt) | [`drt_antennas.log`](artifacts/drt_antennas.log) (`0 B`)

1. **Initialization & Track Assignment (`5_2_route.log`):**
   * **Pin Access (`05:59`, `1,453.78 MB` peak)** + **Track Assignment (`02:06`, `3,656.74 MB` peak):** Assigned `490,319` vertical + `731,326` horizontal wires across `7` `frboxes`.
2. **Iterative Detailed Routing Convergence (`151,427` Signal Nets, `6` Iterations Total):**

| Iteration | Elapsed Time | DRC Violations Remaining | Total Wirelength (`µm`) | Total Vias |
| :---: | :---: | :---: | :---: | :---: |
| **`0` (`0th opt`)** | `22:28` | `38,872` | `3,983,415` | `1,052,334` |
| **`1` (`1st opt`)** | `30:14` | `13,035` | `3,968,253` | `1,041,955` |
| **`2` (`2nd opt`)** | `20:27` | `11,625` | `3,964,879` | `1,038,408` |
| **`3` (`3rd opt`)** | `08:13` | `404` | `3,966,037` | `1,050,419` |
| **`4` (`4th opt`)** | `00:34` | `50` | `3,966,024` | `1,050,557` |
| **`5` (`guides tiles`)** | `00:15` | `8` *(see `5_route_drc.rpt-5.rpt`)* | `3,966,032` | `1,050,573` |
| **`6` (`guides tiles`)** | **`00:00` (`< 1 s`)** | **`0` ✅** | **`3,966,031` (`3.97 m`)** | **`1,050,577`** |

3. **Final Per-Layer Wirelength & Via Breakdown (`100%` Routed, `0 µm` on `M1`):**
   * **Wirelength (`3,966,031 µm` = `3.97 m`):** `M1 = 0`, `M2 = 881,107`, `M3 = 1,230,438`, `M4 = 678,645`, `M5 = 644,648`, `M6 = 388,916`, `M7 = 96,357`, `M8 = 26,638`, `M9 = 18,560`, `M10 = 716 µm`.
   * **Single-Cut Vias (`1,050,577` total):** `M1→2: 472,485` | `M2→3: 463,757` | `M3→4: 67,471` | `M4→5: 30,937` | `M5→6: 12,702` | `M6→7: 2,276` | `M7→8: 640` | `M8→9: 297` | `M9→10: 12`.
4. **Antennas & Area:** **`0` net violations**, **`0` pin violations** (`0` diodes), **`Design area = 405,596 µm²` (`42%` util)**, `5_route_drc.rpt` = `0 B` (`0` violations).

---

## 5. Visual GUI Inspection (`5_2_route.odb`)

* **[Full-Die Metal Routing Stack (`M2–M10`)](images/step5_2_metal_layers_die.jpg):** Shows all `3.97 m` of routed physical signal & clock copper — horizontal pink `metal5` highways bridging the left I/O pins into the core, cyan `metal6` & purple `metal8` vertical trunks between top and bottom SRAM banks, and dense green/red `M3`/`M2` local cell interconnect.
* **[Physical Copper Clock Tree (`Nets -> Clock`)](images/step5_2_clock_metal_routes.jpg):** Isolates the actual routed `metal4–metal10` clock trunks (`clk_i` entering top-left, symmetrical core branches, `gen_prefetcher` cluster, and all `20` SRAM clock pins).
* **[Full-Die Routed Overview w/ StdCells & PDN](images/step5_2_full_die_routed.jpg):** Confirms clean physical containment inside the `1000 × 1000 µm` die over the `M1/M4/M7` PDN grid with `0` DRC markers. *(Plus video zoom to `200 nm` scale verified individual `metal3`/`metal5` stdcell & off-grid SRAM pin hookups cleanly wired.)*
