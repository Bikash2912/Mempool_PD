# Stage 1: Yosys & ABC Synthesis Options, Trade-offs & Audit

**Design**: `mempool_tile_wrap`  
**Config**: `config.mk` + `config_hier.mk` (`FLOW_VARIANT = hier`)  
**Audited From**: `1_1_yosys_canonicalize.log`, `1_2_yosys.log`, and `1_synth.log`  

> This document records every synthesis and ABC option active in Stage 1, what alternatives ORFS/Yosys provide, what was chosen in our run, and **why**—so we never treat synthesis as a black box.

---

## 1. Two-Pass Architecture in ORFS `26Q2`

1. **Pass 1A — Canonicalize (`1_1_yosys_canonicalize`, 21.2s, 1.26 GB peak)**:
   * Loads Liberty timing libraries (`NangateOpenCellLibrary_typical.lib`, `fakeram45_256x32.lib`, `fakeram45_64x64.lib`).
   * Parses `mempool_tile_wrap.v` + `cells_clkgate.v`.
   * Resolves hierarchy across all 632 modules and writes intermediate `1_1_yosys_canonicalize.rtlil`.
2. **Pass 1B — Logic Synthesis & Tech Mapping (`1_2_yosys`, 91.5s, 773 MB peak)**:
   * Executes `synth` (`PROC`, `OPT`, `FSM`, `WREDUCE`, `PEEPOPT`, `ALUMACC`, `SHARE`, `MEMORY`).
   * Runs `CELLMATCH` & `KEEP_HIERARCHY`, followed by `EXTRACT_FA`, `TECHMAP`, `DFFLIBMAP`, and **ABC** technology mapping.
   * Outputs gate netlist `1_2_yosys.v` and `1_synth.odb`.

---

## 2. Complete Synthesis & ABC Options Breakdown

| Knob / Option | Alternatives in ORFS / Yosys | Active Setting in Our Run (Verified in Log) | Why This Choice & Engineering Trade-off |
| :--- | :--- | :--- | :--- |
| **ABC Optimization Script** (`ABC_AREA`) | • `ABC_AREA=1` $\rightarrow$ `abc_area.script` (minimizes gate count/area)<br>• Default (`ABC_SPEED`) $\rightarrow$ `abc_speed.script` (minimizes logic delay/depth) | **`abc_speed.script`** (`Using ABC speed script.`, line 2) | MemPool is a performance-oriented 4-core compute tile. Speed mapping minimizes combinational logic depth; `ABC_AREA=1` would shrink stdcell area (~5–15%) at the expense of worse critical-path delay. |
| **ABC Delay Target** (`ABC_CLOCK_PERIOD_IN_PS`) | Any target period in picoseconds (or `0` for unconstrained area/delay) | **`-D 4000`** (`4.0 ns` / 250 MHz, line 4878) | Instructed ABC to aggressively restructure logic for 250 MHz. *(Note: Even though we later relaxed the OpenROAD SDC clock to `6.8 ns` in Stage 2.1, keeping ABC's `4.0 ns` speed-mapped netlist gives us extra timing headroom for routing without re-running synthesis).* |
| **Hierarchy Preservation** (`SYNTH_HIERARCHICAL`) | • `0` = Flat synthesis (dissolves all module boundaries)<br>• `1` = Hierarchical (preserves major module boundaries) | **`SYNTH_HIERARCHICAL = 1`** (`config.mk` line 6) | Essential for multi-core / multi-macro designs. Flat synthesis hides which gates belong to Snitch Cores 0–3 vs `stream_xbar` vs TCDM banks; hierarchical mode preserves module clustering for macro placement. |
| **Ungroup / Keep Threshold** (`SYNTH_MINIMUM_KEEP_SIZE` / `MAX_UNGROUP_SIZE`) | • `0` = Keep every single submodule<br>• `1000` (commented out in `config.mk`)<br>• `10000` (default threshold) | **`10000` gate equivalents** (`Keep modules above estimated size of 10000 gate equivalents`, line 4710) | Small glue modules (<10k gates) were flattened (`FLATTEN` pass, line 4738) so Yosys could optimize across tiny boundaries, while **26 major modules** (tile top, I-cache, 4 regfiles, crossbar, 16 SRAM wrappers) were mapped separately in ABC (lines 4880–4931). |
| **Blacklisted Standard Cells** (`DONT_USE_CELLS`) | Platform-specific list passed to ABC `-dont_use` and OpenROAD Resizer | **`TAPCELL_X1`, `FILLCELL_X1`, `AOI211_X1`, `OAI211_X1`** (line 4878) | `TAPCELL`/`FILLCELL` are physical-only cells. `AOI211_X1` and `OAI211_X1` are excluded on NanGate45 because their dense 4-input pin spacing triggers Metal 1/2 pin-access DRC shorts during Detailed Routing. |
| **ABC Constraints File** (`-constr`) | Custom load/driving-cell constraint file (`ABC_DRIVER_CELL`, `ABC_LOAD_IN_FF`) | **`./objects/.../abc.constr`** (line 4878) | Supplies realistic NanGate45 output pin capacitance and input drive strength assumptions so ABC avoids choosing overly weak drivers on high-fanout nets. |
| **Arithmetic / Adder Mapping** (`ADDER_MAP_FILE`) | • Ripple-carry (small, slow)<br>• Kogge-Stone parallel prefix (`lcu_kogge_stone.v`) + `cells_adders.v` | **`lcu_kogge_stone.v` + `cells_adders.v` + `EXTRACT_FA`** (lines 4819, 4849–4851) | Automatically maps 32-bit Snitch ALU adders into fast Kogge-Stone carry lookahead trees and NanGate45 `FA_X1`/`HA_X1` cells. |
| **Latches & Clock Gating** (`LATCH_MAP_FILE`, `CLKGATE_MAP_FILE`) | • Map latches to cells vs synthesize warnings<br>• Blackbox ICGs vs flatten | **`cells_latch.v` + `cells_clkgate.v`** (blackboxed `CLKGATE_X1..X8`, `CLKGATETST_X1..X8`, lines 4714–4721) | Preserves MemPool's 5,650 transparent latches (I-cache SCM tags) and 66 clock-gating cells safely without introducing clock glitches. |
| **FSM & Resource Sharing** | • `FSM_RECODE` (re-encodes FSM states)<br>• `SHARE` (SAT-based resource sharing) | **Both enabled** (lines 4664, 4687) | Optimizes control-unit state encodings and deduplicates identical arithmetic logic to save standard-cell area. |
| **Post-ABC Netlist Cleanup** | `SPLITNETS`, `OPT_CLEAN`, `HILOMAP`, `INSBUF` | **All active** (lines 4932–4935) | Splits multi-bit buses for OpenDB compatibility, removes dead wires (4,635 unused AXI/scan warnings safely pruned), maps constants, and inserts buffers on feedthroughs (`INSBUF`). |

---

## 3. Summary Decision: Should We Re-Run Synthesis?

**No.** Our Stage 1 netlist (`1_synth.odb`) was speed-mapped with **`abc_speed.script`** at `-D 4000`, preserved all **26 critical hierarchical blocks** and **20 SRAM macros**, protected all **66 clock-gating cells**, avoided NanGate45's problematic `AOI211_X1`/`OAI211_X1` cells, and cleanly passed Stage 2.1 timing (`0.000 ns` WNS/TNS) at `6.8 ns`. Keeping this netlist is optimal.
