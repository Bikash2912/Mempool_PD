# MemPool Tile Physical Design (`mempool_tile_wrap` — NanGate 45nm)

End-to-end **RTL-to-GDSII** physical design implementation and beginner-friendly engineering walkthrough of the 4-core RISC-V **MemPool Tile** (`mempool_tile_wrap`) using **Yosys `0.64+post`**, **OpenROAD `26Q2`**, **OpenROAD Flow Scripts (ORFS)**, and **KLayout `0.30.7`** on the **Nangate45** open PDK.

> **Learning Resource:** Every stage (`Stage 1` $\rightarrow$ `Stage 6`) is documented with exact Tcl/Makefile configs, stage-by-stage chapters, raw tool logs/JSON metrics, real debug case studies ([`debug_log.md`](physical_design/debug_log.md)), and **`Q1–Q59`** physical-design Q&A notes ([`learnings.md`](physical_design/learnings.md)) so anyone learning ASIC Physical Design with open-source EDA tools can follow along step by step.

| Design Parameter | Final Verified Signoff (`Stage 6`) |
| :--- | :--- |
| **Top Module** | `mempool_tile_wrap` (4 Snitch cores, 16 TCDM banks, 2 KiB shared I-cache, AXI/TCDM I/O) |
| **Die / Core Footprint** | **`1000 × 1000 µm`** (`1.0 mm²`) \| Core `(10.07, 11.20)` $\rightarrow$ `(989.90, 989.80)` (`958,861.64 µm²`) |
| **Macros & Cells** | **20 SRAMs** (`16 × fakeram45_256x32` + `4 × fakeram45_64x64`, `187,191 µm²`) + **`155,627` active cells** + **`202,085` fillers** (**`357,712` total**, **`42.30%` util**) |
| **Target Clock / Timing** | **`147 MHz` (`6.8 ns`)** target \| **`0.42 ns`** post-CTS setup skew \| **`255.27 MHz`** signoff Fmax \| **`109.69 mW`** total power |
| **Routing & DRC** | **`1,272` `metal5` I/O pins** (`left:50-950`) \| **`3.97 m`** wirelength (`M1–M10`), **`1,050,577` vias** \| **`0` DRC / `0` antenna violations** |
| **Signoff & GDSII** | **`1.71M`** OpenRCX coupling caps \| **`7.71 mV` (`0.70%`)** worst `VDD` IR drop, **`6.36 mV` (`0.58%`)** worst `VSS` \| **`6_final.gds`** (`0` orphan cells) |

---

## Layout & Signoff Highlights

| KLayout Final GDSII (`6_final.gds`) | Stage 6 Signoff (`final_all.webp`) | Static IR Drop (`7.71 mV` / `0.70%`) |
| :---: | :---: | :---: |
| ![KLayout Final GDSII](physical_design/stage6_final/images/step6_klayout_full_die.jpg) | ![Stage 6 Final All](physical_design/stage6_final/images/final_all.webp) | ![Static IR Drop](physical_design/stage6_final/images/final_ir_drop.webp) |

---

## Flow Progress Status (`100% Complete` — RTL to GDSII)

* ✅ **Stage 1 — Synthesis (`1_synth`):** Complete & verified (`137,427` stdcells + `20` SRAMs, `6.8 ns` / `147 MHz` SDC, `0` errors)
* ✅ **Stage 2 — Floorplanning (`2_1`–`2_4`):** Complete & GUI-verified (`1000 × 1000 µm` manual `MY/R0` SRAM pairs + `4` I-Cache macros, `3,007` cut rows, `3,330` taps/endcaps, `M1`/`M4`/`M7` + `M5`/`M6` PDN `PSM-0040` clean)
* ✅ **Stage 3 — Placement (`3_1`–`3_5`):** Complete & GUI-verified (`1,272` `M5` I/O pins, timing/routability-driven `RePlAce`, `RSZ` DRV fix, `138,140` legal cells with `0` violations, `259.92 MHz` Fmax, `95.19 mW`)
* ✅ **Stage 4 — Clock Tree Synthesis (`4_1_cts`):** Complete & GUI-verified (2-phase `TritonCTS` across `70` primary + `16` derived latch trees, `0` setup / `0` hold violations, `0.42 ns` setup skew, `260.72 MHz` Fmax, `106.55 mW`)
* ✅ **Stage 5 — Routing & Filler (`5_1`–`5_3`):** Complete & GUI-verified (`0/0/0` GRT overflow, `TritonRoute` converged to **`0` DRCs & `0` antennas** across **`3.97 m`** wire & **`1.05M+`** vias, `+202,085` `FILLCELL_X*` cells)
* ✅ **Stage 6 — Parasitic Extraction, Signoff & GDSII (`6_1`–`6_final`):** Complete & verified (`OpenRCX` `6_final.spef`, `PSM` `0.70%` `VDD` / `0.58%` `VSS` IR drop, **`255.27 MHz`** signoff Fmax, **`109.69 mW`**, **`KLayout 0.30.7`** `6_final.gds` clean)

---

## Step-by-Step Learning Path (Stages 1–6)

| Stage | Chapters & Walkthrough Guides | Key Outputs & Visuals |
| :--- | :--- | :--- |
| **1. Synthesis** | [config_mk_explained.md](physical_design/stage1_synthesis/config_mk_explained.md) \| [sdc_explained.md](physical_design/stage1_synthesis/sdc_explained.md) \| [synthesis_metrics_report.md](physical_design/stage1_synthesis/synthesis_metrics_report.md) \| [stage1_options_and_tradeoffs.md](physical_design/stage1_synthesis/stage1_options_and_tradeoffs.md) | Stage 1 logs & `1_synth` metrics |
| **2. Floorplan & PDN** | [floorplan_step2_1_report.md](physical_design/stage2_floorplan/floorplan_step2_1_report.md) | [Macro placement & PDN screenshots](physical_design/stage2_floorplan/images/step2_4_pdn_1000x1000.jpg) |
| **3. Placement & Pins** | [3.1 Skip-IO](physical_design/stage3_placement/chapter_3_1_global_place_skip_io.md) \| [3.2 I/O Pins](physical_design/stage3_placement/chapter_3_2_io_placement.md) \| [3.3 Global Place](physical_design/stage3_placement/chapter_3_3_global_place.md) \| [3.4 Resize](physical_design/stage3_placement/chapter_3_4_resize.md) \| [3.5 Detail Place](physical_design/stage3_placement/chapter_3_5_detail_place.md) | [Full legalized die](physical_design/stage3_placement/images/step3_5_full_die_1000x1000.jpg) |
| **4. Clock Tree (CTS)** | [Stage 4 Overview](physical_design/stage4_cts/README.md) \| [4.1 Two-Phase CTS](physical_design/stage4_cts/chapter_4_1_cts.md) | [Clock Tree Viewer](physical_design/stage4_cts/images/step4_1_clock_tree_viewer.png) |
| **5. Global & Detail Route** | [Stage 5 Overview](physical_design/stage5_routing/README.md) \| [5.1 Global Route](physical_design/stage5_routing/chapter_5_1_global_route.md) \| [5.2 Detail Route](physical_design/stage5_routing/chapter_5_2_detail_route.md) \| [5.3 Fillcell](physical_design/stage5_routing/chapter_5_3_fillcell.md) | [Full routed die](physical_design/stage5_routing/images/step5_2_full_die_routed.jpg) |
| **6. Signoff & GDSII** | [Stage 6 Overview](physical_design/stage6_final/README.md) \| [6.1 Finish & GDSII](physical_design/stage6_final/chapter_6_1_finish.md) | [IR drop](physical_design/stage6_final/images/final_ir_drop.webp) \| [KLayout GDSII](physical_design/stage6_final/images/step6_klayout_full_die.jpg) |

---

## Repository Structure

| Folder | Contents | Key Entry Point |
| :--- | :--- | :--- |
| **[`architecture/`](architecture/README.md)** | 19 architecture & PD flow diagrams (`png/`, `svg/`) + hierarchy & connectivity specs | [`architecture/README.md`](architecture/README.md) |
| **[`physical_design/`](physical_design/progress_tracker.md)** | Live flow tracker, full numerical ledger, Q&A learnings (`Q1–Q59`), debug log (`#1–#29`), stage chapters, logs & screenshots (`stage1..stage6`) | [`physical_design/progress_tracker.md`](physical_design/progress_tracker.md) |
| **[`orfs_config/`](orfs_config/config_hier.mk)** | Active `nangate45` ORFS configs (`config_hier.mk`), `manual_macro_1000x1000.tcl`, SRAM LEF/LIB bundle, ORFS flow Tcl/sh/py scripts & compatibility notes | [`orfs_config/config_hier.mk`](orfs_config/config_hier.mk) |
| **[`macros/`](macros/sram_macro_report.md)** | SRAM macro inventory CSVs, interface summaries, LEF/LIB views & SRAM report | [`macros/sram_macro_report.md`](macros/sram_macro_report.md) |
| **[`design_source/`](design_source/source_manifest.txt)** | Synthesized netlists (`2022 TILOS`), SDCs, reference DEFs, upstream MemPool RTL (`41493e7`), Cadence/OpenROAD scripts & licenses | [`design_source/source_manifest.txt`](design_source/source_manifest.txt) |
| **[`verification/`](verification/verification_status.md)** | Netlist structural parser (`parse_netlist.py`), extracted JSON summary & verification inventory | [`verification/verification_status.md`](verification/verification_status.md) |

---

## Quick Reproduction & Checks

* **Track Overall Flow & Full Numerical Metrics:** [`physical_design/progress_tracker.md`](physical_design/progress_tracker.md) | [`physical_design/metrics_ledger.md`](physical_design/metrics_ledger.md)
* **Read Concept Notes & Real Debug Fixes:** [`physical_design/learnings.md`](physical_design/learnings.md) | [`physical_design/debug_log.md`](physical_design/debug_log.md)
* **Run Structural Netlist Audit:**
  ```bash
  python verification/parse_netlist.py design_source/synthesized_netlist/mempool_tile_wrap.v
  ```
* **OpenROAD Flow Setup (with `NUM_CORES=4` recommended on VMs):**
  Copy [`orfs_config/`](orfs_config/) collateral (`config*.mk`, `mempool_tile_wrap.sdc`, `fakeram45_*`, `manual_macro_1000x1000.tcl`) + [`design_source/synthesized_netlist/mempool_tile_wrap.v`](design_source/synthesized_netlist/mempool_tile_wrap.v) into `<ORFS>/flow/designs/nangate45/mempool_tile/`, and run `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk NUM_CORES=4`.
* **Note on Binary Files:** Large build outputs (`*.gds`, `*.odb`, `*.spef`) are excluded via [`.gitignore`](.gitignore) — all logs, reports, metrics JSONs, scripts, and visual renders are committed.
* **Licences:** Upstream MemPool RTL (Solderpad) and TILOS MacroPlacement licences live in [`design_source/rtl/`](design_source/rtl/).
