# MemPool Tile Physical Design (`mempool_tile_wrap` — NanGate 45nm)

End-to-end RTL-to-GDSII physical design implementation and engineering walkthrough of the 4-core RISC-V **MemPool Tile** (`mempool_tile_wrap`) using **Yosys `0.64+post`**, **OpenROAD `26Q2`**, and **OpenROAD Flow Scripts (ORFS)** on `nangate45`.

| Design Parameter | Specification / Active Target |
| :--- | :--- |
| **Top Module** | `mempool_tile_wrap` (4 Snitch cores, 16 TCDM banks, 2 KiB shared I-cache, AXI/TCDM I/O) |
| **Die / Core Footprint** | **`1000 × 1000 µm`** (`1.0 mm²`) / Core `(10.07, 11.20)` $\rightarrow$ `(989.90, 989.80)` (`958,861.64 µm²`) |
| **Macros & StdCells** | **20 SRAMs** (`16 × fakeram45_256x32` + `4 × fakeram45_64x64`, `187,191 µm²`) + **`~138k` stdcells** (`41%` util) |
| **Clock / Constraints** | **`6.8 ns` (`147 MHz`)** \| **`1,272` I/O pins** placed on `left:50-950` (`metal5`, `2-track` spacing) |

---

## Flow Progress Status

* ✅ **Stage 1 — Synthesis (`1_synth`):** Complete & verified (`0` errors, `137,427` stdcells + `20` SRAMs)
* ✅ **Stage 2 — Floorplanning (`2_1`–`2_4`):** Complete & GUI-verified (`1000×1000 µm` manual `MY/R0` macro pairs, `3,007` cut rows, `3,330` taps/endcaps, `M1/M4/M7` + `M5/M6` PDN `PSM-0040` clean)
* 🔄 **Stage 3 — Placement (`3_1`–`3_5`):** Tool runs complete in ORFS (`0` errors, `0` legalization violations at `3_5`); user deep-dive & GUI checks verified through `3.2` (`3.3`–`3.5` walkthrough next)
* ⏳ **Stage 4–6 (`cts` $\rightarrow$ `route` $\rightarrow$ `finish`):** Upcoming

---

## Repository Structure

| Folder | Contents | Key Entry Point |
| :--- | :--- | :--- |
| **[`architecture/`](architecture/README.md)** | 19 architecture & PD flow diagrams (`png/`, `svg/`) + hierarchy & connectivity specs | [`architecture/README.md`](architecture/README.md) |
| **[`physical_design/`](physical_design/progress_tracker.md)** | Live flow tracker, metrics ledger, Q&A learnings (`Q1–Q43`), debug log, stage guides, logs & screenshots (`stage1..stage6`) | [`physical_design/progress_tracker.md`](physical_design/progress_tracker.md) |
| **[`orfs_config/`](orfs_config/config_hier.mk)** | Active `nangate45` ORFS configs, `manual_macro_1000x1000.tcl`, SRAM LEF/LIB bundle, ORFS Tcl reference scripts & compatibility notes | [`orfs_config/config_hier.mk`](orfs_config/config_hier.mk) |
| **[`macros/`](macros/sram_macro_report.md)** | SRAM macro inventory CSVs, interface summaries, LEF/LIB views & SRAM report | [`macros/sram_macro_report.md`](macros/sram_macro_report.md) |
| **[`design_source/`](design_source/source_manifest.txt)** | Synthesized netlists (`2022 TILOS`), SDCs, reference DEFs, upstream MemPool RTL (`41493e7`), Cadence/OpenROAD scripts & licenses | [`design_source/source_manifest.txt`](design_source/source_manifest.txt) |
| **[`verification/`](verification/verification_status.md)** | Netlist structural parser (`parse_netlist.py`), extracted JSON summary & verification inventory | [`verification/verification_status.md`](verification/verification_status.md) |

---

## Quick Reproduction & Checks

* **Track Overall Flow & Numerical Metrics:** [`physical_design/progress_tracker.md`](physical_design/progress_tracker.md) | [`physical_design/metrics_ledger.md`](physical_design/metrics_ledger.md)
* **Read Concept Notes & Q&A:** [`physical_design/learnings.md`](physical_design/learnings.md) | [`physical_design/debug_log.md`](physical_design/debug_log.md)
* **Run Structural Netlist Audit:**
  ```bash
  python verification/parse_netlist.py design_source/synthesized_netlist/mempool_tile_wrap.v
  ```
* **OpenROAD Flow Setup:** Copy [`orfs_config/`](orfs_config/) collateral (`config*.mk`, `mempool_tile_wrap.sdc`, `fakeram45_*`, `manual_macro_1000x1000.tcl`) + [`design_source/synthesized_netlist/mempool_tile_wrap.v`](design_source/synthesized_netlist/mempool_tile_wrap.v) into `<ORFS>/flow/designs/nangate45/mempool_tile/`.
* **Licences:** Upstream MemPool RTL (Solderpad) and TILOS MacroPlacement licences live in [`design_source/rtl/`](design_source/rtl/).
