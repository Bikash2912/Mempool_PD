# Chapter 3.3: I/O-Aware & Timing/Routability-Driven Global Placement (`3_3_place_gp.odb`)

**Created:** `2026-11-29 05:00 IST`  
**ORFS Script:** [global_place.tcl](../../orfs_config/flow_scripts/global_place.tcl)  
**Engine:** OpenROAD `RePlAce` (Timing-Driven + Routability-Driven Nesterov Placer)

---

## 1. Brief Explanation

In Step **3.1**, `RePlAce` placed all 138k standard cells **without** seeing any top-level I/O pins (`-skip_io`). Then Step **3.2** dropped all **1,272** `metal5` I/O pins neatly along the left boundary (`Y = 50..950 µm`).

Now Step **3.3 (`global_place.tcl`)** runs **`RePlAce` for real** — with all **1,272 left-wall pins fixed in place**, **boundary I/O port buffering (`buffer_ports`)**, **timing-driven (`-timing_driven`)** and/or **routability-driven** optimizations active, followed by **`estimate_parasitics -placement`** and full timing/power/area **`report_metrics`**!

> **Analogy:** Now that the front door (`3_2` left-wall pins) is actually cut into the house, we re-optimize the room layout around the real door AND give critical hallways priority so nobody has to sprint across the house to meet the `6.8 ns` clock deadline.

---

## 2. Files Involved

| Role | File | Purpose |
| :--- | :--- | :--- |
| **Input DB** | `results/.../hier/3_2_place_iop.odb` | Fixed 20 SRAMs + 1,272 left-edge `metal5` pins + rough `3_1` cells |
| **Input SDC** | `results/.../hier/2_floorplan.sdc` | `6.8 ns` (`147 MHz`) setup timing targets |
| **Script** | `/ORFS/flow/scripts/global_place.tcl` | Configures port buffering, timing/routability weights, & runs `global_placement` |
| **Config** | [config_hier.mk](../../orfs_config/config_hier.mk) + [config.mk](../../orfs_config/config.mk) | `PLACE_DENSITY_LB_ADDON ?= 0.20`, `DONT_USE_CELLS`, `ABC_CLOCK_PERIOD_IN_PS = 6800` |
| **Outputs** | `results/.../hier/3_3_place_gp.odb` *(or `3_3_place_gp-failed.odb` on error)* | I/O-aware, timing-weighted global placement + placement parasitics |

---

## 3. Line-by-Line Script Breakdown (`global_place.tcl`)

| Line(s) | Tcl Code | Senior PD Explanation |
| :---: | :--- | :--- |
| **1–5** | `utl::set_metrics_stage "globalplace__{}"` <br> `load_design 3_2_place_iop.odb 2_floorplan.sdc` | Labels metrics JSON for Stage 3 and loads the `3_2` DB (with fixed I/O pins!) + `6.8 ns` timing constraints. |
| **7** | `set_dont_use $::env(DONT_USE_CELLS)` | Blocks forbidden cells (`TAPCELL_X1`, `FILLCELL_X1`, `AOI211_X1`, `OAI211_X1`) from being inserted by port buffering or timing-driven resizing. |
| **9–11** | `if { $::env(GPL_TIMING_DRIVEN) } { remove_buffers }` | Removes non-physical synthesis buffer trees when timing-driven placement runs, letting the placer + Step `3.4` build fresh physically-aware buffering instead of hauling stale buffers around. |
| **17–22** | `if { ![FOOTPRINT] } { if { !$::env(DONT_BUFFER_PORTS) } { buffer_ports ... } }` | Inserts dedicated **port buffers** right behind the `1,272` top-level boundary I/O pins so external tile signals drive clean internal buffers instead of dragging huge cross-chip fanout nets straight from `X = 0.07 µm`. |
| **27** | `append_env_var global_placement_args GPL_ROUTABILITY_DRIVEN -routability_driven 0` | If enabled (`1`), `RePlAce` runs fast trial global routing mid-placement and inflates cells in congested channels before overflow finishes. |
| **30–35** | `if { $::env(GPL_TIMING_DRIVEN) } { lappend ... -timing_driven ... }` | Enables **Timing-Driven Placement**: periodically queries `OpenSTA` during Nesterov iterations and increases net weights on critical/negative-slack paths (`Core <-> SRAM` or `I/O <-> Reg`) so timing-critical cells pull closer together! `-keep_resize_below_overflow` preserves timing-driven cell resizes past convergence. |
| **38–48** | `-force_center_initial_place`, `-min_phi_coef`, `-max_phi_coef` | Starts movable cells cleanly from center with bounded Nesterov step-size growth factors (`phi`) so convergence doesn't overshoot or stall. |
| **50–64** | `do_placement` inside `catch { ... }` | Invokes `global_placement` with `-density` (`LB + 0.20`) and `-pad_left/-pad_right`, WITH all 1,272 pins active! If anything fails, saves `3_3_place_gp-failed.odb` so you can still inspect the failed state in GUI. |
| **66** | `log_cmd estimate_parasitics -placement` | Builds half-perimeter / Steiner wire RC approximations from actual placed `(X, Y)` locations so `OpenSTA` reports **wire-aware placement timing**. |
| **68–71** | `if { $::env(CLUSTER_FLOPS) } { cluster_flops ... }` | Optionally groups neighboring flip-flops into multi-bit/clock-sharing clusters if enabled, then refreshes parasitics. |
| **73–77** | `report_metrics 3 "global place" false false` <br> `orfs_write_db .../3_3_place_gp.odb` | Prints our **first Stage 3 WNS / TNS / slew / area / power scoreboard** after real I/O + wire-RC estimation and saves `3_3_place_gp.odb`. |

---

## 4. Interview Preparation Deep Dive

1. **Q: Why does ORFS run `remove_buffers` and `buffer_ports` right before `3_3` (`global_placement`)?**
   * **A:** During Stage 1 synthesis (`Yosys`), the tool didn't know physical `(X, Y)` distances yet, so any buffers it inserted were blind to real wirelengths (`remove_buffers` clears that stale baggage when timing-driven GP runs). Meanwhile, `buffer_ports` isolates top-level chip I/O pins (`1,272` left-edge pins) with clean repeater stages near the die wall so external delay budgets (`0.65*T` / `0.85*T`) don't fight internal long routes.
2. **Q: How does `-timing_driven` global placement actually improve WNS before resizing (`3_4`)?**
   * **A:** Standard wirelength (`HPWL`) treats every net equally. Timing-driven `RePlAce` runs incremental `OpenSTA` + `estimate_parasitics` at lower overflows and boosts the attraction spring weight on negative-slack / low-slack nets, pulling critical launch-to-capture flip-flops closer even if non-critical nets lengthen slightly.
3. **Q: Why isn't `3_3_place_gp.odb` DRC-legal yet even after timing-driven + routability-driven GP?**
   * **A:** Two steps remain in Stage 3: Step **`3.4` (`resize`)** fixes remaining max-slew/cap/fanout & setup/hold timing violations via gate upsizing & repeater insertion, and Step **`3.5` (`detail_place` / `OpenDP`)** snaps every cell strictly onto `0.19 × 1.40 µm` site rows with zero overlaps!

---

## 5. Actual Verified Run Results (`2026-11-29 05:15 IST`)

| Metric | Measured Value | Notes |
| :--- | :---: | :--- |
| **Total Runtime / RePlAce** | **`10:22.90` (`622 s`)** / **`567 s`** | `estimate_parasitics`: `5 s`; `275%` CPU; **0 errors** |
| **Peak RAM / Output SHA1** | **`1,751 MB`** (`1,793,412 KB`) / `2bf273385ce73abf343b` | `3_3_place_gp.odb` written cleanly |
| **Pre-GP Buffer Cleanup (`RSZ-0026..28`)** | Removed `9,376` / Added **`1,149` port buffers** | `525` input + `624` output `BUF_X1` behind `left:50-950` pins |
| **Target Density Trajectory** | `0.4500` $\rightarrow$ `0.4617` $\rightarrow$ **`0.4622`** | From `LB 0.3000 + ADDON 0.20`, `pad=0` |
| **Total Iterations (`GPL-1001..1017`)** | **`1,412`** (`1,020` in routability mode) | Converged cleanly at **`Overflow = 0.0995`** (`< 0.10`) |
| **Routability Congestion Reduction** | `1.1571` (`2,876` tiles) $\rightarrow$ **`1.0676`** (`GPL-1005`) | Reverted to min `Iter 8` snapshot (`1.1072`, `2,225` tiles = `1.82%`), top-5% `< 1.0` (`0.9905`) |
| **Mid-GP Timing Surgery (`1/2` $\rightarrow$ `2/2`)** | Slew `600 -> 7`, Fanout `1,615 -> 1`, Cap `423 -> 412` | `Timing-driven 2/2` net-repaired `441` nets and pruned `-1,034` redundant cells (`-0.76%` area) |
| **Worst Slack Mid-GP (`GPL-0106`)** | `-0.070 ns` (`-7e-11 s`) | Temporary mid-GP slack before final convergence |
| **Post-GP Setup WNS / TNS (`3_global_place.rpt`)** | **`0.00 ns` / `0.00 ns`** | **`Fmax = 258.69 MHz`** (`period_min = 3.87 ns`) — setup closed! |
| **Post-GP Hold WNS / Power (`3_3_place_gp.json`)** | `-0.0355 ns` (`-6.51 ns` TNS) / **`95.19 mW`** | `50.80` int + `29.52` switch + `14.88` leak (`GRT-0281` `clk_i` only warning) |
| **Virtual GP Area Breakdown (`GPL-1011..1014`)** | `219,997.50` $\rightarrow$ **`236,625.23 µm²`** (`+7.56%`) | `+9,688.57` (`+4.40%`) routability inflation + `+6,939.17` (`+3.15%`) real timing delta |
| **Final HPWL (`Iter 1412`)** | **`3,213,394 µm`** (`3.21 m`) | Includes all `1,272` I/O nets + `135k` internal nets |
| **Final Reported Design Area** | **`395,873 µm²` (`41.29%` util)** | `146,068` stdcells + `20` SRAMs (`+379 µm²` vs `3_2`) |

![Step 3.3 Placement Density Heatmap 1000x1000](images/step3_3_global_place_heatmap_1000x1000.jpg)
