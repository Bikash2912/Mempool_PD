# Chapter 4.1: Clock Tree Synthesis & Post-CTS Timing Closure (`4_1_cts.odb`)

**Created:** `2026-12-03 21:33 IST` | **Completed:** `2026-12-04 19:55 IST`  
**ORFS Script:** [cts.tcl](../../orfs_config/flow_scripts/cts.tcl) + [extra_cts.tcl](../../orfs_config/extra_cts.tcl)  
**Engine:** OpenROAD `TritonCTS` (2-Phase Clock Builder) + `OpenDP` Legalizer + `Resizer` (`repair_timing`)

---

## 1. Brief Explanation

Up through Stage 3 (`3_place.odb`), **`clk_i` was still ONE giant unbuffered wire connecting `12,368` clock terminals** (`[WARNING GRT-0281]`), and OpenSTA simply *pretended* every flip-flop, latch, and SRAM received `clk_i` at the exact same fake `0.070 ns` ideal time! Meanwhile, **`351` pre-CTS hold violations (`-0.0353 ns` WNS)** stayed untouched waiting for the real clock tree.

**Stage 4 (`cts.tcl`)** builds the real physical clock distribution network from scratch:
1. Clones clock inverters near negative-edge/latch sinks (`repair_clock_inverters`).
2. Builds a balanced, low-skew buffer tree (`clock_tree_synthesis`) routed on **`metal4` and above** (`MIN_CLK_ROUTING_LAYER = metal4`) meeting our strict **`40 ps` (`0.0400 ns`) `-clock_path` slew cap**.
3. Legalizes all new clock buffers onto `1.40 µm` cell rows (`detailed_placement` Pass 1).
4. Switches STA from fake ideal clock latency to **real propagated clock arrival times** and runs **`repair_timing_helper`** to fix both **all ~351 hold violations** AND any new setup violations caused by clock skew!
5. Re-legalizes all hold/setup repair buffers (`detailed_placement` Pass 2 + `check_placement -verbose`), outputting `4_1_cts.odb` and an updated **`4_cts.sdc`**!

> **Analogy:** Until Stage 3, 12,368 runners waited for a starting gun assuming sound arrived everywhere in `70 ps` instantaneously. Stage 4 installs a synchronized PA speaker network (**clock tree**) so every runner hears the gun at nearly the exact same picosecond (**low clock skew**), then adjusts hurdle spacing (**hold/setup repair**) for the real speaker delays!

---

## 2. Files & Variables Involved

| Role | File / Variable | Value / Purpose in MemPool Tile |
| :--- | :--- | :--- |
| **Input DB & SDC** | `3_place.odb` + `3_place.sdc` | Legalized `3_5` placement (`146,106` insts, `0` overlaps) + `6.8 ns` constraints (`40 ps` clock slew) |
| **Script** | `/ORFS/flow/scripts/cts.tcl` | Orchestrates `repair_clock_inverters`, `TritonCTS`, 2x `detailed_placement`, & `repair_timing_helper` |
| **Platform Clock Rules** | `/ORFS/flow/platforms/nangate45/config.mk` | `MIN_CLK_ROUTING_LAYER = metal4` (`M4–M10` low-R layers); `CLKGATE_MAP_FILE = cells_clkgate.v` (`66` ICGs) |
| **CTS Tuning Knobs** | `CTS_BUF_DISTANCE`, `CTS_CLUSTER_SIZE`, `CTS_CLUSTER_DIAMETER`, `CTS_BUF_LIST` | Controls repeater spacing, sink cluster fanout/radius, and balanced clock buffers (`CLKBUF_*`) |
| **Outputs** | `results/.../hier/4_1_cts.odb` + `4_cts.sdc` | Balanced physical clock tree, hold/setup closed, propagated-clock SDC *(or `4_1_error.odb` if DPL fails)* |

---

## 3. Line-by-Line Script Breakdown (`cts.tcl`)

| Line(s) | Tcl Code | Senior PD Explanation |
| :---: | :--- | :--- |
| **1–6** | `utl::set_metrics_stage "cts__{}"` <br> `source load.tcl` / `lec_check.tcl` <br> `load_design 3_place.odb 3_place.sdc` | Loads our Stage 3 handoff DB + SDC and optionally enables Logic Equivalence Checking (`lec_check.tcl`) around Resizer changes. |
| **10** | `repair_clock_inverters` | **Vital for MemPool:** Our I-cache uses **`5,650` latches** (`DLH_X1`/`DLL_X1` negative-level clocked!) + **`66` `CLKGATE_*` cells**. Cloning clock inverters right next to inverted-clock loads prevents `TritonCTS` from buffering behind an asymmetrical inverter root! |
| **19–33** | `set cts_args [list -sink_clustering_enable -repair_clock_nets]` <br> `append_env_var ... CTS_BUF_DISTANCE / CLUSTER_SIZE / CLUSTER_DIAMETER / BUF_LIST / LIB_NAME` | Configures **`TritonCTS`**: enables geometric clustering of our `12,368` clock sinks (`-sink_clustering_enable`), inserts repeaters along long trunks (`CTS_BUF_DISTANCE`), picks balanced rise/fall clock buffers (`CTS_BUF_LIST`), and repairs residual high-cap clock nets (`-repair_clock_nets`). |
| **35** | `set_dont_use $::env(DONT_USE_CELLS)` | Keeps `TAPCELL_X1`, `FILLCELL_X1`, `AOI211_X1`, `OAI211_X1` out of clock/hold repair transforms. |
| **37** | `log_cmd clock_tree_synthesis {*}$cts_args` | **Core CTS Engine (`TritonCTS`):** Traces `clk_i` through all `66` ICGs (`CLKGATE_*`), `12,339` `DFF*`, `5,650` latches, and `20` SRAM clock pins; builds a balanced H-tree / buffer tree and automatically enables **propagated clock mode**! |
| **39–44** | `estimate_parasitics -placement` <br> `if { $::env(DETAILED_METRICS) } { report_metrics 4 "cts pre-repair-timing" }` | Extracts wire RCs for the new clock tree + logs raw post-CTS timing *before* hold/setup repair (if `DETAILED_METRICS` is set). |
| **46–56** | `set_placement_padding ...` <br> `detailed_placement {*}$dpl_args` | **Legalization Pass 1 (`OpenDP`):** All newly added `CLKBUF_*` cells and cloned inverters sit roughly near their cluster centroids with minor overlaps; Pass 1 snaps every clock buffer cleanly onto `0.19 × 1.40 µm` rows *(writes `4_1_error.odb` on failure)*. |
| **58–62** | `estimate_parasitics -placement` <br> `if { $::env(CTS_SNAPSHOTS) } { save_progress 4_1_pre_repair_hold_setup }` | Refreshes wire RCs after clock-buffer legalization and optionally saves a debug snapshot right before timing surgery. |
| **64–82** | `if { !$::env(SKIP_CTS_REPAIR_TIMING) } { ... repair_timing_helper ... detailed_placement ... check_placement -verbose }` | **Post-CTS Setup & Hold Closure + Legalization Pass 2:** <br>• Runs `repair_timing_helper` with **real propagated clock arrival times** — inserting small delay buffers on fast paths (`clk_en_reg -> U2`, `i_refill -> fakeram45_64x64`, etc.) to **eliminate our ~351 pre-CTS hold violations** while protecting Setup (`>= 0.00 ns`)! <br>• Re-legalizes all newly inserted hold/setup buffers (`detailed_placement`) and runs `check_placement -verbose` (`0` violations gate!). |
| **84–89** | `report_metrics 4 "cts final"` <br> `orfs_write_db .../4_1_cts.odb` <br> `orfs_write_sdc .../4_cts.sdc` | Prints full post-CTS **clock skew, insertion delay, Setup/Hold WNS/TNS, Fmax, Power, and Area**, then writes `4_1_cts.odb` and **`4_cts.sdc`** (now containing propagated clock definitions for Stage 5 Routing). |

---

## 4. Interview Preparation Deep Dive

1. **Q: Why does Stage 4 wait until *now* (instead of Stage 3.4) to fix hold violations (`-0.0353 ns`), and why might clock skew make hold BOTH better and worse?**
   * **A:** Hold timing checks whether a fast launch signal beats the *same* clock edge to the capture flop (`T_launch + T_cq + T_comb >= T_capture + T_hold + Uncertainty`). Until CTS builds the real clock tree, `T_launch` and `T_capture` are assumed identical (`0` skew), so adding hold buffers in Stage 3.4 is pure guesswork. Once `TritonCTS` builds the tree, if the capture flop gets the clock `30 ps` *later* than launch (`+30 ps` positive skew), hold slack gets `30 ps` tighter (needs a delay buffer!); if capture gets clock *earlier*, hold eases while setup tightens!
2. **Q: Why does NanGate45 restrict clock routing to `MIN_CLK_ROUTING_LAYER = metal4` (`M4–M10`) instead of `M2–M3`?**
   * **A:** Compare unit resistance from our Stage 2.1 `setRC.tcl` table: `metal2`/`metal3` are `3.57e-3 kΩ/µm`, whereas **`metal4–metal6` drop resistance by `2.4×` (`1.50e-3 kΩ/µm`)** and **`metal7–metal8` drop it by `19×` (`1.88e-4 kΩ/µm`)**! Lower `R` on wide `M4+` tracks keeps clock insertion latency small, slew sharp (`<= 40 ps`), and On-Chip Variation (OCV) skew minimal, while leaving `M2–M3` unobstructed for dense local signal routing.
3. **Q: Why does `cts.tcl` run `detailed_placement` TWICE?**
   * **A:** Pass 1 legalizes the newly inserted **`CLKBUF_*` clock tree buffers & cloned clock inverters** *before* `repair_timing_helper` runs so STA sees true buffer positions. Pass 2 legalizes all newly inserted **hold/setup repair buffers** *after* `repair_timing_helper` finishes so `4_1_cts.odb` enters Stage 5 Routing with **0 overlaps**.
4. **Q: Why does MemPool have `66` `CLKGATE` cells and `5,650` negative-level latches (`DLL_X1`/`DLH_X1`), and how does `TritonCTS` handle them?**
   * **A:** Integrated Clock Gating (`ICG`) cells stop clock toggling inside idle I-cache arrays/blocks to slash dynamic power (`53.4%` of our `95.2 mW`!). `TritonCTS` traces *through* `CLKGATE` non-stop pins to balance downstream latch/flop leaf sinks while keeping ICG enable timing checks (`gated clock` path group) clean.

---

## 5. Actual Run Results (`2026-12-04 19:55 IST` — CLOSED ✅)

> **Status:** Stage `4_1_cts.odb` **CLOSED cleanly with `0` setup violations, `0` hold violations, `0` slew/cap violations, and `100.00%` legal placement (`0` DPL violations)** in **`8:32.26` (`512 s`)**, Peak RAM **`1,308 MB`**, **`0` warnings / `0` errors**, SHA1 `d4d9f44b9f8d4f309faf`.  
> **Artifacts Archived:** [`4_1_cts.json`](artifacts/4_1_cts.json) | [`4_1_cts.log`](artifacts/4_1_cts.log) | [`4_cts.sdc`](artifacts/4_cts.sdc) | [`4_cts_final.rpt`](artifacts/4_cts_final.rpt)

### Why a Two-Phase Sub-Process Split Solved Everything

1. **Root Cause (`SKIP_CTS_REPAIR_TIMING=1` Diagnostic, `1d9c85b27a41a54b0485`):**
   * Primary `TritonCTS` stopped at the cloned `i_clk_inv` (`INV_X1`) cells feeding MemPool's **`16` L0 I-cache prefetcher latch clock gates** (`gen_prefetcher_{0..3}__i_snitch_icache_l0.gen_array_{0..3}__gen_latch_i_clk_gate.U2/ZN`), leaving each gate driving **`256` `DLH_X1` latches** unbuffered (`414–435 fF` cap, `0.87–0.91 ns` slew, `+1.13 ns` late arrival) and creating **`7,903` setup** (`-0.94 ns` WNS) + **`4,895` hold** (`-0.63 ns` WNS) violations.
2. **Workaround & Clean Two-Phase Architecture ([`cts.tcl`](../../orfs_config/flow_scripts/cts.tcl) + [`extra_cts.tcl`](../../orfs_config/extra_cts.tcl)):**
   * Calling `clock_tree_synthesis` twice in one OpenROAD session triggers `[ERROR CTS-0065]` (stale LUT state), and dummy loads on derived `gen_latch_clk_vld` trees trigger a `TritonCTS::placeDummyCell` segfault (`Signal 11`).
   * Solution: Run **Phase 1** (`CTS_PHASE1_ONLY=1`, primary `70` trees) $\rightarrow$ save `4_1_cts_phase1.odb` $\rightarrow$ launch **Phase 2** (`CTS_PHASE2=1` child process inside [`cts.tcl`](../../orfs_config/flow_scripts/cts.tcl)) sourcing [`extra_cts.tcl`](../../orfs_config/extra_cts.tcl) with `-dont_use_dummy_load`, then run full `repair_timing` + Pass 2 DPL + `write_db` + `flow.sh` JSON metrics capture.

### Final Closed Run Breakdown (`4_1_cts.log` & `4_cts_final.rpt`)

1. **Phase 1 — Primary `TritonCTS` (`70` Clock Nets, `CLKBUF_X3`):**
   * **`clk_i` (22 SRAM macros):** `7` leaf buffers, depth `3–3`, `1,602.24 µm` avg wirelength.
   * **`clk_i_regs` (`12,373` regs $\rightarrow$ `13,918` w/ dummies):** Clustered into `1,965` leaf buffers, `8`-level H-tree (depth `6–7`), `718.02 µm` avg wirelength, `1,545` dummy loads.
   * **`i_lookup` I-Cache Gated Trees (`68` nets):** `2` macro `CG...clk_i` (`32` sinks), `2` reg `CG...clk_i_regs` (`32` sinks), `64` `CG_CELL_WORD_ITER_*__CG_Inst.clk_o` (`23` sinks, depth `2`).
2. **Phase 2 — Secondary `TritonCTS` (`16` Derived `gen_latch_clk_vld` Nets in `23.39 s`):**
   * All **`16`** prefetcher latch trees (`gen_prefetcher_{0..3}...gen_array_{0..3}__gen_latch_clk_vld`, **`256` `DLH_X1` sinks each**) buffered cleanly in **`23.39 s`** total (`43–52` leaf `CLKBUF_X3` buffers per net, depth `3–3`, `88.88–138.61 µm` avg sink wirelength, `-dont_use_dummy_load`).
3. **Pass 1 Legalization (`detailed_placement`, `4.01 s`):**
   * **`143,258`** cells legalized (**`100.00%` Diamond Move Success**, `0` failures), utilization **`41.9%`** (`401,783.96 µm²`), max displacement `5.0 µm`, HPWL **`3,360,868.6 µm`** (`0%` delta).
4. **Post-CTS Timing Repair (`repair_timing -setup_margin 0 -hold_margin 0 -repair_tns 100`, `136 s`):**
   * **Setup Repair (`98.32 s`):** Started from ONLY **`522` violating endpoints** at **`WNS = -0.073 ns`** (`TNS = -15.3 ns`) — down from `7,903 / -0.94 ns`! Resized **`7` gates**, inserted **`0` setup buffers** (`+0.0%` area) $\rightarrow$ **`0` violations (`WNS = 0.000 ns`, `TNS = 0.000 ns`)**!
   * **Hold Repair (`37.66 s`):** Closed **`4,367` hold endpoints** from **`WNS = -0.231 ns`** (`TNS = -308.160 ns`) by inserting **`3,924` hold buffers** (`+0.8%` area) $\rightarrow$ **`0` violations (`WNS = 0.000 ns`, `TNS = 0.000 ns`)**!
5. **Pass 2 Final Legalization (`detailed_placement`, `2.81 s`) & Signoff Scorecard (`4_1_cts.json` / `4_cts_final.rpt`):**
   * **`147,182`** cells legalized (**`100.00%` success**, `0` failures), avg disp **`0.1 µm`**, max `31.6 µm`, legalized HPWL **`3,393,856.6 µm`** (`3.39 m`).
   * **Design Area:** **`404,918.50 µm²`** (`217,728 µm²` stdcell + `187,191 µm²` macro) = **`42.23%` total util** (`28.22%` stdcell), **`155,148` total instances** (`155,128` std + `20` SRAMs), `150,950` nets, `1,274` IOs.
   * **Timing (`clk_i` Target `6.80 ns` / `147.06 MHz`):**
     * **Setup:** **`WNS = 0.00 ns`**, **`TNS = 0.00 ns`**, **`0` violations** (`period_min = 3.84 ns`, **`Fmax = 260.715 MHz`** — `+113.7 MHz` headroom!).
     * **Hold:** **`WNS = +2.11e-6 ns` (`0.00 ns` in `.rpt`)**, **`TNS = 0.00 ns`**, **`0` violations**.
     * **Clock Skew:** **`0.4195 ns` (Setup)** | **`0.3625 ns` (Hold)** *(slashed from `1.31 ns`!)*.
   * **Electrical DRVs (`max_slew`, `max_cap`, `max_fanout`):**
     * **`0` `max_slew` violations** (`+0.0600 ns` min slack vs `0.1985 ns` limit).
     * **`0` `max_cap` violations** (`cts__timing__drv__max_cap = 0`).
     * **`3` `max_fanout` flags (`17` vs `16` SDC limit, `-1` slack):** All 3 are benign internal `CLKBUF_X3` leaf sub-buffers (`clkbuf_2_3__f_i_tile/.../gen_prefetcher_1__i_snitch_icache_l0.gen_array_{0,1,2}__gen_latch_clk_vld/Z`) driving `17` `DLH_X1` latches with **zero slew or capacitance violations**.
   * **Power (`106.55 mW` Total):** Sequential `18.3 mW` (`17.2%`) | Combinational `47.5 mW` (`44.6%`) | Clock Tree **`10.1 mW` (`9.4%`)** | SRAM Macros `30.6 mW` (`28.7%`) (`52.6%` internal, `33.2%` switching, `14.1%` leakage).

---

## 6. Visual GUI Inspection (`4_1_cts.odb` — `7` Screenshots Archived ✅)

1. **[Clock Tree Die Distribution](images/step4_1_clock_tree_die_flylines.jpg):** Orange trunk backbone & red leaf tree branches radiating from the top-left `clk_i` port (`X = 0`) to all `20` SRAMs, `4` Snitch core clusters, `i_lookup`, and the top-left `gen_prefetcher` latch cluster.
2. **[Clock Tree Viewer (`clk_i`)](images/step4_1_clock_tree_viewer.png):**
   * **Main Phase 1 H-Tree (`0.00 -> ~0.52 ns`):** Levels split cleanly (`0.08 -> 0.17 -> 0.24 -> 0.30 -> 0.38 ns`) into a razor-flat horizontal blue register band around `~0.50–0.53 ns`.
   * **Right SRAM Macro & ICG Branch (`~0.46 -> 0.70 ns`):** Grey clock-gating/inverter segments feeding the `22` SRAM macro sinks & `i_lookup` `CG_Inst` domains.
   * **Phase 2 Hanging Sub-Trees (`~0.53 -> 0.77 ns`):** The `4` distinct hanging blue sub-trees below `0.53 ns` (with grey `i_clk_inv`/`AND2_X1` clock-gate stems) are our `16` `gen_latch_clk_vld` latch clusters buffered by `extra_cts.tcl` (`-dont_use_dummy_load`), keeping overall setup skew bounded at **`0.4195 ns`**!
3. **[GUI Timing Report — Setup (`+1.696 ns` Slack)](images/step4_1_timing_report_setup.png):** Sorted ascending (`Slack ▾`) showing zero negative setup paths (tightest listed reg-to-reg path: `pc_q_reg_7_/Q`, `Depth 25`, `Fanout 108`, `Arrival 2.198 ns`, `Required 3.895 ns`, `+1.696 ns` slack; latch-borrowing endpoints hold `0.00 ns` in `4_cts_final.rpt`).
4. **[GUI Timing Report — Hold (`+0.098 ns` Slack)](images/step4_1_timing_report_hold.png):** Sorted ascending (`Slack ▾`) showing zero negative hold paths (tightest listed path: `init_count_q_reg_0_/QN`, `Depth 7`, `Arrival 0.739 ns`, `Required 0.641 ns`, `+0.098 ns` slack; `0` hold violations in `4_cts_final.rpt`).
5. **[Placement Density Heatmap](images/step4_1_placement_density.jpg):** Uniform cyan/light-green stdcell distribution (`42.23%` total util) even after inserting `CLKBUF_X3` trees and `3,924` hold buffers; wide open right-edge margin and unobstructed SRAM channels.
6. **[Power Density Heatmap](images/step4_1_power_density.jpg):** Warm spots track the active Snitch core + left I-cache cluster (`106.55 mW` total, `9.4%` clock).
7. **[Estimated Congestion Heatmap](images/step4_1_estimated_congestion.jpg):** Shows trial routing demand across the central crossbar and `2×2` I-cache channels prior to `FastRoute` (`5_1_grt`) track spreading in Stage 5.
