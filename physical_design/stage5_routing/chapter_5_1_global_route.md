# Chapter 5.1: Global Routing, 3D Post-Route Closure & Antenna Repair (`5_1_grt.odb`)

**Created:** `2026-12-06 09:24 IST`  
**ORFS Scripts:** [`global_route.tcl`](../../orfs_config/flow_scripts/global_route.tcl) + [`fastroute.tcl`](../../orfs_config/flow_scripts/fastroute.tcl)  
**Engine:** OpenROAD `FastRoute` (`GRT`) + `PinAccess` + `Resizer` (`repair_design`, `repair_timing`, `recover_power`) + `AntennaChecker`

---

## 1. Brief Explanation

Up through Stage 4 (`4_cts.odb`), all `150,950` nets — including your balanced `CLKBUF_X3` clock tree — are still **point-to-point logical connections** modeled with estimated Steiner wires. **Step 5.1 (`global_route.tcl`)** converts the entire `1000 × 1000 µm` chip into a **3D routed grid** (`metal2`–`metal10`) before detailed polygon drawing begins in Step `5_2_route`.

What `global_route.tcl` executes sequentially:
1. **`pin_access`:** Computes exact legal pin-entry points for all `155,128` stdcells and `20` SRAMs (avoiding `M1`/`M2` neighbor blockages and half-grid FakeRAM offsets).
2. **`global_route` (`FastRoute`):** Routes every net along 3D GCell corridors using our [`fastroute.tcl`](../../orfs_config/flow_scripts/fastroute.tcl) rules:
   * Signals on **`metal2`–`metal10`** (`50%` capacity reserve on `M2–M3`, `25%` on `M4–M10`).
   * Clocks strictly on **`metal4`–`metal10`** (never thin/resistive `M2–M3`).
3. **`estimate_parasitics -global_routing`:** Switches OpenSTA from 2D Steiner approximations to **true 3D congested global-route R/C**, exposing any real detour slowdowns.
4. **Incremental Design & Timing Closure (`repair_design_helper` + `repair_timing_helper`):** Fixes any new slew/cap/setup/hold violations caused by 3D routing detours, re-legalizes moved cells with `detailed_placement`, and uses **`global_route -start_incremental / -end_incremental`** so only modified nets are re-routed!
5. **`recover_power_helper`:** Safely downsizes non-critical gates that have large positive slack to trim leakage and dynamic power without hurting `0.00 ns` setup timing.
6. **Antenna Check & Repair (`repair_antennas` / `check_antennas`):** Checks plasma charge ratios (`wire area / gate oxide area`) on long upper-metal wires and inserts **`ANTENNA` diodes** where needed.
7. **Outputs:** Writes **`route.guide`** (the exact 3D highway corridors handed to `TritonRoute`), **`5_1_grt.odb`**, and **`5_1_grt.sdc`**.

> **Analogy:** If Stage 5.2 Detailed Route is paving every exact street lane and curb (`via1`–`via9`), Stage 5.1 Global Route is the **3D traffic & highway planner** — checking bridge capacity, fixing slow highway exits (`repair_timing`), shrinking oversized trucks (`recover_power`), and installing surge arrestors (`repair_antennas`) *before* pouring a single drop of asphalt!

---

## 2. Key Commands & Parameters Inside `global_route.tcl`

| Sequence | Tcl / OpenROAD Command | Purpose |
| :---: | :--- | :--- |
| **1** | `load_design 4_cts.odb 4_cts.sdc` | Loads Stage 4 CTS closed DB & propagated clock constraints |
| **2** | `pin_access ...` | Analyzes stdcell & SRAM pin geometry access directions |
| **3** | `global_route -congestion_report_file ...` | 3D FastRoute across `M2–M10` (`M4–M10` clocks) |
| **4** | `estimate_parasitics -global_routing` | Computes 3D global-route wire R/C |
| **5** | `repair_design_helper` + `detailed_placement` + `global_route -end_incremental` | Fixes 3D slew/cap/fanout DRVs & increments modified nets |
| **6** | `repair_timing_helper` + `detailed_placement` + `global_route -end_incremental` | Re-closes Setup (`0.00 ns`) & Hold (`0.00 ns`) under 3D parasitics |
| **7** | `recover_power_helper` + `global_route -end_incremental` | Downsizes over-sized non-critical gates to reclaim power |
| **8** | `repair_antennas` + `check_antennas` | Inserts antenna diodes (`grt_antennas.log`) |
| **9** | `write_guides route.guide` + `orfs_write_db 5_1_grt.odb` | Saves 3D route guides + DB + updated `5_1_grt.sdc` |

---

## 3. What to Watch While `5_1_grt.odb` Runs Live

* **Layer Resource Table (`GRT-0101`..`0197`):** Shows track usage & overflow (`0` overflow desired!) per metal layer `metal2`–`metal10`. Look carefully at **`metal2`/`metal3`** (`0.5` adjustment) and **`metal4`–`metal6`** around the 2×2 I-cache channels.
* **Incremental `repair_timing` & `recover_power`:** Expect Setup/Hold repair to finish very fast (unlike initial CTS) because `4_1_cts.odb` entered already closed at `0.00 ns`. `recover_power` may shave several `mW` off `106.55 mW`!
* **Antenna Report (`grt_antennas.log`):** Shows how many nets exceeded Nangate45 antenna limits and how many diodes (`repair_antennas`) fixed them.

---

## 4. Actual Run Results

* **Status:** **Running / Pending (`2026-12-06 09:24 IST`)** — awaiting `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/5_1_grt.odb` completion & logs/reports.
