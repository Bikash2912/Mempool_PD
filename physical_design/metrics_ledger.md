# MemPool Tile — Master Numerical Metrics Ledger (Stages 1–6)

**Design:** `mempool_tile_wrap` (`nangate45`, `1000 × 1000 µm` Die, `6.8 ns` / `147 MHz` Clock)  
**Last Updated:** `2026-12-07 12:42 IST` *(FULL FLOW COMPLETE — Added Stage 6 `.spef` signoff, `PSM` IR drop & `6_final.gds` metrics!)*

> This single ledger preserves **every numerical measurement** captured across all ORFS stages so nothing gets lost between logs and chapter markdowns.

---

## 1. Stage-by-Stage Summary Comparison Table

| Step | DB / Artifact | Die / Core (`µm²`) | StdCells / Movable | Area (`µm²`) / Util | Setup WNS (`ns`) / Fmax | Hold WNS (`ns`) / Power | Runtime / Peak RAM |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Synth** | `1_synth.odb` | Logical netlist | `137,427` + `20` SRAMs | `392,938` / — | — | — | `91.08s + 14.97s` / `773 MB` |
| **2.1 FP Init** | `2_1_floorplan.odb` | `1,000,000` / `958,861.64` | `138,258` + `20` SRAMs | `393,380` / `41.0%` | **`0.000`** / `320.47 MHz` | `-0.0355` / `77.94 mW` | `51.23 s` / `721 MB` |
| **2.2 Macros** | `2_2_floorplan_macro.odb` | `958,861.64` core | `20` SRAMs (`10 µm` halo) | `393,380` / `41%` | — | — | Manual GUI / — |
| **2.3 Tapcell** | `2_3_floorplan_tapcell.odb` | `3,007` cut rows (`2,825,107` sites) | `1,398` endcaps + `1,932` taps | `395,494` / `41%` | — | — | `4.54 s` / `293 MB` |
| **2.4 PDN** | `2_4_floorplan_pdn.odb` | `M1`/`M4`/`M7` + `M5`/`M6` macro grids | `PSM-0040` VDD/VSS ok | `395,494` / `41%` | — | — | `13.89 s` / `448 MB` |
| **3.1 GP Skip-IO** | `3_1_place_gp_skip_io.odb` | `749,364.83` free core | `138,258` movable (`522` iters) | `395,494` / `41%` *(`30.255%` std)* | — | — | `121 s` / `640 MB` |
| **3.2 I/O Pins** | `3_2_place_iop.odb` | `left:50-950` (`900 µm` `M5`) | `1,272` pins / `1,607` slots | `395,494` / `41%` | — | — | `4.85 s` / `384 MB` |
| **3.3 GP w/ I/O** | `3_3_place_gp.odb` | `749,364.83` free (`1,412` iters) | `146,068` std + `20` SRAMs | **`395,873`** / `41.3%` | **`0.000`** / **`258.69 MHz`** | `-0.0355` / **`95.19 mW`** | **`622 s`** / **`1,751 MB`** |
| **3.4 Resize** | `3_4_place_resized.odb` | `153,447` nets checked | `146,086` std + `20` (`+18` bufs) | **`395,902`** / `41.3%` | **`0.000`** / **`258.69 MHz`** | `-0.0355` / **`95.21 mW`** | **`156 s`** / **`848 MB`** |
| **3.5 Detail Place** | `3_5_place_dp.odb` | `958,861.64` (`0` violations) | `138,140` legal (`0.9µm` avg) | **`395,902`** / `41.3%` | **`0.000`** / **`259.92 MHz`** | `-0.0353` / **`95.19 mW`** | **`178 s`** / **`1,147 MB`** |
| **4.1 CTS (2-Phase)** | `4_1_cts.odb` | `958,861.64` (`0` DPL viols) | `147,182` legal (`0.1µm` avg) | **`404,918`** / `42.2%` | **`0.000`** / **`260.715 MHz`** | **`0.000`** / **`106.55 mW`** | **`512 s`** / **`1,308 MB`** |
| **5.1 Global Route** | `5_1_grt.odb` | `28.73%` track usage (`0` overflow) | `147,661` legal (`+370` hold) | **`405,596`** / `42.3%` | **`0.000`** / **`259.00 MHz`** | `-0.012` (`2`) / **`110.01 mW`** | **`1,304 s`** / **`2,931 MB`** |
| **5.2 Detail Route** | `5_2_route.odb` | **`0` DRCs (`6` iters) / `0` antennas** | `3.97 m` wire / `1,050,577` vias | **`405,596`** / `42.3%` | *(SPEF STA in Stage 6)* | *(SPEF STA in Stage 6)* | **`5,585 s`** / **`4,479 MB`** |
| **5.3 FillCell** | `5_3_fillcell.odb` | `0` placement viols | `+202,085` `FILLCELL_X*` | **`405,596`** / `42%` | — | — | **`30 s`** / **`887 MB`** |
| **6. Final Finish** | `6_final.gds` (`193.4 MB`) | `0.70%` VDD / `0.58%` VSS drop | `357,712` total (`155.6k` std) | **`405,596`** / `42.3%` | `-0.026` / **`255.27 MHz`** | `-0.027` / **`109.69 mW`** | **`878 s`** (`9,616s` tot) / `2,890 MB` |

---

## 2. Detailed Stage Numerical Breakdown

### Stage 1 — Synthesis (`1_synth`)
* **Standard Cells:** `137,427` (`205,747 µm²`) | **Macros:** `20` (`187,191 µm²`)
* **Nets:** `142,812` | **Top-Level I/O Pins:** `1,272` | **Target Clock:** `6.8 ns` (`6800 ps`, `147 MHz`)

### Stage 2 — Floorplan (`2_1` $\rightarrow$ `2_4`, `1000 × 1000 µm`)
* **Die BBox:** `(0.000, 0.000)` to `(1000.000, 1000.000) µm` (`DBU = 2000`, `1 µm = 2000` DBU)
* **Core BBox:** `(10.070, 11.200)` to `(989.900, 989.800) µm` (`699` rows × `5,157` sites of `0.190 × 1.400 µm`)
* **Tie Cells (`2_1`):** `847` `LOGIC0_X1` + `6` `LOGIC1_X1` = **`853` tie cells** (`repair_timing: 3.57 s`, `0.000 ns` setup WNS)
* **SRAM Geometries (`2_2`):** `16×` `fakeram45_256x32` (`60.610 × 169.400 µm`) + `4×` `fakeram45_64x64` (`56.050 × 102.200 µm`), `10 µm` halo, `39.90 µm` pin channels, `20.14 µm` back-to-back channels, `94.43 µm` left I/O gutter
* **Row Cutting & Well Taps (`2_3`):** `699` rows (`3,604,743` sites) $\rightarrow$ `3,007` segments (`2,825,107` sites); `1,398` endcaps + `1,932` `TAPCELL_X1` (`+2,114 µm²` $\rightarrow$ `395,494 µm²`)
* **PDN Mesh (`2_4`):** `metal1` (`0.17 µm` followpins), `metal4` (`0.48 µm`, pitch `56.0`, offset `2`), `metal7` (`1.40 µm`, pitch `30.0`, offset `2`), `CORE_macro_grid_1` `metal5`/`metal6` (`0.93 µm`, pitch `10.0`, offset `2`); routing bounds `metal2..metal10` (`M2-M3` adjust `0.5`, `M4-M10` adjust `0.25`)

### Stage 3.1 — Global Placement Skip I/O (`3_1_place_gp_skip_io.odb`)
* **Density Settings:** Target **`0.4580`** (`LB 0.3100 + ADDON 0.20`, `-pad_left 0 -pad_right 0`)
* **Areas (`µm²`):** Core `958,861.638` | Fixed `209,496.812` | Free `749,364.826` | Real Movable `206,189.368` + Pin-Density Adjust `20,529.633` = **`226,719.001`** (`+0.00%`)
* **Counts:** `150,780` instances (`138,258` movable, `7,966` fixed, `4,556` dummy) | `143,643` nets | `453,878` pins
* **Nesterov Convergence:** `512 × 512` (`262,144`) bins (`1.914 × 1.911 µm`, ideal bin `3.580 µm²`) | **`522` iterations** | Iter 0 HPWL `1.582e6 µm` $\rightarrow$ Iter 10 `1.358e6 µm` (`-14.15%`) $\rightarrow$ Iter 390 `2.924e6 µm` (`Overflow 0.4240`) $\rightarrow$ **Final `Overflow 0.0993`**, **Final HPWL `2,818,713 µm` (`2.82 m`)**
* **GPL-1004..1009 Feasibility Guide:** Min feasible density `0.3100`; suggested `0.3362` (90% free), `0.3782` (80%), `0.6051` (50%)

### Stage 3.2 — I/O Pin Placement (`3_2_place_iop.odb`)
* **Window & Track Grid:** `left:50-950` (`900 µm` active) on `metal5` (`0.28 µm` track pitch, `2-track` = `0.56 µm` default spacing, `200` slots/section)
* **Slot Accounting:** `1,607` available slots | `1,272` pins placed (`1,228` w/ sink + `44` w/o sink) | `79.2%` slot occupancy (`335` spare slots)
* **Wirelength & Output:** **`I/O nets HPWL = 820,308.50 µm`** (`0.82 m`) | SHA1 `b7b36c153b9ecb3e672b`

### Stage 3.3 — Global Placement w/ I/O (`3_3_place_gp.odb`)
* **Pre-GP Port Buffering & Init:**
  * `RSZ-0026`: Removed `9,376` old buffers | `RSZ-0027/28`: Inserted `525` input + `624` output `BUF_X1` port buffers (`1,149` total)
  * Target density trajectory: **`0.4500`** (`LB 0.3000 + ADDON 0.20`, `pad=0`) $\rightarrow$ `0.4617` $\rightarrow$ **`0.4622`** | Flags: `-routability_driven -timing_driven -force_center_initial_place -min_phi_coef 0.95 -max_phi_coef 1.05`
  * Init Counts: `142,553` instances (`130,031` movable, `7,966` fixed, `4,556` dummy) | `135,416` nets | `438,696` pins
  * Init Areas (`µm²`): Real Movable `199,334.814` + Pin Adjust `20,662.682` = `219,997.496` | Fixed `209,496.812` | Init StdCell Util `29.358%`
  * `InitialPlace` CG (`20` iters): HPWL `8,184,572,741` $\rightarrow$ `4,253,003,011` DBU | Grid: `256 × 256` (`65,536` bins, `3.827 × 3.823 µm`, ideal bin `3.760 µm²`, avg inst `1.692 µm²`)
* **Timing-Driven `1/2` (`Iter 292`, `overflow 0.632`, `HPWL 5,918,817,444` DBU):**
  * Found `600` slew, `1,615` fanout, `423` cap, `14` long-wire violations; resized `379` cells, inserted `4,828` buffers (`+1.2%`), then Pass 2 removed `4,828` & inserted `9,125` buffers (`+1.1%`); area delta `+8,760.468 µm²` (`+3.98%`), `+9,125` gcells (`+7.02%`), worst slack **`-7e-11 s` (`-0.070 ns`)**
* **Routability Loop (`11` trial FastRoute iters, `1,020` GP iters):**
  * Weighted congestion: `1.1571` (`2,876` tiles = `2.35%`, overflow `215.44`) $\rightarrow$ minimum at **Iter 8: `1.1072`** (`2,225` tiles = `1.82%`, overflow `128.83`) $\rightarrow$ reverted cleanly after 3 non-improvements $\rightarrow$ **Final weighted congestion `1.0676` (`GPL-1005`)**, top-5% `< 1.0` (`0.9905`); `[WARNING GRT-0281] clk_i 12368 terminals` (normal pre-CTS)
* **Timing-Driven `2/2` (`Iter 1368`, `overflow 0.193`, `HPWL 6,446,386,108` DBU):**
  * Violations reduced to **`7` slew, `1` fanout, `412` cap, `66` long wires**; resized `2`, inserted `440` buffers in `441` nets, then Pass 2 removed `9,565` & inserted `8,091` buffers (`-1,034` gcells / `-0.74%`, **`-1,821.30 µm²` / `-0.76%` area saved!**); worst slack held **`-7e-11 s` (`-0.070 ns`)**
* **Final Convergence & Area (`GPL-1001..1014`):**
  * Converged at **`Iter 1412`** (`Overflow = 0.0995 < 0.10`), **Final HPWL = `3,213,394 µm` (`3.21 m`)**
  * GP Area Summary: Original `219,997.50` + Routability Inflation `9,688.57` (`+4.40%`) + Timing Delta `6,939.17` (`+3.15%`) = **`236,625.23 µm²`** (`+7.56%`); Min feasible density `0.3000`; suggested `0.3509` (90% free), `0.3947` (80%), `0.6315` (50%)
  * **Real Design Area (`report_design_area`):** **`395,873 µm²` (`41.29%` util / `27.04%` stdcell)** | `146,088` instances (`146,068` std + `20` macros) | `143,509` nets | **SHA1:** `2bf273385ce73abf343b` | **`622 s` (`10:22.90`, `RePlAce 567 s`, `estimate_parasitics 5 s`)**, **`1,751 MB` RAM**, **0 errors**
  * **Extracted `.json`/`.rpt` Timing & Power (`3_global_place.rpt`):** Setup WNS **`0.00 ns`** (`TNS = 0.00 ns`), **`Fmax = 258.69 MHz`** (`period_min = 3.87 ns`), Hold WNS **`-0.0355 ns`** (`TNS = -6.51 ns`), Total Power **`95.19 mW`** (`50.80` int, `29.52` switch, `14.88` leak)

### Stage 3.4 — Post-Placement Resizing & DRV Repair (`3_4_place_resized.odb`)
* **Runtime & Parasitics:** `estimate_parasitics -placement` `16 s` | `repair_design -verbose` `37.55 s` (`38 s` logged) across `153,447` nets | Total **`156 s` (`2:36.45`)**, **`848 MB` RAM**, **0 errors**, SHA1 `351fb3a5c6d6d9a2b174`
* **Violations Repaired (`RSZ-0034..39`):** Only **`1` slew** + **`18` capacitance** violations (`0` fanout, `0` long wires!) $\rightarrow$ resized **`1` instance**, inserted **`18` buffers** in `18` nets (`+0.0%` area)
* **Netlist Delta:** Instances `146,088 -> 146,106` (`+18`), Pins `463,546 -> 463,582` (`+36`), `143,527` nets, `0` floating nets/pins
* **Extracted `.json`/`.rpt` Timing, DRV & Power (`3_resizer.rpt`):** Setup WNS **`0.00 ns`** (`TNS = 0.00 ns`, `0` setup viols), **`Fmax = 258.69 MHz`** (`3.87 ns`), **`0` max_slew / `0` max_cap / `0` max_fanout violations**, Hold WNS **`-0.0355 ns`** (`TNS = -6.51 ns`, `354` pre-CTS hold viols), Total Power **`95.21 mW`** (`50.81` int, `29.52` switch, `14.88` leak), Design Area **`395,902 µm²`** (`41.29%` util)

### Stage 3.5 — Detailed Placement & Legalization (`3_5_place_dp.odb`)
* **Legalization (`detailed_placement`, `3.63 s` / `5 s`):** `138,140` single-height movable cells (`100.00%` Diamond Move Success, `0` failures, `0` wide cells, `11,546` fixed cells) | Total displacement `136,160 µm`, **Avg `0.9315 µm`**, Max `32.466 µm` | HPWL `3,214,635.4` $\rightarrow$ `3,321,343.5 µm` (`+3%`)
* **DPO (`improve_placement -max_displacement "5 1"`, `73 s`):** Seed `1`, limit `14000 2800` DBU units | Passes: Indep Set Matching `-0.13%` + Global Swaps `-1.45%` + Vertical Swaps `-0.19%` + Reordering `-0.10%` + Random Improver `-0.5969%` (`2,762,800` trials, `289,725` swaps, `998,205` moves) + Cell Flipping (`46,274` flips) `-0.87%` $\rightarrow$ **`HPWL 3,210,947.5 µm` (`-3.3%` total improvement!)**
* **`optimize_mirroring` & Legality (`FLW-0012`):** Mirrored `5,337` instances (`3,210,947.5 -> 3,210,299.5 µm`) | **`0` violations** (`wrong regions`, `row alignment`, `site alignment`, `adjacent overlaps`, `edge/padding`)
* **Extracted `.json`/`.rpt` Final Stage 3 Signoff (`3_detailed_place.rpt`):**
  * **Setup Timing:** **`WNS = 0.00 ns`, `TNS = 0.00 ns`, `0` setup violations**, **`Fmax = 259.92 MHz`** (`period_min = 3.85 ns`, critical path `data_req_q_reg_addr__29_` $\rightarrow$ `clk_en_reg` `DLL_X1` borrowing `1.21 ns` of `3.35 ns` max!)
  * **Hold Timing (Pre-CTS):** `WNS = -0.0353 ns`, `TNS = -6.44 ns`, `351` hold violations (`clk_en_reg -> U2` `-0.04 ns` & `i_refill -> fakeram45_64x64` `-0.03 ns` due to `80 ps` pre-CTS uncertainty)
  * **Electrical DRVs:** **`0` max_slew (`+0.060 ns` slack), `0` max_cap, `0` max_fanout (`<= 16`), `0` floating nets/pins**
  * **Power (`95.19 mW`):** Sequential `18.6 mW` (`19.6%`) | Combinational `45.9 mW` (`48.2%`) | Macro SRAMs `30.6 mW` (`32.2%`) | Clock `0.0228 mW` (`53.4%` int, `31.0%` switch, `15.6%` leak)
* **Handoff Summary:** `estimate_parasitics -placement` `15 s` | Real Area **`395,902 µm²`** (`41.29%` util / `27.05%` stdcell) | **`178 s` (`2:58.36`)**, **`1,147 MB` RAM**, **0 errors**, SHA1 `bffdb51a2116ac0771e1`

### Stage 4.1 — Clock Tree Synthesis & Post-CTS Closure (`4_1_cts.odb`)
* **Two-Phase CTS Build (`CLKBUF_X3`):**
  * **Phase 1 (`70` primary nets):** `clk_i` (`22` SRAM macros, `7` leaf bufs, depth `3–3`, `1,602.24 µm` avg WL), `clk_i_regs` (`12,373` regs $\rightarrow$ `13,918` w/ dummies, `1,965` leaf bufs, `2,372` clock bufs, depth `6–7`, `718.02 µm` avg WL), + `68` `i_lookup` ICG trees (`g_sets_{0,1}`).
  * **Phase 2 (`16` derived `gen_latch_clk_vld` nets via `extra_cts.tcl`, `23.39 s`):** Buffered all `16` `256`-latch prefetcher trees (`gen_prefetcher_{0..3}...gen_array_{0..3}__gen_latch_clk_vld`, `43–52` leaf `CLKBUF_X3` per net, depth `3–3`, `88.88–138.61 µm` avg WL, `-dont_use_dummy_load`).
* **Pass 1 Legalization (`4.01 s`):** `143,258` cells (`100.00%` success, `0` failures), `401,783.96 µm²` (`41.9%` util), HPWL `3,360,868.6 µm`.
* **Post-CTS `repair_timing` (`136 s` total):**
  * **Setup (`98.32 s`):** `522` endpoints (`WNS -0.073 -> 0.000 ns`, `TNS -15.3 -> 0.000 ns`), **`7` gates upsized**, **`0` setup buffers** (`+0.0%` area).
  * **Hold (`37.66 s`):** `4,367` endpoints (`WNS -0.231 -> 0.000 ns`, `TNS -308.160 -> 0.000 ns`), **`3,924` hold buffers** (`+0.8%` area).
* **Pass 2 Final Legalization (`2.81 s`):** `147,182` cells (`100.00%` success, `0` failures), avg disp `0.1 µm`, max `31.6 µm`, HPWL **`3,393,856.6 µm` (`3.39 m`)**.
* **Extracted `.json`/`.rpt` Final Stage 4.1 Signoff (`4_1_cts.json` & `4_cts_final.rpt`):**
  * **Timing (`clk_i` `6.80 ns`):** Setup **`WNS = 0.00 ns`**, **`TNS = 0.00 ns`** (`0` viols), **`Fmax = 260.715 MHz`** (`period_min = 3.84 ns`) | Hold **`WNS = +2.11e-6 ns` (`0.00 ns` in `.rpt`)**, **`TNS = 0.00 ns`** (`0` viols) | Skew **`0.4195 ns` setup / `0.3625 ns` hold**.
  * **Electrical DRVs:** **`0` `max_slew`** (`+0.0600 ns` slack), **`0` `max_cap`**, `3` benign `max_fanout = 17` vs `16` on `prefetcher_1` internal `CLKBUF_X3` leaf sub-buffers (`0` slew/cap viols).
  * **Area & Counts:** **`404,918.50 µm²`** (`217,728` stdcell + `187,191` macros), **`42.23%` util** (`28.22%` stdcell), **`155,148` instances** (`155,128` std + `20` macros), `150,950` nets, `1,274` IOs.
  * **Power (`106.55 mW`):** Sequential `18.3 mW` (`17.2%`) | Combinational `47.5 mW` (`44.6%`) | Clock **`10.1 mW` (`9.4%`)** | Macros `30.6 mW` (`28.7%`) (`52.6%` int, `33.2%` sw, `14.1%` leak).
  * **Execution:** **`8:32.26` (`512 s`)**, **`1,308 MB` RAM**, **`0` errors**, SHA1 `d4d9f44b9f8d4f309faf`.

### Stage 5.1 — Global Routing & 3D Closure (`5_1_grt.odb`)
* **Pin Access (`315 s`, `784.6 MB`):** `155,148` instances (`467,591` stdcell + `1,981` macro pins) $\rightarrow$ **`0` unaccessible pins**.
* **FastRoute 3D Grid (`96 s`, `10/30` extra iters):** **`0 / 0 / 0` overflow across all 10 layers (`M1–M10`)**, **`28.73%` overall track usage** (`1,391,942 / 4,844,636`: `M2 45.81%`, `M3 43.64%`, `M4 34.94%`, `M5 27.62%`, `M6 16.37%`, `M7 11.73%`, `M8 2.83%`, `M9 4.57%`, `M10 0.68%`), `150,904` routed nets, `1,103,106` vias, wirelength `5,057,401` $\rightarrow$ **`5,036,075 µm` (`5.04 m`)**.
* **Post-GRT Repair (`repair_design 49.59 s` + `repair_timing 425 s` + DPL `4.35 s`):**
  * `repair_design`: Fixed `38` slew + `86` cap violations (`15` resized, `88` buffers).
  * `repair_timing`: Closed `2,641` setup endpoints (`-0.565 -> 0.000 ns`, `254` resized, `1` buf) + `365` hold endpoints (`-0.072 -> 0.000 ns`, **`370` hold buffers**, `+0.1%` area).
  * Pass 2 DPL: **`147,661` legal cells (`100.00%`, `0` failures)**; **`0` antenna violations** (`0` diodes).
* **Final `5_1_grt.json` / `5_global_route.rpt`:** Setup **`WNS = 0.00 ns`, `TNS = 0.00 ns`, `Fmax = 259.00 MHz`** | Hold `WNS = -0.0120 ns` (`-12 ps`, `2` endpoints post-incremental re-route) | Skew **`0.4983 ns` setup / `0.4255 ns` hold** | DRVs `1` slew / `1` cap (`U58/Z`), `3` fanout (`17 vs 16`) | Area **`405,596 µm²` (`42.30%` util)** (`155,627` insts, `151,429` nets) | Power **`110.01 mW`** (`18.4` seq, `50.5` comb, `10.4` clk, `30.6` macro) | **`21:44.51` (`1,304 s`)**, **`2,931 MB` RAM**, SHA1 `07a3b23fa80ba01650e5`.

### Stage 5.2 — Detailed Routing & DRC Closure (`5_2_route.odb`)
* **Pin Access & Track Assignment (`5_2_route.log`):** `pin_access` `05:59` (`1,453.78 MB` peak); Track assignment `02:06` (`490,319` V + `731,326` H wires in `7` `frboxes`, `3,656.74 MB` peak).
* **TritonRoute Convergence (`151,427` signal nets, `6` iters):** `38,872` (Iter 0, `22:28`) $\rightarrow$ `13,035` (Iter 1, `30:14`) $\rightarrow$ `11,625` (Iter 2, `20:27`) $\rightarrow$ `404` (Iter 3, `08:13`) $\rightarrow$ `50` (Iter 4, `00:34`) $\rightarrow$ `8` (Iter 5, `00:15`) $\rightarrow$ **`0` DRCs (Iter 6, `<1 s`)**!
* **Final Physical Geometry (`5_2_route.json` & `5_2_route.log`):**
  * **Total Wirelength:** **`3,966,031 µm` (`3.97 m`)** (`M1 = 0`, `M2 = 881,107`, `M3 = 1,230,438`, `M4 = 678,645`, `M5 = 644,648`, `M6 = 388,916`, `M7 = 96,357`, `M8 = 26,638`, `M9 = 18,560`, `M10 = 716 µm`).
  * **Total Vias:** **`1,050,577` single-cut vias** (`M1→2: 472,485`, `M2→3: 463,757`, `M3→4: 67,471`, `M4→5: 30,937`, `M5→6: 12,702`, `M6→7: 2,276`, `M7→8: 640`, `M8→9: 297`, `M9→10: 12`).
  * **Signoff Checks:** **`0` DRC violations** (`5_route_drc.rpt` `0 B`), **`0` antenna net/pin violations** (`0` diodes, `drt_antennas.log` `0 B`), **`405,596 µm²` (`42%` util)**, **`0` errors**, **`1:33:05.98` (`5,585 s`)**, **`4,479 MB` RAM**, SHA1 `c0fac9cccd570430a187`.

### Stage 5.3 — Standard-Cell Filler Insertion (`5_3_fillcell.odb` $\rightarrow$ `5_route.odb`)
* **`filler_placement` (`12 s`):** Placed **`202,085` `FILLCELL_X*` instances** (`FILLCELL_X1/2/4/8/16/32`) into all empty cut-row sites.
* **Checks & Resources (`5_3_fillcell.log` & `5_3_fillcell.json`):** **`0` placement violations (`design__violations = 0`)**, active logic area `405,596 µm²` (`42%` util), **`0` errors**, **`0:30.17` (`30 s`)**, **`887 MB` RAM**, SHA1 `4e73ca0250c3ac99b10e`.

### Stage 6 — Final Signoff Extraction, IR Drop & GDSII (`6_report` $\rightarrow$ `6_final.gds`)
* **Density Fill (`6_1_fill`, `26.52 s`, `542 MB`):** Copied `5_route.odb` $\rightarrow$ `6_1_fill.odb` (`USE_FILL = 0` on NanGate45).
* **OpenRCX True 3D Parasitic Extraction (`6_report`, `13:50.73` / `830 s`, `2,890 MB`):** `151,427` nets, `766,201` rsegs, `766,201` caps, **`1,714,944` coupling capacitors** across `1,043,720` wire segments $\rightarrow$ `6_final.spef`.
* **Static IR Drop (`PSM`):** `VDD` (`1.10 V`): avg **`0.708 mV`**, worst **`7.71 mV` (`0.70%`)** | `VSS` (`0.00 V`): avg **`0.697 mV`**, worst **`6.36 mV` (`0.58%`)** (`PSM-0040` 100% connected).
* **True `.spef` Signoff Timing & Power (`6_report.json` & `6_finish.rpt`):**
  * **Fmax (`clk_i`):** **`255.27 MHz`** (`period_min = 3.92 ns`) | Setup: **`WNS = -0.0260 ns`**, `TNS = -2.298 ns` (`221` endpoints vs `80 ps` uncertainty) | Hold: **`WNS = -0.0271 ns`**, `TNS = -2.041 ns` (`279` endpoints vs `80 ps` uncertainty) | Skew: **`0.4909 ns` setup / `0.4243 ns` hold**.
  * **DRVs:** **`0` `max_slew`** (`+0.0405 ns` slack), `28` minor `max_cap` (`-7.75 fF` worst), `3` benign `fanout=17` internal clock sub-buffers.
  * **Power (`109.69 mW`):** Sequential `18.4 mW` (`16.7%`) | Combinational `50.5 mW` (`46.1%`) | Clock **`10.2 mW` (`9.3%`)** | SRAM Macros `30.6 mW` (`27.9%`) (`51.4%` int, `34.9%` sw, `13.8%` leak).
  * **Total Cells (`357,712`):** `20` SRAMs + `155,607` active stdcells (`405,596 µm²` / `42.30%` util) + `202,085` fillers (`938,669 µm²` total physical area).
* **KLayout `0.30.7` Stream-Out (`6_1_merge`, `22.68 s`, `1,084 MB`):** **`6_final.gds` (`193,432,130 B` = `184.5 MB`)**, `0` orphan cells, **`0` flow errors** (`9,616 s` cumulative RTL-to-GDSII).
