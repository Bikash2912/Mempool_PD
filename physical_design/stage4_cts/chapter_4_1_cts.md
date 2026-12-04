# Chapter 4.1: Clock Tree Synthesis & Post-CTS Timing Closure (`4_1_cts.odb`)

**Created:** `2026-12-03 21:33 IST`  
**ORFS Script:** [cts.tcl](../../orfs_config/flow_scripts/cts.tcl)  
**Engine:** OpenROAD `TritonCTS` (H-Tree / Sink-Clustered Clock Builder) + `OpenDP` Legalizer + `Resizer` (`repair_timing`)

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

## 5. Actual Run Results

### Live Snapshot (In Progress — Captured `2026-12-04 12:02 IST`)

> **Status:** `clock_tree_synthesis` + Pass 1 `detailed_placement` **finished cleanly (`0` failures)**; `repair_timing` (`-setup_margin 0 -hold_margin 0 -repair_tns 100 -verbose`) is currently running past Iteration `110*`. Final summary metrics will be added once `4_1_cts.odb` completes.

1. **`TritonCTS` Clock Tree Build (`24.49 s`):**
   * **Buffer Used:** `CLKBUF_X3` (root, sink, & characterization; 1 buffer type)
   * **Clock Nets Built (`CTS-0008`):** **`70` clock nets** across root + macro + gated I-cache domains (`20` macro blockages honored):
     * **`clk_i` (22 SRAM macro sinks):** `7` leaf buffers, `10` clock buffers created, path depth `3–3`, max H-tree level `1`, `1,602.24 µm` avg sink wirelength, `5` dummy loads.
     * **`clk_i_regs` (12,373 register sinks $\rightarrow$ 13,918 w/ dummies):** Clustered (size `16`, max diameter `106 µm`) into **`1,965` leaf buffers**, **`2,372` clock buffers created**, `8`-level H-tree (**path depth `6–7`**), `718.02 µm` avg sink wirelength, **`1,545` dummy loads**.
     * **I-Cache Clock-Gated Sub-Trees (`g_sets_{0,1}`):** `2` macro `CG...clk_i` trees (`32` sinks each, `8` leaf bufs, `11` bufs each, depth `3`), `2` reg `CG...clk_i_regs` trees (`32` sinks each, `5` bufs each, depth `2`), and `64` `CG_CELL_WORD_ITER_*__CG_Inst.clk_o` trees (`23` sinks each, `3` bufs each, depth `2`, `~32–55 µm` avg sink wirelength).
   * **Long Clock Wires & Latency Balancing:** `repair_clock_nets` inserted **`3` buffers** on `2` long wires (`RSZ-0047/0048`); latency balancing on `clk_i` inserted **`48` delay buffers** (`CTS-0033..0037`).
2. **Pass 1 Legalization (`detailed_placement`, `3.20 s`):**
   * **Cells Legalized (`OpenDP`):** **`142,447`** (`+4,307` movable cells vs `3_5` `138,140`) with **`100.00%` diamond-move success (`0` failures)**.
   * **Area & Utilization:** Core `958,861.64 µm²` | Instances **`400,705.33 µm²`** (`+4,803 µm²` vs `3_5`) | Utilization **`41.8%`** (up from `41.29%`).
   * **Displacement & HPWL:** Avg **`0.0 µm`**, Max **`29.1 µm`** (`6,026.2 µm` total) | HPWL `3,299,679.7` $\rightarrow$ **`3,331,000.2 µm`** (`+1%`).
3. **Post-CTS `repair_timing` (Timed Out / Cancelled at `Iter 1750*` -> Root Cause Diagnosed via `SKIP_CTS_REPAIR_TIMING=1`):**
   * Switching to **real propagated clock arrival times** exposed **`7,903` setup-violating endpoints** (`WNS = -0.938 ns`, `EnTNS = -3749.4 ns` on `i_snitch.sb_q_reg_21_/D`). After running `1,750*` iters (~1+ hr) down to `-0.387 ns` (still `7,903` endpoints, creeping `12 ps / 200 iters`), we aborted and ran a `404 s` diagnostic snapshot (`SKIP_CTS_REPAIR_TIMING=1`, SHA1 `1d9c85b27a41a54b0485`, Peak RAM `1,311 MB`).
   * **Smoking Gun Found in [4_cts_final.rpt](artifacts/4_cts_final.rpt) (`4_1_cts.json`):**
     * **Diagnostic Pre-Repair Baseline:** Setup WNS `-0.94 ns` (`-3749.36 ns` TNS, `7,903` viols), Hold WNS `-0.63 ns` (`-1959.12 ns` TNS, `4,895` viols), Clock Skew `1.31 ns` setup / `1.15 ns` hold, Total Power `105.15 mW` (`Clock = 9.94 mW`), `150,413` insts, `41.79%` util, **`period_min = 3.87 ns` (`258.51 MHz`)**.
     * **Single Culprit (`16` Unbuffered `256`-Fanout Clock Gates):** `max_slew` (`16`, `0.87–0.91 ns`), `max_fanout` (`16`, `256` vs `16`), and `max_cap` (`16`, `414–435 fF` vs `60.58 fF`) are ALL the exact same 16 `gen_prefetcher_{0..3}...gen_array_{0..3}__gen_latch_i_clk_gate.U2/ZN` (`AND2_X1`) nets! Sitting behind `i_clk_inv` (`INV_X1`, cloned by `repair_clock_inverters`), `TritonCTS` stopped at the inverter and skipped all 16 nets — adding **`+1.13 ns`** (`0.82` cell + `0.31` wire) on the worst setup path (`data_reg_1__245_/G -> sb_q_reg_21_/D`) and **`+0.60 ns`** on the worst hold path (`data_reg_3__36_/G`). Next: buffer those 16 nets cleanly and re-run Stage 4 **with `repair_timing` enabled**.
