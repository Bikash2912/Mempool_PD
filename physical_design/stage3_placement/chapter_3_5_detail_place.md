# Chapter 3.5: Detailed Placement & Legalization (`3_5_place_dp.odb`)

**Created:** `2026-11-29 05:28 IST`  
**ORFS Script:** [detail_place.tcl](../../orfs_config/flow_scripts/detail_place.tcl)  
**Engine:** OpenROAD `DPL` (`OpenDP` Detailed Placer + `DPO` Optimizer + Mirroring Legalizer)

---

## 1. Brief Explanation

Through Steps **`3.1`–`3.4`**, `RePlAce` and `Resizer` placed and buffered ~`146,106` instances, *but* cells can still sit slightly off-grid, overlap slightly from `3_4`'s `18` newly added buffers, or face the wrong way vertically (`N` vs `FS` VDD/VSS row rails).

Step **`3.5` (`detail_place.tcl`)** is **Physical Legalization & Micro-Polishing**: it snaps every single standard cell cleanly onto the **`3,007` cut site rows** (`0.190 × 1.400 µm`) with **zero overlaps**, optimizes local cell order (`improve_placement`) and left-right pin mirroring (`optimize_mirroring`), and runs **`check_placement -verbose`** to prove our entire placement is **100% foundry-legal** before Stage 4 Clock Tree Synthesis!

> **Analogy:** Steps `3.1–3.4` parked all 146,000 cars near their right buildings; Step `3.5` pulls every car neatly inside exact painted parking lines (`0.19 × 1.40 µm` sites) with zero bumper-to-bumper collisions and mirrors doors toward the sidewalk.

---

## 2. Files Involved

| Role | File | Purpose |
| :--- | :--- | :--- |
| **Input DB** | `results/.../hier/3_4_place_resized.odb` | Timing/DRV-repaired placement from Step `3.4` |
| **Input SDC** | `results/.../hier/2_floorplan.sdc` | `6.8 ns` timing constraints |
| **Parasitics** | `/ORFS/flow/platforms/nangate45/setRC.tcl` | Metal layer RC models for post-DPL parasitics |
| **Script** | `/ORFS/flow/scripts/detail_place.tcl` | Runs `detailed_placement`, optional DPO (`improve_placement`), `optimize_mirroring`, & `check_placement` |
| **Outputs** | `results/.../hier/3_5_place_dp.odb` *(and `3_place.odb`)* | 100%-legalized Stage 3 handoff DB ready for Stage 4 CTS! *(Writes `3_5_place_dp-failed.odb` if DPL fails.)* |

---

## 3. Line-by-Line Script Breakdown (`detail_place.tcl`)

| Line(s) | Tcl Code | Senior PD Explanation |
| :---: | :--- | :--- |
| **1–6** | `utl::set_metrics_stage "detailedplace__{}"` <br> `load_design 3_4_place_resized.odb 2_floorplan.sdc` | Tags metrics stage `"detailedplace__{}"`, clears stale place vars, and loads Step `3.4` DB + SDC. |
| **7** | `source $::env(PLATFORM_DIR)/setRC.tcl` | Loads NanGate45 metal RC values for post-legalization `estimate_parasitics`. |
| **11–13** | `if { $::env(BALANCE_ROWS) } { balance_row_usage }` | Only used for mixed/hybrid-height cell libraries (NanGate45 uses uniform `1.40 µm` rows). |
| **15–20** | `set_placement_padding -global -left ... -right ...` <br> `append_env_var dpl_args USE_NEGOTIATION -use_negotiation 0` <br> `log_cmd detailed_placement {*}$dpl_args` | **`OpenDP` Legalizer:** Applies any detail-placement site padding and snaps every standard cell onto valid `0.19 × 1.40 µm` site rows with matching `N`/`FS` power-rail orientation, zero overlaps, and zero macro/tapcell collisions! |
| **22–28** | `if { $::env(ENABLE_DPO) } { log_cmd improve_placement ... }` | **Detailed Placement Optimization (`DPO`):** Slides, swaps, and reorders neighboring cells inside tight local displacement bounds (`DPO_MAX_DISPLACEMENT`) to shave extra wirelength (`HPWL`) while staying 100% legal! |
| **29** | `log_cmd optimize_mirroring` | Flips individual gates left-to-right (`MY` vs `R0`) when mirroring brings their `A/B/Z` pins closer to connected nets — **free wirelength & timing gain with 0 area penalty!** |
| **31** | `utl::info FLW 12 "Placement violations [check_placement -verbose]."` | **Gatekeeper Audit:** Verifies zero overlapping cells, zero unaligned cells, and zero site/orientation errors across all ~146k instances! |
| **33** | `log_cmd estimate_parasitics -placement` | Updates Steiner wire RCs on final legal coordinates. |
| **36–44** | `catch { do_dpl }` + `report_metrics 3 "detailed place" true false` + `orfs_write_db .../3_5_place_dp.odb` | Saves `3_5_place_dp-failed.odb` on error, otherwise prints **Stage 3 final scoreboard** and writes **`3_5_place_dp.odb`**. |

---

## 4. Interview Preparation Deep Dive

1. **Q: What exact legality checks does `check_placement -verbose` verify before leaving Stage 3?**
   * **A:** Five critical checks: (1) every movable standard cell is placed (`!= UNPLACED`), (2) every `(X, Y)` coordinate snaps strictly to a `0.19 × 1.40 µm` row/site grid, (3) cell row orientation matches `N`/`FS` alternating `VDD`/`VSS` follow-pin rails, (4) **zero pairwise standard-cell overlaps** (including padding), and (5) **zero overlaps with fixed SRAMs, halos, tapcells, or endcaps**.
2. **Q: How does `optimize_mirroring` improve wirelength without changing cell locations or area?**
   * **A:** A standard cell like `NAND2_X1` or `DFF_X1` might have its `D` pin on the left and `Q` pin on the right. If the upstream cell is on the *right* and downstream cell is on the *left*, mirroring the cell (`MY`) puts `D` on the right and `Q` on the left without moving the cell box by a single nanometer or adding area!
3. **Q: After `3_5_place_dp.odb` finishes, why does `make` also copy it to `3_place.odb`?**
   * **A:** ORFS uses unified stage handoff names (`2_floorplan.odb`, `3_place.odb`, `4_cts.odb`, `5_route.odb`, `6_final.odb`) so Stage 4 (`cts`) cleanly picks up `3_place.odb` regardless of internal Stage 3 step names.

---

## 5. Actual Verified Run Results (`2026-11-29 05:34 IST`)

| Metric | Measured Value | Notes |
| :--- | :---: | :--- |
| **Total Runtime / Peak RAM** | **`2:58.36` (`178 s`)** / **`1,147 MB`** | `1,175,136 KB` peak, `146%` CPU, **0 errors** |
| **Legalized Cells (`detailed_placement`)** | **`138,140` (`100.00%` Diamond Success)** | `0` failures, `0` rip-up-and-replace needed (`3.63 s` / `5 s`) |
| **Displacement to Legalize** | **Avg `0.9 µm`** / Max `32.5 µm` | Total `136,159.6 µm` (`DPL-0005` bound `+/-500` sites, `+/-100` rows) |
| **HPWL During Legalization** | `3,214,635.4` $\rightarrow$ `3,321,343.5 µm` (`+3%`) | Small snapping bump reclaimed immediately next! |
| **DPO (`improve_placement -max_displacement "5 1"`)** | **`73 s`** (`14000 2800` DBU units) | Reclaimed **`-3.3%` HPWL** (`3,321,343.5 -> 3,210,947.5 µm` — `-3,688 µm` better than `3_4`!) |
| **DPO Optimization Breakdown** | Match `-0.13%`, Global Swaps **`-1.45%`**, Vert `-0.19%`, Reorder `-0.10%`, Random **`-0.597%`**, Cell Flips (`46,274`) **`-0.87%`** | `2,762,800` random trials (`289,725` swaps, `998,205` moves) |
| **`optimize_mirroring`** | Mirrored **`5,337` instances** | HPWL `3,210,947.5` $\rightarrow$ **`3,210,299.5 µm`** (`-648 µm` free gain) |
| **Final Placement Violations (`DPL-0311..0315`, `FLW-0012`)** | **`0`** across every category | `0` overlaps, `0` row/site/edge/padding/region errors |
| **`estimate_parasitics -placement`** | `15 s` | Fresh parasitics on legalized coordinates |
| **Setup Timing (`3_detailed_place.rpt`)** | **`WNS = 0.00 ns`, `TNS = 0.00 ns` (`0` viols)** | **`Fmax = 259.92 MHz`** (`period_min = 3.85 ns` — **improved from `258.69 MHz`!**) |
| **Hold Timing / DRVs (`3_5_place_dp.json`)** | Hold `-0.0353 ns` (`351` viols) \| **`0` slew/cap/fanout** | Pre-CTS hold (`clk_en_reg -> U2` `-0.04 ns`) fixed in Stage 4 |
| **Total Power (`3_detailed_place.rpt`)** | **`95.19 mW`** (`53.4%` int, `31.0%` switch, `15.6%` leak) | Seq `18.6`, Comb `45.9`, Macro SRAMs **`30.6 mW`** (`32.2%`) |
| **Final Stage 3 Design Area** | **`395,902 µm²` (`41.29%` util)** | Unchanged real silicon area (`146,086` std + `20` SRAMs) |
| **Output DB SHA1** | `bffdb51a2116ac0771e1` | `3_5_place_dp.odb` written cleanly (`Stage 3 COMPLETE ✅`) |

![Step 3.5 Legalized StdCells Row Alignment Zoom](images/step3_5_after_legalization_zoom.jpg)

![Step 3.5 SRAM Macro Channels & Legalized Core Zoom](images/step3_5_macro_channel_zoom.jpg)

![Step 3.5 I-Cache Macros & 10um Halo Clearance Zoom](images/step3_5_icache_macro_halo_zoom.jpg)

![Step 3.5 Full Die Overview 1000x1000](images/step3_5_full_die_1000x1000.jpg)
