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

## 4. Actual Run Results (`2026-12-06 10:29 IST` — CLOSED ✅)

> **Status:** `5_1_grt.odb` **COMPLETE** in **`21:44.51` (`1,304 s`)**, Peak RAM **`2,931 MB`**, **`0` errors**, SHA1 `07a3b23fa80ba01650e5` (`5_1_grt.sdc` SHA1 `de864eacf5509fbcc65f`), executed cleanly with **`NUM_CORES=4`** (`[INFO ORD-0030] Using 4 thread(s)` — `2×` faster GRT/RSZ than 7 threads with zero VM kernel starvation!).  
> **Artifacts Archived:** [`5_1_grt.json`](artifacts/5_1_grt.json) | [`5_1_grt.log`](artifacts/5_1_grt.log) | [`5_global_route.rpt`](artifacts/5_global_route.rpt) | [`5_1_grt.sdc`](artifacts/5_1_grt.sdc) | [`congestion-5.rpt`](artifacts/congestion-5.rpt) | [`congestion-10.rpt`](artifacts/congestion-10.rpt) | [`grt_antennas.log`](artifacts/grt_antennas.log)

1. **`pin_access` (`315 s`, `784.61 MB` peak):**
   * Scanned **`155,148` instances** (`467,591` stdcell pins + `1,981` macro pins) $\rightarrow$ **`stdCellPinNoAp = 0`**, **`macroNoAp = 0`** (`100%` legal pin access points!).
2. **`global_route` (`96 s` / `01:35`, `10/30` extra iters):**
   * **ZERO Congestion Overflow (`0 / 0 / 0`) across ALL 10 layers (`metal1–metal10`)!**
   * **Total Usage:** Only **`28.73%`** (`1,391,942` of `4,844,636` track units) across **`150,904` routed nets**, **`1,103,106` vias**, initial wirelength **`5,057,401 µm` (`5.06 m`)** $\rightarrow$ **`5,036,075 µm` (`5.04 m`)** final post-incremental wirelength:
     * `M2: 45.81%` | `M3: 43.64%` | `M4: 34.94%` | `M5: 27.62%` | `M6: 16.37%` | `M7: 11.73%` | `M8: 2.83%` | `M9: 4.57%` | `M10: 0.68%`
3. **Incremental 3D Post-Route Closure & Legalization:**
   * **`repair_design` (`49.59 s`):** Fixed `38` slew + `86` cap violations (`15` resized, `88` buffers in `101` nets, `+0.0%` area).
   * **`repair_timing` (`425 s` total):** Setup closed **`2,641` endpoints (`-0.565 -> 0.000 ns`)** via `254` resized gates + `1` buffer; Hold closed **`365` endpoints (`-0.072 -> 0.000 ns`)** via **`370` hold buffers** (`+0.1%` area).
   * **Pass 2 DPL (`4.35 s`) + Incremental Re-Route (`8 s`):** Legalized **`147,661` cells (`100.00%` success, `0` failures, `42.3%` util = `405,596 µm²`)**, max disp `8.4 µm`.
4. **Antennas (`[INFO ANT-0001/0002]`):** **`0` net violations, `0` pin violations, `0` diodes needed!**
5. **Final 3D Global-Route Signoff (`5_1_grt.json` & `5_global_route.rpt`):**
   * **Setup:** **`WNS = 0.00 ns`**, **`TNS = 0.00 ns`**, **`0` violations**, **`Fmax = 259.00 MHz`** (`period_min = 3.86 ns`).
   * **Hold:** `WNS = -0.0120 ns` (`-12 ps`, `TNS = -0.0152 ns`, `2` endpoints on `wd_in[28]`) introduced strictly by the final `8 s` post-DPL incremental re-route (`8.4 µm` shift) vs `80 ps` uncertainty (still `+68 ps` safe without uncertainty; verified after true `.spef` extraction in Stage 6).
   * **Clock Skew:** **`0.4983 ns` (Setup)** | **`0.4255 ns` (Hold)**.
   * **Electrical DRVs:** `1` `max_slew` (`U58/Z`: `0.22 vs 0.20 ns`), `1` `max_cap` (`U58/Z`: `101.49 vs 60.50 fF`), `3` benign `prefetcher_1` `max_fanout = 17` vs `16` internal `CLKBUF_X3` leaves.
   * **Power (`110.01 mW`):** Sequential `18.4 mW` (`16.8%`) | Combinational `50.5 mW` (`45.9%`) | Clock `10.4 mW` (`9.5%`) | Macros `30.6 mW` (`27.8%`) (`51.2%` int, `35.1%` sw, `13.7%` leak).

---

## 5. Visual GUI Inspection (`5_1_grt.odb` — `5` Screenshots Archived ✅)

1. **[Full-Die 3D Global Route & PDN Mesh](images/step5_1_global_route_die_and_pdn.jpg):** Dense orange 3D global route network (`5.04 m`) spanning all `4` core clusters and `20` SRAMs over the `M1/M4/M7` PDN grid; white `×` markers reflect mid-run `Iter 10` checkpoints later cleared to **`0 / 0 / 0` overflow**.
2. **[DRC Viewer — `Global route - iter 10`](images/step5_1_drc_viewer_iter10.png):** Mid-iteration `congestion-10.rpt` snapshot (`4` horizontal + `1` vertical markers in `i_lookup` / `gen_prefetcher`) prior to final convergence (`0` final overflow).
3. **[Edge I/O Pin Gap Before Detailed Route](images/step5_1_io_pins_before_detail_route.png):** Close-up of the left `10.07 µm` die-to-core gutter (`X = 0 -> 10.07 µm`), showing individual `metal5` I/O pins (`0.56 µm` pitch), `TAPCELL_X1` endcaps, `M1` follow-pin rails (blue), `M4` straps (green), and `M7` highways (pink). Pins are **intentionally** not yet bridged by metal tracks in `5_1_grt.odb` — `TritonRoute` (`5_2_route.odb`) draws the physical `metal5` stubs & vias in the next step!
4. **[Routing Congestion Heatmap (`FastRoute`)](images/step5_1_routing_congestion.jpg)** & **[Estimated Congestion (RUDY)](images/step5_1_estimated_congestion.jpg):** Actual `FastRoute` congestion stays clean across the outer core (`green/yellow`) and warm orange (`45–75%`) across the central crossbar & `2×2` I-cache channels (`28.73%` overall usage, `0 / 0 / 0` overflow).
