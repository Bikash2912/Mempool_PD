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

## 4. Actual Run Results

* **Status:** **Ready to Launch (`2026-12-06 10:33 IST`)** — command:
  ```bash
  make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk NUM_CORES=4 results/nangate45/mempool_tile/hier/5_2_route.odb
  ```
