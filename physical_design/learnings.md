# MemPool Tile — ASIC PD Learnings, Tool Glossary & Q&A Index

> A living engineering reference of every EDA tool, physical-design concept, trade-off, and Q&A from our MemPool Tile ASIC flow.  
> **Rule:** Every question asked is indexed in the **Q&A Index** with an exact date/timestamp and answered in detail below.  
> **Last Updated:** `2026-12-04 17:34 IST`

---

## 🛠️ EDA Tool Stack Glossary (Tools Mentioned in Our Flow)

| Tool / Engine | Role in ORFS / ASIC Flow | Stage Used | Industry Equivalent (Synopsys / Cadence) | Status in Our Project |
| :--- | :--- | :--- | :--- | :--- |
| **ORFS** (OpenROAD Flow Scripts) | Automated Makefile + Tcl wrapper orchestrating RTL-to-GDSII | All Stages (1–6) | Reference Methodology / Fusion Flow | Active (`openroad/orfs:latest`) |
| **Yosys** (`0.64+post`) | RTL synthesis: parses Verilog, optimizes FSMs/arithmetic, preserves hierarchy (`keep_hierarchy`), outputs gate netlist | Stage 1 (`1_1`, `1_2`) | Design Compiler (Synopsys) / Genus (Cadence) | ✅ Completed (`1_2_yosys.v`) |
| **ABC** (inside Yosys) | Combinational logic optimizer & technology mapper (`abc_speed.script` / `abc_area.script`) targeting `.lib` gates | Stage 1 (`1_2_yosys`) | Design Compiler tech-mapper | ✅ Completed (`-D 4000`) |
| **OpenROAD** (`26Q2-2270`) | Integrated physical design engine running inside a single Tcl/ODB architecture (floorplan through routing/finishing) | Stages 1–6 | Innovus (Cadence) / IC Compiler II / Fusion Compiler (Synopsys) | 🔄 Active (at Stage 2.2) |
| **OpenDB (ODB)** | OpenROAD's unified binary physical+netlist database (`.odb` files passed stage-to-stage) | Stages 1–6 | Milkyway / NDM / OpenAccess | 🔄 Active (`1_synth.odb`, `2_1_floorplan.odb`, `2_2_floorplan_macro.odb`) |
| **OpenSTA (STA)** | Built-in Static Timing Analyzer reading `.sdc` + `.lib` + parasitics (`setRC.tcl`) to compute WNS/TNS/Fmax | Stages 2–6 | PrimeTime (Synopsys) / Tempus (Cadence) | 🔄 Active (`0.000 ns` setup WNS at 6.8 ns) |
| **Resizer (RSZ)** | Inserts tie cells (`LOGIC0_X1`/`LOGIC1_X1`), sizes gates, swaps pins, and buffers long/violating nets (`repair_timing`) | Stages 2, 3, 4, 5 | Physical Optimization / CCOpt / In-Design Opt | ✅ Ran in Stage 2.1 |
| **RTLMP (`rtl_macro_placer`)** | Automatic RTL-hierarchy-aware macro placer that partitions clusters and places SRAM macros | Stage 2.2 | Auto Macro Placer (Innovus / ICC2) | ⚙️ Enabled in config; overridden by manual placement in Step 2.2 |
| **Tapcell** (`tapcell`) | Inserts well-tap (`TAPCELL_X1`) and endcap cells at regular intervals to prevent CMOS latch-up | Stage 2.3 | `addWellTap` / `insert_stdcell_filler` | ⏳ Up Next (Stage 2.3) |
| **PDNGen (`pdngen`)** | Builds Power Distribution Network (VDD/VSS rings, core stripes, macro rings, follow-pin stdcell rails) | Stage 2.4 | Power Planning / `create_pg_mesh` | ⏳ Planned (Stage 2.4) |
| **RePlAce / GPL** | Analytic global standard-cell placer (spreads 138k cells smoothly across core rows avoiding macro blockages) | Stage 3.1 | Global Placement (Innovus / ICC2) | ⏳ Planned (Stage 3) |
| **DPL (OpenDP)** | Detailed placer / legalizer: snaps every standard cell cleanly onto valid placement sites without overlaps | Stage 3.5 | Legalize / `place_opt` | ⏳ Planned (Stage 3) |
| **TritonCTS** | Clock Tree Synthesis: builds balanced H-tree / buffer tree for `clk_i` to minimize clock skew | Stage 4 | `ccopt_design` / `clock_opt` | ⏳ Planned (Stage 4) |
| **FastRoute (GRT)** | Global Router: estimates routing tracks, congestion overflow, and 3D parasitics | Stages 2, 3, 5 | Early Global Route | ⏳ Planned (Stage 5) |
| **TritonRoute (DRT)** | Detailed Router: creates final physical metal polygons and vias while solving DRC rules | Stage 5 | NanoRoute / ZRoute | ⏳ Planned (Stage 5) |
| **KLayout** | Layout viewer & GDSII merger/exporter + physical DRC/stream-out verification | Stage 6 | Calibre / Virtuoso | ⏳ Planned (Stage 6) |

---

## 📚 Concepts & Trade-offs Index

1. `2026-11-28 23:24 IST` — [Hierarchical Synthesis — Keep Size Threshold (`SYNTH_MINIMUM_KEEP_SIZE` / `MAX_UNGROUP_SIZE`)](#concept-1-hierarchical-synthesis--keep-size-threshold)
2. `2026-11-29 00:34 IST` — [SDC Timing Constraints (`mempool_tile_wrap.sdc` / `1_synth.sdc`)](#concept-2-sdc-timing-constraints-mempool_tile_wrapsdc--1_synthsdc)
3. `2026-11-29 01:16 IST` — [Stage 2 Floorplan Sequence & Step 2.1 (`2_1_floorplan`)](#concept-3-stage-2-floorplan-sequence--step-21-2_1_floorplan)
4. `2026-11-29 02:36 IST` — [Step 2.2 Macro Placement GUI Verification (`MPL-0035` & `MPL-0002`)](#concept-4-step-22-macro-placement-gui-verification-mpl-0035--mpl-0002)
5. `2026-11-29 03:20 IST` — [Step 2.3 Tapcell, Endcaps & Row Cutting (`tapcell.tcl`)](#concept-5-step-23-tapcell-endcaps--row-cutting-tapcelltcl)
6. `2026-11-29 03:45 IST` — [Step 2.4 Power Distribution Network (`pdn.tcl` & `grid_strategy-M1-M4-M7.tcl`)](#concept-6-step-24-power-distribution-network-pdntcl--grid_strategy-m1-m4-m7tcl)
7. `2026-11-29 04:05 IST` — [Stage 3 Placement Sequence (`3_1` $\rightarrow$ `3_5`) & Why Global Placement Runs Twice](#concept-7-stage-3-placement-sequence-3_1--3_5--why-global-placement-runs-twice)
8. `2026-11-29 04:09 IST` — [Chapter 3.1: Initial Global Placement (`global_place_skip_io.tcl`)](stage3_placement/chapter_3_1_global_place_skip_io.md)
9. `2026-11-29 04:45 IST` — [Chapter 3.2: I/O Pin Placement (`io_placement.tcl`)](stage3_placement/chapter_3_2_io_placement.md)
10. `2026-11-29 05:00 IST` — [Chapter 3.3: I/O-Aware Global Placement (`global_place.tcl`)](stage3_placement/chapter_3_3_global_place.md)
11. `2026-11-29 05:24 IST` — [Chapter 3.4: Resizing & Timing Repair (`resize.tcl`)](stage3_placement/chapter_3_4_resize.md)
12. `2026-11-29 05:28 IST` — [Chapter 3.5: Detailed Placement & Legalization (`detail_place.tcl`)](stage3_placement/chapter_3_5_detail_place.md)
13. `2026-12-03 21:33 IST` — [Chapter 4.1: Clock Tree Synthesis & Post-CTS Timing Closure (`cts.tcl`)](stage4_cts/chapter_4_1_cts.md)

---

## ❓ User Q&A Index

| ID | Date & Time (IST) | Question Summary | Topic / Stage | Link |
| :--- | :--- | :--- | :--- | :--- |
| **Q1** | `2026-11-29 00:15 IST` | Does skipping `RTLMP` treat the design as non-macro and throw "unconnected port" errors? | Stage 2.2 — Macro Placement | [Go to Q1](#q1-does-skipping-rtlmp-cause-unconnected-macro-ports) |
| **Q2** | `2026-11-29 00:15 IST` | Does `#export FLOORPLAN_DEF` calculate core & die area automatically from the synthesis report? | Stage 2.1 — Floorplan Init | [Go to Q2](#q2-does-floorplan_def-auto-calculate-die-and-core-area) |
| **Q3** | `2026-11-29 00:15 IST` | Do we have the `.sdc` file now, and does the `.sdc` contain die and core area? | Stage 1/2 — Constraints | [Go to Q3](#q3-do-we-have-the-sdc-file-and-does-it-contain-diecore-area) |
| **Q4** | `2026-11-29 00:15 IST` | What exact files go from Stage 1 (Synthesis) as input into Stage 2 (Floorplan)? | Stage 1 $\rightarrow$ Stage 2 Handoff | [Go to Q4](#q4-what-inputs-flow-from-synthesis-into-floorplan) |
| **Q5** | `2026-11-29 00:15 IST` | Why is density/addon only 20% (`0.20`) while industry standard utilization is 75–80%? | Stage 2/3 — Utilization vs Density | [Go to Q5](#q5-why-is-place_density_lb_addon-020-vs-75-80-standard-utilization) |
| **Q6** | `2026-11-29 01:05 IST` | Is there any JSON file in Stage 1 synthesis, and what does every metric in `1_synth.json` mean? | Stage 1 — Synthesis Metrics JSON | [Go to Q6](#q6-is-there-a-json-file-in-synthesis-1_synthjson-explained) |
| **Q7** | `2026-11-29 01:14 IST` | Is `1_synth.json` passed into Floorplan, and which exact files go from Synthesis to Floorplan? | Stage 1 $\rightarrow$ Stage 2 Inputs | [Go to Q7](#q7-is-1_synthjson-given-to-floorplan-and-what-exact-files-go-from-synthesis-to-floorplan) |
| **Q8** | `2026-11-29 01:24 IST` | How is a chip stacked in 3D (substrate, transistors, VDD/GND rails, metal layers), and when do we see each in ORFS? | Architecture / All Stages (2–6) | [Go to Q8](#q8-3d-chip-stack-substrate-transistors-vddgnd-rails--metal-layers) |
| **Q9** | `2026-11-29 01:24 IST` | Why is utilization 10% (`10.04%`), and will the entire final design stay at ~10%? | Stage 2.1 — Die Size & Utilization | [Go to Q9](#q9-why-is-utilization-10-and-will-the-whole-design-stay-10) |
| **Q10** | `2026-11-29 01:24 IST` | How do standard-cell height/width (`0.19 × 1.40 µm`), alternating `N`/`FS` rows, and VDD/GND rails relate? | Stage 2.1 / 2.4 — Rows & Rails | [Go to Q10](#q10-standard-cell-heightwidth-alternating-nfs-rows--vddgnd-rails) |
| **Q11** | `2026-11-29 01:24 IST` | What is a tie cell (`LOGIC0_X1` / `LOGIC1_X1`) and why not wire straight to VDD/GND? | Stage 2.1 — Reliability | [Go to Q11](#q11-what-is-a-tie-cell-logic0_x1--logic1_x1) |
| **Q12** | `2026-11-29 01:24 IST` | Will we revisit Step `2_2_floorplan_macro` if placement/PDN fails, and where is `make_tracks.tcl`? | Stage 2.1 / 2.2 — Flow & Collateral | [Go to Q12](#q12-revisiting-2_2-on-failure--where-to-read-make_trackstcl) |
| **Q13** | `2026-11-29 01:43 IST` | How should we shrink die area from `2000×2000 µm` to a practical, industry-standard size for our design? | Stage 2.1 — Die Sizing & Utilization | [Go to Q13](#q13-practical-die-area-sizing-for-mempool-tile) |
| **Q14** | `2026-11-29 01:46 IST` | How do `make_tracks.tcl` metal pitches (`0.19 × 0.14 µm`) relate to the `0.19 × 1.40 µm` standard-cell grid? | Stage 2.1 — Routing Tracks | [Go to Q14](#q14-make_trackstcl-metal-pitches-vs-standard-cell-grid) |
| **Q15** | `2026-11-29 02:10 IST` | What is pitch, standard-cell dimensions, each layer's track/RC size, how rails differ per layer, and why widths grow upward? | Stage 2.1 / 2.4 — Physical Stack & PDN | [Go to Q15](#q15-pitch-stdcell-dimensions-metal110-stack--why-widths-grow-upward) |
| **Q16** | `2026-11-29 02:18 IST` | Which exact `.tcl` files are used in each Stage 2 Floorplan step (`2_1` through `2_4`)? | Stage 2 — Tcl Script Map | [Go to Q16](#q16-which-tcl-file-runs-in-each-floorplan-step) |
| **Q17** | `2026-11-29 02:22 IST` | Does Step `2_1` draw VDD/VSS railings or only rows, what else happens in `2_1`, and when does PDN (`2_4`) run? | Stage 2.1 / 2.4 — Rows vs. PDN Order | [Go to Q17](#q17-does-2_1-draw-railings-or-only-rows-and-when-does-pdn-run) |
| **Q18** | `2026-11-29 02:23 IST` | What is the exact math behind row count (`699`) and site count (`5,157`), and how does automatic `CORE_UTILIZATION` mode work? | Stage 2.1 — Site & Row Math | [Go to Q18](#q18-exact-math-behind-row-count-699--sites-per-row-5157) |
| **Q19** | `2026-11-29 02:35 IST` | Which script runs Step `2_2` macro placement, and where & why were all 20 SRAM locations/orientations chosen? | Stage 2.2 — Macro Placement | [Go to Q19](#q19-macro-placement-scripts-where--why-every-location-was-chosen) |
| **Q20** | `2026-11-29 03:16 IST` | Decode all terms in the macro placement `.tcl` files (`R0`, `MX`, `MY`, `R90`, `R180`, `-exact`, `halo`, instance paths, etc.). | Stage 2.2 — Tcl & Orientation Reference | [Go to Q20](#q20-decoding-every-term-in-macro-placement-tcl-files-r0-mx-my-etc) |
| **Q21** | `2026-11-29 03:19 IST` | Were the 20 macro `(X, Y)` coordinates mathematically calculated, and why were those exact values chosen? | Stage 2.2 — Coordinate Math | [Go to Q21](#q21-exact-math--constraints-behind-all-20-macro-x-y-coordinates) |
| **Q22** | `2026-11-29 03:26 IST` | What changes visually in `2_3_floorplan_tapcell.odb` in the GUI, and what is `.odb`'s full form? | Stage 2.3 — ODB & GUI Inspection | [Go to Q22](#q22-what-changes-in-2_3_floorplan_tapcellodb--what-odb-stands-for) |
| **Q23** | `2026-11-29 03:31 IST` | Are tapcells (`TAPCELL_X1`) used to give logic `1` (VDD) or logic `0` (VSS) to macros/standard cells? | Stage 2.3 — Tapcell vs. Tie Cell | [Go to Q23](#q23-tapcell-tapcell_x1-vs-tie-cell-logic0_x1logic1_x1) |
| **Q24** | `2026-11-29 03:36 IST` | Why are SRAM `VDD`/`VSS` power pins on `metal4` (skipping `metal1–3`), and how does PDN share metal layers with signals? | Stage 2.4 — SRAM LEF & PDN | [Go to Q24](#q24-why-sram-power-pins-are-on-metal4--how-pdn-shares-metal-layers-with-signals) |
| **Q25** | `2026-11-29 03:36 IST` | Where can we see the `853` tie cells (`LOGIC0_X1`/`LOGIC1_X1`) in the current `2_3` progress? | Stage 2.1 / Stage 3 — Placement Status | [Go to Q25](#q25-where-to-see-the-853-tie-cells-right-now) |
| **Q26** | `2026-11-29 03:44 IST` | Is SRAM power delivered on M4 because M1–M3 are blocked, and who decides which metal layer carries what? | Stage 2.4 / Stage 5 — Layer Assignment | [Go to Q26](#q26-sram-m4-power--who-decides-what-each-metal-layer-does) |
| **Q27** | `2026-11-29 03:44 IST` | Can we manually flip/rotate placed standard cells in OpenROAD (after placement) to reduce violations? | Stage 3 / Stage 5 — Cell Mirroring & ECO | [Go to Q27](#q27-can-you-manually-fliprotate-standard-cells-in-openroad-after-placement) |
| **Q28** | `2026-11-29 03:48 IST` | Why does PDN specifically use `M1`/`M4`/`M7` (stdcells) and `M5`/`M6` (macros), and what is our max routing layer? | Stage 2.4 / Stage 5 — Layer Stack Strategy | [Go to Q28](#q28-why-pdn-uses-m1m4m7--m5m6-and-what-max-layer-we-are-on) |
| **Q29** | `2026-11-29 03:52 IST` | After silicon substrate, does `M1` or `M10` come first, and which layers form the power grid? | Stage 2.4 / Physical Stack Order | [Go to Q29](#q29-physical-layer-order-from-silicon-substrate-to-m10--power-grid-layers) |
| **Q30** | `2026-11-29 03:58 IST` | Is higher resistance in lower layers due to lower thickness/width (opposite at top), and does it cause IR voltage drop? | Stage 2.4 / Stage 6 — Resistance & IR Drop | [Go to Q30](#q30-layer-thicknesswidth-vs-resistance--ir-voltage-drop) |
| **Q31** | `2026-11-29 04:00 IST` | Are the `metal4` channel/corner offsets & `MY`/`R0` macro-grid shifts seen in PDN zoom screenshots normal? | Stage 2.4 — PDN Visual Audit | [Go to Q31](#q31-pdn-visual-audit--why-offset-2-channel-straps--myr0-shifts-look-unaligned) |
| **Q32** | `2026-11-29 04:22 IST` | What do `Bins (262144)`, `Overflow`, `HPWL (um)`, and `Penalty` mean in the `RePlAce` Global Placement log? | Stage 3.1 — Global Placement Logs | [Go to Q32](#q32-decoding-replace-global-placement-logs-bins-overflow-hpwl-penalty) |
| **Q33** | `2026-11-29 04:23 IST` | What do `GPL-0035` pin-density inflation, `0.458` target density, `30.255%` util, `Fixed/Dummy` instances & `512×512` FFT bins mean? | Stage 3.1 — RePlAce Init Numbers | [Go to Q33](#q33-decoding-replace-initialization-metrics-0458-density-30255-util--512512-fft-bins) |
| **Q34** | `2026-11-29 04:38 IST` | What should we inspect in the Step `3.1` (`3_1_place_gp_skip_io.odb`) GUI before running Step `3.2`? | Stage 3.1 — Visual Audit & Next Check | [Go to Q34](#q34-what-to-check-in-the-step-31-gui-before-moving-to-step-32) |
| **Q35** | `2026-11-29 04:45 IST` | Why did toggling `Timing Path` in the GUI throw `exception occurred during rendering: STA-2141`? | GUI / OpenSTA Debugging | [Go to Q35](#q35-why-toggling-timing-path-in-gui-throws-sta-2141-after-read_db) |
| **Q36** | `2026-11-29 04:49 IST` | Why did Step `3.2` fail with `[ERROR PPL-0024]` (`1272` pins vs `893` positions, `712.32 µm`)? | Stage 3.2 — I/O Track Spacing Math | [Go to Q36](#q36-decoding-ppl-0024--why-500-m-only-held-893-pin-slots-instead-of-1785) |
| **Q37** | `2026-11-29 04:56 IST` | What do `PPL-0001..0012` (`1607` slots, `1228 w/sink`, `44 w/o sink`, `820308.50 um` HPWL) mean in Step `3.2`? | Stage 3.2 — Pin Placer Metrics | [Go to Q37](#q37-decoding-ppl-00010012-from-step-32-io-pin-placement) |
| **Q38** | `2026-11-29 05:05 IST` | What does Step `3.3` (`global_place.tcl`) actually do differently from Step `3.1`? | Stage 3.3 — Timing/I/O-Aware GP | [Go to Q38](#q38-what-does-step-33-global_placetcl-actually-do) |
| **Q39** | `2026-11-29 05:05 IST` | Why does Step `3.3` pause at `Iter 292` to print `RSZ` resizing/buffer tables (`Timing-driven iteration 1/2`), and is placement still running? | Stage 3.3 — Timing-Driven RePlAce | [Go to Q39](#q39-why-step-33-pauses-for-rsz-buffer-tables-at-iter-292--is-placement-still-running) |
| **Q40** | `2026-11-29 05:16 IST` | What do Step `3.3`'s `Routability iteration 1..11`, `GRT-0281` (`12368` clk_i pins), `Timing-driven 2/2` (`-7e-11` slack), and `1.75 GB` RAM mean? | Stage 3.3 — Full Run Analysis | [Go to Q40](#q40-decoding-step-33-full-run--routability-loop-11571--10676-grt-0281--70-ps-slack) |
| **Q41** | `2026-11-29 05:26 IST` | After Stage 3 Placement, what exact stages remain in ORFS (`CTS`, `Routing`, `RC Extraction`, `Signoff`, `GDSII`)? | Flow Roadmap — Stages 4–6 | [Go to Q41](#q41-complete-orfs-roadmap-after-stage-3-stages-46) |
| **Q42** | `2026-11-29 05:29 IST` | Why did Step `3.4` (`resize.tcl`) only find `1` slew + `18` cap violations and skip `Repair setup and hold violations`? | Stage 3.4 — Resizer Behavior | [Go to Q42](#q42-why-step-34-found-only-1-slew--18-cap-violations-and-skipped-repair_timing_helper) |
| **Q43** | `2026-11-29 05:35 IST` | How did Step `3.5` (`detail_place.tcl`) legalize `138,140` cells with `0` violations AND end with shorter HPWL than `3_4`? | Stage 3.5 — DPL & DPO Breakdown | [Go to Q43](#q43-decoding-step-35-detailed-placement--100-legalization--net-hpwl-win) |
| **Q44** | `2026-12-03 21:08 IST` | What hidden WNS, Fmax (`259.92 MHz`), Hold (`-0.0353 ns`), and Power (`95.19 mW`) metrics came out of the extracted `3_*.json`/`.rpt` reports? | Stage 3.3–3.5 — Report Extraction | [Go to Q44](#q44-hidden-timing--power-metrics-from-stage-3-rpt--json-reports) |
| **Q45** | `2026-12-03 21:29 IST` | Now that Placement (`3_5`) is complete, is PDN completely done or does anything power-related happen in Stages 4–6? | Stage 2.4 / Stage 6 — PDN & IR Signoff | [Go to Q45](#q45-is-pdn-complete-after-placement-or-does-anything-happen-in-stages-46) |
| **Q46** | `2026-12-04 11:57 IST` | How does Stage 4 (and every ORFS stage) receive data from the previous stage (`load_design`, `$RESULTS_DIR`, `.odb` cascading & `3_place.sdc`)? | ORFS Architecture — Stage Cascading | [Go to Q46](#q46-how-does-stage-4-and-every-orfs-stage-receive-data-from-the-previous-stage) |
| **Q47** | `2026-12-04 12:05 IST` | How do I judge whether Stage 4 `repair_timing` live progress (`Iter 0* -> 110*`, `WNS -0.938 -> -0.735 ns`) is good or stuck? | Stage 4.1 — Reading `repair_timing` Convergence | [Go to Q47](#q47-how-to-judge-live-repair_timing-progress-in-stage-4) |
| **Q48** | `2026-12-04 13:07 IST` | Why did `repair_timing` slow down to an asymptotic crawl (`Iter 1750*`, `-0.387 ns`, still `7,903` Viol Endpts after >1 hr), and how do we diagnose it safely? | Stage 4.1 — Asymptotic Tail & CTS Skew Triage | [Go to Q48](#q48-why-repair_timing-crawled-at-iter-1750-and-how-to-triage-it) |
| **Q49** | `2026-12-04 13:26 IST` | Wait — if we run `SKIP_CTS_REPAIR_TIMING=1`, won't the chip fail timing? What is our actual plan after inspecting it? | Stage 4.1 — Diagnostic Snapshot vs. Final Timing Closure | [Go to Q49](#q49-wait--if-we-skip-timing-repair-wont-the-chip-fail-timing-what-next) |
| **Q50** | `2026-12-04 14:06 IST` | Why did `+2.95 ns` setup margin drop to `-0.94 ns` (`7,903` viols) after CTS? (`16` unbuffered `256`-fanout `AND2_X1` I-cache clock gates) | Stage 4.1 — Root Cause of Post-CTS Skew & DRVs | [Go to Q50](#q50-why-did-our-295-ns-margin-drop-to--094-ns-after-cts-root-cause) |
| **Q51** | `2026-12-04 17:34 IST` | Why and how does the 2-phase CTS flow (`CTS_PHASE1_ONLY=1` $\rightarrow$ `CTS_PHASE2=1`) work, and what steps remain in Stage 4? | Stage 4.1 — 2-Phase CTS Architecture & Wrap-Up | [Go to Q51](#q51-why-and-how-the-2-phase-cts-flow-works--remaining-stage-4-steps) |

---

## Concept 1: Hierarchical Synthesis — Keep Size Threshold

**Timestamp:** `2026-11-28 23:24 IST` *(Log-verified `2026-11-29 00:16 IST`)*  
**Stage:** Stage 1 — Synthesis  
**Variables:** `SYNTH_MINIMUM_KEEP_SIZE` / `MAX_UNGROUP_SIZE`

### What is it?

When `SYNTH_HIERARCHICAL = 1`, Yosys preserves module hierarchy instead of flattening everything into one giant netlist. This threshold decides **which sub-modules stay as separate hierarchical blocks** and **which small sub-modules get dissolved (ungrouped/flattened) into their parent**:

- **`MAX_UNGROUP_SIZE`** — older ORFS/config variable name (commented out in `config.mk` & `config_hier.mk`).
- **`SYNTH_MINIMUM_KEEP_SIZE`** — active ORFS `26Q2` variable checked in `/ORFS/flow/scripts/synth.tcl`.

> Any module below the threshold $\rightarrow$ **flattened** into its parent.  
> Any module at or above the threshold $\rightarrow$ **preserved** as a separate hierarchical module.

### Trade-off Table

| Threshold Value | What Happens | Pros | Cons | Good For |
| --- | --- | --- | --- | --- |
| **Small (100)** | Almost every module stays hierarchical. Many tiny blocks preserved. | Easy to debug, hierarchy readable in reports. | Optimizer can't see across module boundaries $\rightarrow$ **worse timing QoR**. | Early debug, readability. |
| **Medium (1000–5000)** | Only meaningful functional blocks survive. Small glue logic merges up. | **Best balance** — optimizer flattens trivial modules, major blocks (core, cache, crossbar) stay for placement. | Some medium modules may lose identity. | **Production flows with macro placement.** |
| **Large / ORFS Default (10000)** | Only large functional blocks ($\ge 10,000$ gate eq.) survive; small/medium modules merge up. | Strong cross-module timing optimization inside major blocks while still keeping top-level macro groupings. | Sub-modules below 10k get merged into parent. | Large multi-core tiles (`mempool_tile` kept **26 major modules**). |
| **Not set / Flat (`SYNTH_HIERARCHICAL=0`)** | Everything flattened into one single module. | Maximum optimization freedom for ABC/Yosys. | Loses structural hierarchy needed for RTL macro grouping; harder debug. | Small designs, no macros. |

### How It Actually Executed in Our Run

In `/ORFS/flow/scripts/synth.tcl` (captured in [synth_tcl_snippet.tcl](../orfs_config/flow_scripts/synth_tcl_snippet.tcl)):

```tcl
if { [env_var_exists_and_non_empty SYNTH_MINIMUM_KEEP_SIZE] } {
  set ungroup_threshold $::env(SYNTH_MINIMUM_KEEP_SIZE)
  puts "Keep modules above estimated size of $ungroup_threshold gate equivalents"
  convert_liberty_areas
  keep_hierarchy -min_cost $ungroup_threshold
} else {
  keep_hierarchy
}
```

Verified directly in [1_2_yosys.log](stage1_synthesis/artifacts/1_2_yosys.log#L4710-L4723):

```text
Keep modules above estimated size of
      10000 gate equivalents
4. Executing CELLMATCH pass. (match cells)
...
5. Executing KEEP_HIERARCHY pass.
```

Even though `MAX_UNGROUP_SIZE` was commented out in `config.mk`/`config_hier.mk`, ORFS's internal flow default set `SYNTH_MINIMUM_KEEP_SIZE = 10000`. That kept **26 major hierarchical modules** (the tile top, I-cache lookup/array, 4 Snitch regfiles, `stream_xbar`, and all 16 SRAM wrappers) while flattening tiny glue blocks.

---

## Detailed Q&A Log

### Q1: Does skipping `RTLMP` cause unconnected macro ports?

**Timestamp:** `2026-11-29 00:15 IST`  
**Stage:** Stage 2.2 — Macro Placement

**Short Answer:** **No!** Skipping `RTLMP` does **not** leave macro ports unconnected. Netlist connectivity is already finished in Stage 1 Synthesis.

**Senior PD Explanation:**

1. **Connectivity vs. Physical Placement are two completely separate things:**
   - During Stage 1 (`Yosys`), the 20 SRAMs (`16x fakeram45_256x32` + `4x fakeram45_64x64`) are instantiated as **blackboxes** in Verilog and wired up in `1_2_yosys.v` and `1_synth.odb`. Every address, data, clock, and write-enable port is already electrically connected in the netlist.
   - Stage 2.2 (`2_2_floorplan_macro` / `RTLMP`) only decides **physical `(X, Y)` coordinates and orientations (`R0`, `MY`, etc.)** for those 20 big SRAM rectangles on the silicon floorplan.
2. **What WOULD actually fail if you skipped macro placement (or left macros unplaced):**
   - **Global Placement (`RePlAce`) / Detailed Placement:** Hard macros (`isBlock`) must have fixed/placed physical coordinates before standard cells can be placed around them; otherwise placement aborts or places standard cells overlapping with unplaced macros at `(0, 0)`.
   - **PDN Generation (`pdngen`):** You cannot generate VDD/VSS power rings around macros whose coordinates do not exist yet.
3. **What we actually did in Step 2.2:**
   - `RTLMP_FLOW = True` is set in `config.mk` and `config_hier.mk` so ORFS enables macro-placement handling.
   - For final layout control, we bypassed automatic `rtl_macro_placer` and placed all 20 macros **manually** in `openroad -gui` ([2_2_floorplan_macro.tcl](stage2_floorplan/artifacts/2_2_floorplan_macro.tcl)), giving clean mirrored `MY`/`R0` pin-facing channels along the top, bottom, and left-center.

---

### Q2: Does `#export FLOORPLAN_DEF` auto-calculate die and core area?

**Timestamp:** `2026-11-29 00:15 IST`  
**Stage:** Stage 2.1 — Floorplan Initialization

**Short Answer:** **No!** `FLOORPLAN_DEF` does the exact opposite — it loads a **pre-frozen, already-created `.def` file**.

**Senior PD Explanation:**
In ORFS, there are **3 mutually exclusive ways** to initialize the floorplan in Step 2.1 (`2_1_floorplan`):

| Method | Config Variables Used | How Die & Core Size Are Decided |
| :--- | :--- | :--- |
| **1. Explicit Coordinates (What we used)** | `DIE_AREA` + `CORE_AREA` | **Manual exact box.** In `config_hier.mk`, we set `0 0 2000 2000` µm die and `10 10 1990 1990` µm core. |
| **2. Automatic Sizing by Utilization** | `CORE_UTILIZATION` (+ `CORE_ASPECT_RATIO`, `CORE_MARGIN`) | **Auto-calculated from synthesis area!** OpenROAD sums total instance area (`392,938 µm²`) and divides by target utilization (e.g., `50%` $\rightarrow$ `~786k µm²` core) to compute `DIE_AREA`/`CORE_AREA` automatically. |
| **3. Pre-made DEF File** | `FLOORPLAN_DEF = path/to/file.def` | **Frozen import.** Skips coordinate/row creation and directly reads the `DIEAREA`, `ROW`s, and pins from a saved `.def` file. |

**Why `#export FLOORPLAN_DEF` was commented out in our `config.mk` / `config_hier.mk`:**

1. OpenROAD `26Q2` throws a fatal error if both `FLOORPLAN_DEF` and `DIE_AREA`/`CORE_AREA` are active (`Error: Floorplan initialization methods are mutually exclusive, pick one.` — see [debug_log.md](debug_log.md) Entry #10).
2. The old path `./results/.../2_2_floorplan_io.def` came from an older 2022 ORFS flow where Stage 2.2 created an I/O DEF.

---

### Q3: Do we have the `.sdc` file, and does it contain die/core area?

**Timestamp:** `2026-11-29 00:15 IST`  
**Stage:** Stage 1 & Stage 2 — Timing Constraints

**Short Answer:**

- **Do we have the `.sdc` file?** **Yes** — multiple versions are in the repo!
- **Does `.sdc` contain die and core area?** **No, never.**

**Senior PD Explanation:**

1. **What `.sdc` actually is (Synopsys Design Constraints):**
   - `.sdc` is **100% about timing, clocks, and electrical design rules** — zero physical `(X, Y)` coordinates!
   - It defines: `create_clock` (`clk_i` and virtual clock `vclk_i`), `set_clock_latency`, `set_clock_uncertainty`, `set_input_delay` / `set_output_delay`, `set_false_path` (`tile_id_i`), `set_case_analysis` (`scan_enable_i = 0`), `set_max_transition`, and `set_max_fanout`.
   - *(Note: `set_max_area 0` on line 10 of `mempool_tile_wrap.sdc` is just an old logic-synthesis directive saying "try to minimize gate area"; it is NOT a physical die/core bounding box!)*
2. **Where physical geometry lives instead:**
   - Die/Core size $\rightarrow$ `config.mk` / `config_hier.mk` (`DIE_AREA`, `CORE_AREA`) and saved inside `.def` / `.odb`.
   - Cell/Macro dimensions & pin shapes $\rightarrow$ `.lef` files.
3. **Important file note in our workspace:**
   - [`design_source/constraints/mempool_tile.sdc`](../design_source/constraints/mempool_tile.sdc): Clean 59-line reference SDC at `6.8 ns`.
   - [`stage1_synthesis/artifacts/1_synth.sdc`](stage1_synthesis/artifacts/1_synth.sdc) & [`stage2_floorplan/artifacts/2_1_floorplan.sdc`](stage2_floorplan/artifacts/2_1_floorplan.sdc): Active stage SDCs updated to **`6.8000 ns`** (147 MHz).
   - [`orfs_config/mempool_tile_wrap.sdc`](../orfs_config/mempool_tile_wrap.sdc): Original flattened copy in Windows still shows `-period 4` on lines 12 & 16 (whereas on the Ubuntu VM inside `~/ORFS/flow/designs/nangate45/mempool_tile/` we relaxed it to `6.8`). *(We will walk through the entire `.sdc` line-by-line next!)*

---

### Q4: What inputs flow from Synthesis (Stage 1) into Floorplan (Stage 2)?

**Timestamp:** `2026-11-29 00:15 IST`  
**Stage:** Stage 1 $\rightarrow$ Stage 2 Handoff

**Verified Directly from [1_synth.log](stage1_synthesis/artifacts/1_synth.log) and [2_1_floorplan.log](stage2_floorplan/artifacts/2_1_floorplan.log):**

```text
  STAGE 1: Yosys (1_2_yosys)
     Outputs: 1_2_yosys.v (gate netlist) + 1_2_yosys.sdc (copied constraints)
         │
         ▼
  STAGE 1: OpenROAD Link (1_synth)
     Reads:   Nangate45 .lib + fakeram .lib + Tech/Macro .lef + 1_2_yosys.v + 1_2_yosys.sdc
     Runs:    link_design -> eliminate_dead_logic (removed 251 unused insts)
     Outputs: ✅ 1_synth.odb   (linked netlist + LEFs + physical footprint in OpenDB)
              ✅ 1_synth.sdc   (canonicalized SDC timing constraints)
         │
         ▼
  STAGE 2.1: Floorplan Init (2_1_floorplan)
     Reads:   1. 1_synth.odb              (from Stage 1)
              2. 1_synth.sdc              (from Stage 1)
              3. Timing .libs             (NangateOpenCellLibrary_typical.lib + 2 fakeram .libs)
              4. Platform scripts         (setRC.tcl, make_tracks.tcl, fastroute.tcl)
              5. Config variables         (DIE_AREA, CORE_AREA from config_hier.mk)
     Outputs: ✅ 2_1_floorplan.odb + ✅ 2_1_floorplan.sdc
         │
         ▼
  STAGE 2.2: Macro Placement (2_2_floorplan_macro)
     Reads:   2_1_floorplan.odb + 2_1_floorplan.sdc (+ our manual GUI placement)
     Outputs: ✅ 2_2_floorplan_macro.odb + .tcl + .def
         │
         ▼
  STAGE 2.3: Tapcell (UP NEXT)
     Reads:   2_2_floorplan_macro.odb + 2_1_floorplan.sdc
```

---

### Q5: Why is `PLACE_DENSITY_LB_ADDON` `0.20` (20%) while standard utilization is 75–80%?

**Timestamp:** `2026-11-29 00:15 IST`  
**Stage:** Stage 2 / Stage 3 — Core Utilization vs. Placement Density

**Short Answer:** `0.20` (20%) is **NOT** the chip utilization! It is an **extra density bump (`+0.20`) added on top of the floorplan's standard-cell utilization** to prevent cells from spreading too thinly during global placement (`RePlAce`).

**Senior PD Explanation — 3 Numbers People Often Confuse:**

1. **Industry Target Utilization (`CORE_UTILIZATION`) — Typically 60%–75% (not 80% for macro-heavy blocks):**
   - You almost **never start floorplan at 80% utilization** on a complex multi-core tile with 20 SRAM macros and 1,272 pins!
   - Why? Between Stage 2 and Stage 6, OpenROAD needs empty room inside `CORE_AREA` for:
     - **Clock Tree Synthesis (CTS)** buffers/inverters
     - **Setup/Hold fixing & gate upsizing** (`Resizer`)
     - **Tapcells, Endcaps, & Routing channels** around macros
   - Industry rule of thumb:
     - Simple stdcell-only block $\rightarrow$ start at **65%–75%**, finish ~75%–82%.
     - Macro-heavy / congested compute block (like MemPool Tile) $\rightarrow$ start at **45%–65%**, finish ~55%–70%.

2. **What OUR Actual Utilization Is Right Now:**
   - On our exploratory `config_hier.mk` floorplan (`2000 × 2000 µm` = $4\text{ mm}^2$), verified in [2_1_floorplan.json](stage2_floorplan/artifacts/2_1_floorplan.json):
     - **Total utilization** (stdcells + 20 macros) = **`10.04%`** (`0.100443`)
     - **Stdcell utilization** (stdcells in remaining non-macro core area) = **`5.53%`** (`0.0552898`)
     - *Why so low?* Because `config_hier.mk` deliberately made a massive $2 \times 2\text{ mm}$ canvas so RTLMP/manual trials have zero crowding.
   - If we ran the compact `config.mk` (`1000 × 1000 µm` = $1\text{ mm}^2$), total utilization would be **~39.3%** (much closer to a commercial compact chip!).

3. **What `PLACE_DENSITY_LB_ADDON ?= 0.20` Actually Does:**
   - In ORFS, the target density passed to Global Placement (`RePlAce` / `global_placement -density`) is computed roughly as:
     $$\text{Target Placement Density} = \text{Stdcell Utilization} + \text{PLACE\_DENSITY\_LB\_ADDON}$$
   - Think about what happens on our $2 \times 2\text{ mm}$ die where `Stdcell Utilization = 5.53%`:
     - Without `+0.20`: `RePlAce` spreads 138k cells evenly across $3.7\text{ million }\mu\text{m}^2$ at `5.5%` density $\rightarrow$ huge distances between connected gates $\rightarrow$ terrible wirelength and failed timing!
     - With `+0.20`: Target density becomes `~5.5% + 20% = ~25.5%` $\rightarrow$ `RePlAce` pulls connected standard cells into tighter ~25.5%-dense clusters near the cores and SRAM pins, leaving clean open whitespace elsewhere!
   - And on a compact `40%` stdcell-utilization block, `+0.20` gives `40% + 20% = 60%` target density — right inside the commercial sweet spot while avoiding extreme pin congestion right up against macros.

---

## Concept 2: SDC Timing Constraints (`mempool_tile_wrap.sdc` / `1_synth.sdc`)

**Timestamp:** `2026-11-29 00:34 IST`  
**Stage:** Stage 1 & Stage 2–6 — Timing Contract  
**Full Guide:** [SDC_EXPLAINED.md](stage1_synthesis/sdc_explained.md)

### Key Takeaways

- **Zero geometry in `.sdc`:** Contains timing, clocks, slews, fanout limits, and mode tie-offs — never `DIE_AREA` or `CORE_AREA`.

- **Clock (`clk_i`) & Virtual Clock (`vclk_i`):** `6.8000 ns` (`147 MHz`), `80 ps` uncertainty, `70 ps` pre-CTS latency, `40 ps` max clock transition. `vclk_i` has no port because it models external neighboring clocks.
- **Mode & Static Exclusions:** `set_case_analysis 0 [get_ports scan_enable_i]` selects functional mode; `set_false_path -from tile_id_i_*` ignores static tie-off tile ID pins; `set_max_fanout 16` forces buffer trees on high-fanout nets.
- **Senior PD Observation:** Our active ORFS bundle SDC uses `1.2 ns` input delay on `rst_ni` (`vclk_i`) and `0.0 ns` on TCDM/AXI ports (whereas original `DESIGN_SOURCE/constraints/mempool_tile_wrap.sdc` budgeted `0.65T`–`0.85T` for multi-tile boundary links).

---

### Q6: Is there a JSON file in synthesis (`1_synth.json` explained)?

**Timestamp:** `2026-11-29 01:05 IST`  
**Stage:** Stage 1 — Synthesis (`stage1_synthesis/artifacts/1_synth.json`)

**Short Answer:** **Yes!** OpenROAD outputs [1_synth.json](stage1_synthesis/artifacts/1_synth.json) (22 lines) at the end of Stage 1 (`1_synth`), acting as the machine-readable QoR (Quality of Results) scorecard used to track metrics from Synthesis through Signoff.

**Line-by-Line Breakdown:**

| JSON Key | Our Value | What It Means (Senior PD Explanation) |
| :--- | :---: | :--- |
| `synth__design__io` | `1272` | Total top-level ports (`clk_i`, reset, AXI, TCDM, scan) — matches `1,271` I/O delays + `1` clock. |
| `synth__design__nets` | `142812` | Total logical electrical wires connecting cells and macros after `eliminate_dead_logic`. |
| `synth__design__die__area` / `core__area` | `0` / `0` | **Zero in Stage 1!** Synthesis only creates a logical gate netlist — no physical die box exists yet until Stage 2.1 (`2_1_floorplan.json`). |
| `synth__design__instance__count` | `137447` | Total physical instances (`137,427` stdcells + `20` SRAM macros). |
| `synth__design__instance__area` | `392938` | Total silicon gate+macro area ($\mu\text{m}^2$): `205,747` stdcells + `187,191` SRAM macros ($\approx 0.393\text{ mm}^2$). |
| `synth__design__rows` / `sites` | `0` / `0` | Zero in Stage 1 — standard-cell placement rows aren't created until Stage 2.1 (`1,413` rows in `2_1_floorplan.json`). |
| `synth__flow__errors__count` | `0` | **Zero errors** — clean synthesis & OpenROAD database link. |
| `synth__flow__warnings__count` | `1` | Only **1 warning** in OpenROAD link (`STA-0345`: SDC `MOhm` vs Liberty `kOhm` resistance unit scale conversion, auto-handled safely). |

---

### Q7: Is `1_synth.json` given to Floorplan, and what exact files go from Synthesis to Floorplan?

**Timestamp:** `2026-11-29 01:14 IST`  
**Stage:** Stage 1 $\rightarrow$ Stage 2 Handoff

**Short Answer:**

1. **Is `1_synth.json` given to Floorplan?** **No!** `1_synth.json` is strictly a human/dashboard QoR scorecard report. OpenROAD never reads it back as an input.
2. **Which exact files go FROM Synthesis INTO Floorplan (`2_1_floorplan`)?** **Only two files** (verified from [2_1_floorplan.log](stage2_floorplan/artifacts/2_1_floorplan.log#L9-L10)):
   - **`1_synth.odb`** — binary OpenDB database (already holds the linked `1_2_yosys.v` netlist + Tech LEF + NanGate45 cell LEFs + `fakeram45` macro LEFs)
   - **`1_synth.sdc`** — timing constraints

**Why `.v` and `.json` are NOT read directly by Floorplan:**

- `1_2_yosys.v` and `1_2_yosys.sdc` were consumed inside Stage 1's OpenROAD link step (`1_synth`) to build `1_synth.odb` and `1_synth.sdc`.
- `1_synth.json` is output-only (for reporting).
- **What else Floorplan reads alongside those 2 Synthesis outputs:** `.lib` timing libraries (not stored inside `.odb`), `setRC.tcl`, `make_tracks.tcl`, `fastroute.tcl`, and `DIE_AREA`/`CORE_AREA` from `config_hier.mk`.

---

## Concept 3: Stage 2 Floorplan Sequence & Step 2.1 (`2_1_floorplan`)

**Timestamp:** `2026-11-29 01:16 IST`  
**Stage:** Stage 2 — Floorplan (`2_1` $\rightarrow$ `2_4`)

### Full Stage 2 Sub-Stage Sequence in ORFS `26Q2`

1. **Step 2.1 (`2_1_floorplan`)** — Die/Core box, standard-cell rows, metal tracks, tie cells, pre-place timing check. *(Done ✅)*
2. **Step 2.2 (`2_2_floorplan_macro`)** — Macro placement (`RTLMP` or manual `place_macro`) with halos/channels/orientation. *(Placed in GUI ✅)*
3. **Step 2.3 (`2_3_floorplan_tapcell`)** — Well-tap (`TAPCELL_X1`) & endcap cell insertion for latch-up/well-continuity rules. *(Up Next ⏳)*
4. **Step 2.4 (`2_4_floorplan_pdn`)** — Power Distribution Network (`pdngen`: VDD/VSS rings, stripes, stdcell follow-pin rails). *(Planned ⏳)*
*(Note: In ORFS `26Q2`, I/O pin placement moved to Stage 3.2 `3_2_place_iop`!)*

### Key Takeaways from Step 2.1 ([2_1_floorplan.log](stage2_floorplan/artifacts/2_1_floorplan.log))

- **Site Snapping (`IFP-0028`):** Core `(10.0, 10.0)` snapped to `(10.070, 11.200)` because NanGate45 sites are `0.19 × 1.40 µm` (`53 × 0.19 = 10.070`, `8 × 1.40 = 11.200`). Rows alternate `N` and `FS` (flipped) to share VDD/VSS rails.

- **Routing Tracks (`make_tracks.tcl`):** Lays down legal grid lines on `metal1`–`metal10` before any routing begins.
- **Tie Cells (`LOGIC0_X1` / `LOGIC1_X1`):** Inserted `847 + 6 = 853` tie cells so `1'b0`/`1'b1` pins never connect directly to raw VDD/VSS rails (prevents gate-oxide breakdown/ESD damage).
- **Pre-Place Timing (`EST-0027`):** Uses wire-load model estimates (`0.000 ns` setup WNS at `6.8 ns`) since cells are not placed yet.

---

### Q8: 3D Chip Stack (Substrate, Transistors, VDD/GND Rails & Metal Layers)

**Timestamp:** `2026-11-29 01:24 IST`  
**Stage:** Overview across Stages 2–6

**Yes — your mental model is right!** A chip is built **bottom-up** like a multi-story building:

```text
  TOP (Lowest Resistance: thick wide power highways)
  ===================================================================
  [ metal10 / metal9 ]  Thick Core VDD & VSS Power Rings + Main Mesh   <- Stage 2.4 PDN
       ||  (Via8/9)
  [ metal8 / metal7 ]   Intermediate Power Straps & Clock Spine        <- Stage 2.4 / Stage 4
       ||  (Via4..7)
  [ metal6 .. metal4 ]  Long Signal Buses + SRAM Power Hooks           <- Stage 2.4 / Stage 5
       ||  (Via2/3)     (SRAM macro signal pins sit on metal3!)
  [ metal3 / metal2 ]   Medium Inter-Cell Signal Routing               <- Stage 5 Route
       ||  (Via1)
  [ metal1 ]            Horiz. VDD/VSS Follow-Pin Rails + Local Pins   <- Stage 2.4 (rails) + Stage 3/5
       ||  (Contacts)
  -------------------------------------------------------------------
  [ Poly + Active ]     Transistor Gates, Sources, Drains (StdCells    <- Stage 3 StdCells
                        & Tapcells sit in N/FS rows; SRAMs occupy         & Stage 2.2 SRAMs
                        block areas through M1-M4)                        & Stage 2.3 Tapcells
  [ N-Well / P-Sub ]    Silicon Wafer Substrate (transistor body)
  ===================================================================
  BOTTOM (Silicon Wafer)
```

**When you will see each layer in OpenROAD GUI / KLayout:**

- **Stage 2.1:** Die/Core box & empty `N`/`FS` placement rows (`1,413` rows).
- **Stage 2.2:** 20 SRAM macro footprints + `metal3` pins.
- **Stage 2.3:** `TAPCELL_X1` & endcaps placed in the rows (substrate/N-well body ties).
- **Stage 2.4 (`pdn`):** `metal1` VDD/VSS rails + upper `metal4/7/8/9/10` rings & stripes appear!
- **Stage 3 (`place`):** All 138k standard cells snap into the rows between the rails.
- **Stage 5 (`route`):** `metal1`–`metal10` signal wires & vias connect everything.
- **Stage 6 (`finish` / `KLayout`):** Full GDSII 3D polygon stack.

---

### Q9: Why is utilization 10%, and will the whole design stay 10%?

**Timestamp:** `2026-11-29 01:24 IST`  
**Stage:** Stage 2.1 — Die Size & Utilization

- **Why 10.04% right now?** In [2_1_floorplan.json](stage2_floorplan/artifacts/2_1_floorplan.json), `config_hier.mk` sets a massive **`2000 × 2000 µm` (`4 mm²`)** exploratory die:
  $$\frac{206,189\text{ µm}^2\text{ (stdcells)} + 187,191\text{ µm}^2\text{ (20 SRAMs)}}{3,916,440\text{ µm}^2\text{ (Core Area)}} = \mathbf{10.04\%}$$
- **Not just PDN — it's the ENTIRE design!** If we keep `2000 × 2000 µm` through Stage 6, the finished chip will remain around **~11–13% utilization** (rising slightly only from tapcells, CTS buffers, and hold/setup fixes; PDN metal sits *above* rows and doesn't consume stdcell site area).
- **Why we did this & industry standard:** We start on the big `2000 × 2000 µm` canvas so macro placement, PDN, CTS, and routing converge cleanly with zero congestion while learning Stages 2–6. Once clean, you shrink the die toward `config.mk`'s **`1000 × 1000 µm` (`~39.3%`)** or **`~800–850 µm` (`~55–65%`)** for industry silicon-area efficiency!

---

### Q10: Standard-cell height/width, alternating `N`/`FS` rows & VDD/GND rails

**Timestamp:** `2026-11-29 01:24 IST`  
**Stage:** Stage 2.1 / 2.4 — Site Grid & Power Rails

- **NanGate45 Site Size (verified in `2_1_floorplan.log` & `2_2_floorplan_macro.def`):**
  - **Width (1 site):** `0.19 µm` (`380` DBU at `2000 DBU/µm`). Every cell width is an integer multiple of `0.19 µm`.
  - **Height (1 row):** `1.40 µm` (`2800` DBU). **Every standard cell has the exact same `1.40 µm` height!**
- **How height relates to VDD/GND rails:**
  - Every standard cell has a **`VDD` metal1 edge on one side** and a **`VSS (GND)` metal1 edge on the opposite side**.
  - Because all cells share the exact `1.40 µm` height, snapping them into rows aligns all their power edges into continuous horizontal rails.
  - **Why rows alternate `N` (Normal) and `FS` (Flipped South):** `ROW_0 (N)` has `VSS` on bottom / `VDD` on top; `ROW_1 (FS)` flips upside-down so `VDD` is on bottom / `VSS` on top. Adjacent rows **share the same `VDD` or `VSS` metal1 rail**, saving area!

---

### Q11: What is a tie cell (`LOGIC0_X1` / `LOGIC1_X1`)?

**Timestamp:** `2026-11-29 01:24 IST`  
**Stage:** Stage 2.1 — Reliability

- Whenever RTL ties an input pin permanently to constant `0` or `1`, Stage 2.1 inserts protective **`LOGIC0_X1`** (`847` instances) and **`LOGIC1_X1`** (`6` instances) cells instead of shorting transistor gates straight to raw VDD/VSS rails.
- **Why?** Connecting a delicate MOSFET gate oxide directly to the huge VDD/VSS metal grid causes **ESD / plasma-etching antenna damage and oxide breakdown** during fabrication. Tie cells act as safe clamped buffers near the logic.

---

### Q12: Revisiting `2_2` on failure & where to read `make_tracks.tcl`

**Timestamp:** `2026-11-29 01:24 IST`  
**Stage:** Stage 2.1 / 2.2

- **Revisiting `2_2`:** Yes! First we will walk through Step `2_2` (`macro_place.tcl`, `2_2_floorplan_macro.tcl`) right next. And if PDN (`2_4`), Placement (`3`), or Routing (`5`) later hits congestion or DRC errors near SRAMs, we just edit the `(X, Y)` coordinates in `2_2_floorplan_macro.tcl` and re-run from Step `2_2` onward without re-running synthesis.
- **Where `make_tracks.tcl` lives:** Inside the Ubuntu/Docker ORFS container at `/ORFS/flow/platforms/nangate45/make_tracks.tcl` (and `~/ORFS/flow/platforms/nangate45/make_tracks.tcl` on Ubuntu host — not yet copied to Windows).

---

### Q13: Practical Die Area Sizing for MemPool Tile

**Timestamp:** `2026-11-29 01:43 IST`  
**Stage:** Stage 2.1 — Die Sizing & Macro Fit Analysis

**Baseline Active Silicon (`2_1_floorplan.json` + `.lef`):**

- **Stdcells:** `206,189 µm²` (`138,258` instances)
- **20 SRAM Macros:** `187,191 µm²` (`16 × 60.61×169.40 µm` + `4 × 56.05×102.20 µm`)
- **Total Instance Area:** **`393,380 µm²`** ($\approx 0.393\text{ mm}^2$) | **I/O Pins:** `1,272` (left edge only)

**Practical Die Options Compared:**

| Option | Die (`µm × µm`) | Approx Core (`µm²`) | Stage 2.1 Total Util | Stage 2.1 Stdcell Util | Verdict for MemPool Tile |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Current (`config_hier.mk`)** | `2000 × 2000` | `3.92M` | `10.04%` | `5.53%` | Sandbox only — 85–90% wasted silicon |
| **Safe Shrink** | `1200 × 1200` | `~1.39M` | `~28.3%` | `~17.1%` | Very safe routing & wide pin window |
| **Practical Sweet Spot (`config.mk`) ⭐** | **`1000 × 1000`** | **`~959k`** | **`~41.0%`** | **`~26.7%`** | **Best commercial-like balance** (45–48% after CTS/opt; matches `config.mk`) |
| **Aggressive Compact** | `850 × 850` | `~687k` | `~57.2%` | `~41.2%` | Very tight around 20 SRAMs + 1,272 left-edge pins; high DRC risk |

**Why ~41% starting (`1000 × 1000 µm`) is practical here (instead of 70–75%):**

1. Nearly **half (`47.6%`) of active area is 20 hard SRAM macros** requiring `10 µm` halos and `20–40 µm` routing channels.
2. **All `1,272` I/O pins** sit on **one edge (`left:300-800`)**, concentrating heavy crossbar routing near the left edge.
3. **No re-synthesis needed:** Changing `DIE_AREA`/`CORE_AREA` only re-runs Stage 2.1 (`~41 s`) and macro placement (`2_2`) using existing `1_synth.odb`.

---

### Q14: `make_tracks.tcl` Metal Pitches vs. Standard-Cell Grid

**Timestamp:** `2026-11-29 01:46 IST`  
**Stage:** Stage 2.1 — Routing Track Geometry ([make_tracks.tcl](../orfs_config/flow_scripts/make_tracks.tcl))

- **Bottom routing layers (`metal1`–`metal3`) match the cell grid 1:1:**
  - `-x_pitch 0.19` (`-x_offset 0.095`) = **exact 1× NanGate45 site width (`0.19 µm`)**, centered in the middle of each site!
  - `-y_pitch 0.14` (`-y_offset 0.07`) = **exact `1/10` of cell height (`1.40 µm / 10 = 0.14 µm`)**, which is why the NanGate45 site is literally named `FreePDK45_38x28_10R...` (`10R` = **10 horizontal routing tracks per row**)!
- **Middle routing layers (`metal4`–`metal6`):** `0.28 µm` pitch (`2×` vertical track pitch) — wider wires, lower resistance for medium/long signal buses.
- **Upper power/clock layers (`metal7`–`metal8`: `0.8 µm` pitch; `metal9`–`metal10`: `1.6 µm` pitch):** Coarse wide tracks reserved for PDN power rings, straps, and global clock distribution.

---

### Q15: Pitch, StdCell Dimensions, Metal1–10 Stack & Why Widths Grow Upward

**Timestamp:** `2026-11-29 02:10 IST`  
**Stage:** Stage 2.1 / Stage 2.4 — Physical Geometry & Metal Stack

1. **What is Pitch?**
   - **Pitch = center-to-center distance between adjacent parallel wires (or sites)** (`Pitch = Min Width + Min Spacing`). Keeping pins/wires on pitch prevents DRC spacing shorts and ensures vias land cleanly on track intersections.
2. **Standard-Cell Dimensions (`FreePDK45_38x28_10R_NP_162NW_34O`):**
   - **Height = `1.40 µm`** (`2800` DBU) — identical for all single-height standard cells (`10` horizontal `metal1–3` tracks fit per cell height: `10 × 0.14 = 1.40 µm`, hence `10R`).
   - **Width = integer multiple of `0.19 µm`** (`380` DBU site width) depending on logic complexity & drive strength (`X1`, `X2`, `X4`).
3. **Every Metal Layer's Track Pitch, Tech LEF Width & Unit Resistance (`make_tracks.tcl`, `NangateOpenCellLibrary.tech.lef` saved in [nangate45_tech_lef_metals.txt](../orfs_config/flow_scripts/nangate45_tech_lef_metals.txt), & `2_1_floorplan.log`):**

   | Layer | Tech LEF Min Width (`µm`) | Tech LEF Min Spacing (`µm`) | X Pitch (`µm`) | Y Pitch (`µm`) | Unit R (`kΩ/µm`) | Primary Role |
   | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
   | **`metal1`** | `0.07` | `0.065` | `0.19` | `0.14` | `5.43e-3` | Stdcell VDD/VSS horizontal follow-pin rails & internal cell pins |
   | **`metal2`** | `0.07` | `0.07` | `0.19` | `0.14` | `3.57e-3` | Short local cell-to-cell signal routing |
   | **`metal3`** | `0.07` | `0.07` | `0.19` | `0.14` | `3.57e-3` | Local signal routing & SRAM macro signal pins (`metal3`) |
   | **`metal4–6`** | `0.14` | `0.14` | `0.28` | `0.28` | `1.50e-3` | Medium/long signal buses + intermediate power straps (`metal4`) |
   | **`metal7–8`** | *(coarse)* | *(coarse)* | `0.80` | `0.80` | `1.88e-4` | Thick vertical/horizontal power straps (`metal7`) & global clock spine |
   | **`metal9–10`** | *(coarse)* | *(coarse)* | `1.60` | `1.60` | `3.75e-5` | Top core VDD/VSS power rings & main power grid (~145× lower R than M1!) |

4. **Are Power Railings Different Per Layer, and Why Do Widths Increase Upward?**
   - **Railings vs. Mesh:** Standard-cell **`VDD`/`VSS` follow-pin rails exist ONLY on `metal1`** along every `1.40 µm` `N`/`FS` row boundary. Upper layers (`metal4`, `metal7`–`metal10`) instead carry wide **Power Straps / Rings** spaced tens of microns apart, dropping vertical via stacks down to feed `metal1`.
   - **Why widths grow upward (`M1` $\rightarrow$ `M10`):**
     1. **IR Drop & Electromigration:** Narrow `M1` (`5.43e-3 kΩ/µm`) cannot carry chip-wide current across `1000 µm` without huge voltage drop or electromigration failure; wide thick `M9–M10` (`3.75e-5 kΩ/µm`) carry global current cleanly.
     2. **Pin Density vs. Speed:** `M1–M3` must stay skinny (`0.19/0.14 µm` pitch) to squeeze into dense transistor pins; `M4–M6` widen to cut `RC` delay on long cross-chip signal wires.

---

### Q16: Which `.tcl` File Runs in Each Floorplan Step?

**Timestamp:** `2026-11-29 02:18 IST`  
**Stage:** Stage 2 — Complete Tcl Execution Map

ORFS separates **Flow Scripts** (`/ORFS/flow/scripts/*.tcl`, generic flow logic) from **Platform Scripts** (`/ORFS/flow/platforms/nangate45/*.tcl`, NanGate45-specific PDK rules) and **Design Scripts** (`./designs/nangate45/mempool_tile/*.tcl`, our custom overrides):

| Step | Target | Flow Script (`/ORFS/flow/scripts/`) | Platform / Design Tcl Used | Purpose |
| :---: | :--- | :--- | :--- | :--- |
| **2.1** | `2_1_floorplan.odb` | `floorplan.tcl` *(ORFS Stage 2.1)* | `platforms/nangate45/setRC.tcl`, `make_tracks.tcl`, `fastroute.tcl` *(verified in `2_1_floorplan.log`)* | Die/Core box, rows, tracks, RC table, tie cells, pre-place timing |
| **2.2** | `2_2_floorplan_macro.odb` | `macro_place.tcl` + `macro_place_util.tcl` *(auto default)* | **`designs/nangate45/mempool_tile/manual_macro_1000x1000.tcl`** *(our manual override)* | Places all 20 SRAM macros (`MY`/`R0`) cleanly without `rtl_macro_placer` overriding us |
| **2.3** | `2_3_floorplan_tapcell.odb` | `tapcell.tcl` | `platforms/nangate45/tapcell.tcl` (`TAPCELL_TCL`, *verified in `platforms/nangate45/config.mk`*) | Inserts `TAPCELL_X1` well-ties and endcaps across core rows |
| **2.4** | `2_4_floorplan_pdn.odb` | `pdn.tcl` | `platforms/nangate45/grid_strategy-M1-M4-M7.tcl` (`PDN_TCL`, *verified in `platforms/nangate45/config.mk`*) | Builds VDD/VSS rings, power stripes, and `metal1` stdcell rails |

*(Note: `platforms/nangate45/fakeram.tcl` is just a helper/reference script in the PDK folder and is not executed during `make`.)*

---

### Q17: Does `2_1` draw railings or only rows, and when does PDN run?

**Timestamp:** `2026-11-29 02:22 IST`  
**Stage:** Stage 2.1 $\rightarrow$ Stage 2.4 Ordering

1. **No physical metal VDD/VSS railings are drawn in Step `2_1`!**
   - Step `2_1` only lays down the **empty Placement Row Grid (`699` alternating `N`/`FS` rows)** + **invisible Routing Tracks (`make_tracks.tcl`)** — i.e., the *blueprint* showing where cells and future rails will sit.
   - The **actual metal VDD/VSS rails (`metal1` follow-pins) and `metal4/5/6/7` power mesh** are drawn later in **Step `2_4` (`2_4_floorplan_pdn`)** by `pdngen`.
2. **Complete checklist of everything Step `2_1` actually did:**
   - Loaded `.lib` timing files, `1_synth.odb`, `1_synth.sdc`, and `setRC.tcl` wire RC tables.
   - Built `DIE_AREA` (`1000 × 1000 µm`) & `CORE_AREA` (`10.07, 11.20` to `989.90, 989.80`), creating `699 × 5,157` alternating `N`/`FS` sites.
   - Created `metal1`–`metal10` track grids (`make_tracks.tcl`) & Global Route layer rules (`fastroute.tcl`).
   - Inserted **`853` tie cells** (`847 LOGIC0_X1` + `6 LOGIC1_X1`).
   - Ran `repair_timing` pre-place sanity check using wire-load models (`No setup violations found` at `6.8 ns`).
3. **Where PDN (`2_4`) sits in the flow:**
   - PDN is the **final sub-step inside Stage 2 (`2_1` Die/Rows $\rightarrow$ `2_2` Macros $\rightarrow$ `2_3` Tapcells $\rightarrow$ `2_4` PDN)**, right **before** Stage 3 (Standard-Cell Placement).
   - **Why this exact order?** `pdngen` needs macro locations (`2_2`) to build macro power straps (`metal5`/`metal6`) and cut rows (`2_3`) to lay `metal1` rails — and Placement (`Stage 3`) / Routing (`Stage 5`) must see the fixed power grid beforehand so signal wires don't short into VDD/VSS.

---

### Q18: Exact Math Behind Row Count (`699`) & Sites Per Row (`5,157`)

**Timestamp:** `2026-11-29 02:23 IST` *(Updated `2026-11-29 02:35 IST` with Automatic `CORE_UTILIZATION` Mode)*  
**Stage:** Stage 2.1 — Geometry & Site Grid Math

- **Manual Mode (`DIE_AREA` + `CORE_AREA` — what we used):**
  - Row and site counts come **strictly from `CORE_AREA` geometry $\div$ PDK site size** (`0.19 × 1.40 µm`), NOT synthesis directly. Synthesis only guides *you* on how big to choose `DIE_AREA`/`CORE_AREA`.
- **Automatic Mode (`CORE_UTILIZATION` + optional `CORE_ASPECT_RATIO`, `CORE_MARGIN`):**
  - If you do **not** hardcode `DIE_AREA`/`CORE_AREA`, OpenROAD reads the synthesized active silicon area (`393,380 µm²` from `1_synth.odb` + tie cells) and automatically calculates:
    $$\text{CORE\_AREA} = \frac{\text{Total Synthesized Instance Area}}{\text{CORE\_UTILIZATION}}$$
    *(e.g., setting `CORE_UTILIZATION = 50` $\rightarrow$ `CORE_AREA ≈ 786,760 µm²`), adds `CORE_MARGIN` around it for `DIE_AREA`, and **then** divides that auto-generated `CORE_AREA` into rows (`÷ 1.40 µm`) and sites (`÷ 0.19 µm`).*
- **Exact Verified Math (`1000 × 1000 µm`, Core BBox `(10.070, 11.200)` to `(989.900, 989.800)`):**
  - **1 Site Size:** $0.19\text{ µm (W)} \times 1.40\text{ µm (H)} = \mathbf{0.266\ \mu\text{m}^2}$
  - **Rows (Y):** $(989.800 - 11.200) / 1.400 = 978.600 / 1.400 = \mathbf{699\ \text{rows}}$
  - **Sites/Row (X):** $(989.900 - 10.070) / 0.190 = 979.830 / 0.190 = \mathbf{5,157\ \text{sites}}$
  - **Total Sites:** $699 \times 5,157 = \mathbf{3,604,743\ \text{sites}}$
  - **Core Area Check:** $3,604,743 \times 0.266\ \mu\text{m}^2 = \mathbf{958,861.638\ \mu\text{m}^2}$ (matches `IFP-0102` to the exact thousandth of a $\mu\text{m}^2$!)

---

### Q19: Macro Placement Scripts — Where & Why Every Location Was Chosen

**Timestamp:** `2026-11-29 02:35 IST`  
**Stage:** Stage 2.2 — Macro Placement (`2_2_floorplan_macro`)

1. **Which Scripts Are Involved:**
   - **ORFS Automatic Default:** `/ORFS/flow/scripts/macro_place.tcl` $\rightarrow$ `/ORFS/flow/scripts/macro_place_util.tcl` (runs `rtl_macro_placer` even if `MACRO_PLACEMENT_TCL` is set).
   - **Our Manual Override Script (`1000 × 1000 µm`):** [manual_macro_1000x1000.tcl](../orfs_config/manual_macro_1000x1000.tcl) (executed inside `openroad -gui` to generate `2_2_floorplan_macro.odb`, `.tcl`, `.def`).
2. **Where & Why Every Macro Location & Orientation Was Chosen:**
   - **Why `MY` & `R0` Mirroring (`fakeram45_*.lef` discovery):** In `R0`, all `metal3` signal pins of both `fakeram45_256x32` (`60.61 × 169.40 µm`) and `fakeram45_64x64` (`56.05 × 102.20 µm`) sit strictly on the **LEFT edge (`X = 0.000`)**. Pairing **`MY`** (pins on Right) facing **`R0`** (pins on Left) creates shared **`39.90 µm` pin-access highways**, while pinless backs sit **`20.14 µm`** apart (`>= MACRO_PLACE_CHANNEL = 20 20`). Both `MY` and `R0` also match `grid_strategy-M1-M4-M7.tcl`'s `CORE_macro_grid_1` (`metal4→5→6→7` PDN).
   - **16 Data Banks (`gen_banks_0..7` at `Y = 30.80`, `gen_banks_8..15` at `Y = 800.80`):**
     - **Perimeter Top/Bottom Layout:** Keeps the entire central **`~733 × 600 µm`** core wide open for the 4 Snitch cores + `stream_xbar` interconnect.
     - **Clear of `left:300-800` I/O Pins:** Bottom banks end at `Y = 200.20` (`< 300`); Top banks start at `Y = 800.80` (`> 800`).
     - **`19.60 µm` Core Margins & Site Alignment:** Leaves `10 µm` halo + PDN ring space (`30.80 = 22 × 1.40`, `800.80 = 572 × 1.40`, all X coordinates exact multiples of `0.19 µm`).
   - **4 I-Cache Slices (`X = 104.50, 200.45`, `Y = 380.80, 511.00`, `MY`):**
     - **Close to Core Instruction Fetch:** Placed in a tight `2×2` cluster right beside the center cores with **`MY`** pointing pins **Right** directly toward the cores (`39.90 µm` X channel, `28.00 µm` Y gap).
     - **`94.43 µm` Left Gutter (`104.50 - 10.07`):** Keeps a wide open routing highway behind all `1,272` left-edge I/O pins (`left:300-800`) so boundary wires never slam into macro `metal1–metal4` blockages.

---

## Concept 4: Step 2.2 Macro Placement GUI Verification (`MPL-0035` & `MPL-0002`)

**Timestamp:** `2026-11-29 02:36 IST`  
**Stage:** Stage 2.2 — Macro Placement (`2_2_floorplan_macro`)  
**Screenshot:** [step2_2_macro_placement_1000x1000.jpg](stage2_floorplan/images/step2_2_macro_placement_1000x1000.jpg)

- **`[INFO MPL-0035]` Half-Track Snapping (`30.80` $\rightarrow$ `30.870 µm`):** OpenROAD's `place_macro` shifted Y by `+0.07 µm` (`0.070 = metal3 -y_offset` from `make_tracks.tcl`) so even-numbered SRAM pins align squarely onto `0.14 µm` `metal3` tracks.
- **`[WARNING MPL-0002]` (`53 out of ... pins` off-track):** In `fakeram45_256x32.lef`, consecutive pins sit `1.47 µm` apart (`10.5 × 0.14 µm`). That means **half the pins** sit on-grid (`k × 0.14`) while **half** sit at half-grid (`(k + 0.5) × 0.14`). No macro shift can put both halves on `0.14` pitch simultaneously, so `MPL-0002` is completely normal for FakeRAM45 LEFs; Detailed Route (`TritonRoute`) connects them cleanly with short jogs/vias.

---

### Q20: Decoding Every Term in Macro Placement Tcl Files (`R0`, `MX`, `MY`, etc.)

**Timestamp:** `2026-11-29 03:16 IST`  
**Stage:** Stage 2.2 — Macro Placement Syntax & LEF Orientations

#### 1. All 8 LEF/DEF Orientations (Assuming Pins on LEFT Edge in `R0`)

*(Think of `MX` = Mirror across X-axis [vertical flip]; `MY` = Mirror across Y-axis [horizontal left-right flip]!)*

| Orientation | Geometric Meaning | Where Pins Move (for `fakeram45`) | PDN Grid Group (`grid_strategy-M1-M4-M7.tcl`) |
| :---: | :--- | :--- | :--- |
| **`R0`** | Rotate `0°` (default) | **LEFT edge** | `CORE_macro_grid_1` (`M4→M5→M6→M7`) |
| **`MY`** | Mirror across Y-axis (flip Left $\leftrightarrow$ Right) | **RIGHT edge** | `CORE_macro_grid_1` |
| **`MX`** | Mirror across X-axis (flip Top $\leftrightarrow$ Bottom) | **LEFT edge** (upside-down) | `CORE_macro_grid_1` |
| **`R180`** | Rotate `180°` (same as `MX` + `MY`) | **RIGHT edge** (upside-down) | `CORE_macro_grid_1` |
| **`R90`** | Rotate `90°` CCW (`W`/`H` swap!) | **BOTTOM edge** | `CORE_macro_grid_2` (`M4→M6→M7`) |
| **`R270`** | Rotate `270°` CCW (`W`/`H` swap!) | **TOP edge** | `CORE_macro_grid_2` |
| **`MXR90`** | Flip X (`MX`), then rotate `90°` CCW | **TOP edge** (mirrored) | `CORE_macro_grid_2` |
| **`MYR90`** | Flip Y (`MY`), then rotate `90°` CCW | **BOTTOM edge** (mirrored) | `CORE_macro_grid_2` |

#### 2. `place_macro` Flags & Path Terms

- **`-macro_name "i_tile/gen_banks_0__mem_bank/genblk1_sram_instance"`**: Hierarchical OpenDB path (`/` = hierarchy divider; `gen_banks_0__mem_bank` = SystemVerilog `generate` block flattened by Yosys with `__`).

- **`-location {X Y}`**: Always the **lower-left corner `(X_min, Y_min)`** in microns (even when mirrored!).
- **`-exact`** *(optional)*: Forces exact `(X, Y)` coordinates without snapping pins onto track grid (skips the `+0.07 µm` `MPL-0035` auto-shift).
- **`-allow_overlap`** *(optional)*: Allows overlapping macros/halos (debug only).
- **`SYMMETRY X Y R90`** *(in `.lef`)*: Lists legal flips/rotations permitted by the foundry/PDK rules for that macro.
- **`macro_place_util.tcl` RTLMP flags**: `MACRO_PLACE_HALO` (`-halo_width/height`: cell-free buffer around macros), `RTLMP_*_WT` (`area`, `wirelength`, `outline`, `boundary`, `notch` simulated-annealing weights), `place_density_with_lb_addon` (`-target_util`), and `swapMaster` (`MACRO_WRAPPERS`).

---

### Q21: Exact Math & Constraints Behind All 20 Macro `(X, Y)` Coordinates

**Timestamp:** `2026-11-29 03:19 IST`  
**Stage:** Stage 2.2 — Floorplan Geometry Calculation (`1000 × 1000 µm`)

Yes — every `(X, Y)` coordinate in [manual_macro_1000x1000.tcl](../orfs_config/manual_macro_1000x1000.tcl) was solved **backwards from 5 hard PD constraints**:

1. **Grid Alignment:** Every `X` = multiple of `0.19 µm`, every `Y` = multiple of `1.40 µm` so `tapcell` row cuts leave zero fractional-site slivers.
2. **Y Coordinates for Bottom (`30.80`) & Top (`800.80`) Data Banks (`H = 169.40 µm`):**
   - Bottom: `11.20 (core) + 19.60 (halo + PDN ring margin) = 30.80 µm` (`22 × 1.40`) $\rightarrow$ ends at `200.20 µm` (**safely below `left:300-800` I/O pins**).
   - Top: `989.80 (core) - 19.60 - 169.40 = 800.80 µm` (`572 × 1.40`) $\rightarrow$ starts **above `left:300-800` I/O pins**.
3. **X Coordinates for the 8 Data Banks (`W = 60.61 µm`), Working Backwards From Core Right (`989.90 µm`):**
   - Reserve `20.71 µm` right margin $\rightarrow$ Bank 7 right edge = `969.19` $\rightarrow$ `X7 = 908.58`.
   - Step left alternating **`39.90 µm` Pin Channels** (where `MY` pins face `R0` pins) and **`20.14 µm` Back-to-Back Channels** (no signal pins; meets `MACRO_PLACE_CHANNEL = 20 20`):
     `908.58` $\rightarrow$ `808.07` $\rightarrow$ `727.32` $\rightarrow$ `626.81` $\rightarrow$ `546.06` $\rightarrow$ `445.55` $\rightarrow$ `364.80` $\rightarrow$ **`264.29`** (leaving `254.22 µm` on the left!).
4. **4 I-Cache Slices (`56.05 × 102.20 µm`) in That Left `254 µm` Pocket:**
   - Reserve `94.43 µm` open gutter behind the `1,272` left-edge I/O pins $\rightarrow$ Col 1 `X = 104.50` (`550 × 0.19`) $\rightarrow$ `+ 39.90 µm` pin gap $\rightarrow$ Col 2 `X = 200.45` (`1055 × 0.19`, ends at `256.50`, clear of `264.29`).
   - Vertically centered inside `[200.20 .. 800.80]`: `Y = 380.80` (`272 × 1.40`) and `Y = 511.00` (`365 × 1.40`, `28.00 µm` vertical gap).

---

## Concept 5: Step 2.3 Tapcell, Endcaps & Row Cutting (`tapcell.tcl`)

**Timestamp:** `2026-11-29 03:20 IST`  
**Stage:** Stage 2.3 — Tapcell & Endcap Insertion (`2_3_floorplan_tapcell.odb`)  
**Scripts:** [tapcell.tcl](../orfs_config/flow_scripts/tapcell.tcl) + [nangate45_tapcell.tcl](../orfs_config/flow_scripts/nangate45_tapcell.tcl)

```tcl
# /ORFS/flow/platforms/nangate45/tapcell.tcl
tapcell \
  -distance 120 \
  -tapcell_master "TAPCELL_X1" \
  -endcap_master "TAPCELL_X1"
```

- **What Tapcells (`TAPCELL_X1`) Do:** NanGate45 logic cells are *tapless* (they omit substrate/N-well contacts to stay compact). `tapcell` drops physical-only `TAPCELL_X1` cells every **`120 µm`** across rows (max `60 µm` to any transistor) to tie **N-well $\rightarrow$ VDD** and **P-substrate $\rightarrow$ VSS**, preventing **CMOS Latch-Up**.
- **What Row Cutting & Endcaps (`-endcap_master`) Do:** Standard-cell rows initially span continuously across the core, even across macros. `tapcell` automatically cuts rows around all 20 macros (plus halo margins) so logic cells cannot land under SRAMs, and inserts `TAPCELL_X1` endcaps at every row start/end and macro edge to prevent N-well/poly DRC errors.
- **Why `TAPCELL_X1` is in `DONT_USE_CELLS`:** It is a physical-only cell with no signal pins — synthesis/Resizer must never pick it as a logic gate.
- **Make/Manual-Placement Safety Check:** Ensure `2_2_floorplan_macro.odb` has a newer timestamp than `2_1_floorplan.odb` before running `make ... 2_3_floorplan_tapcell.odb`, otherwise Make will trigger `macro_place.tcl` (`rtl_macro_placer`) and overwrite your manual macro placement!

---

### Q22: What changes in `2_3_floorplan_tapcell.odb` & what `.odb` stands for

**Timestamp:** `2026-11-29 03:26 IST`  
**Stage:** Stage 2.3 — Visual Check & Database Format

- **Full Form of `.odb`:** **OpenDB Database** — OpenROAD's unified binary physical+netlist database (stores cell placements, rows, macros, routing tracks, nets, and LEF physical geometry in one fast-loading file).
- **What You See Differently in `2_3_floorplan_tapcell.odb` vs `2_2`:**
  1. **Cut Rows (`ODB-0303`):** The initial `699` rows (`3,604,743` sites) were sliced around the `20` SRAM blocks into **`3,007` row segments** (`2,825,107` legal sites — `779,636` macro-covered sites removed).
  2. **Endcaps (`1,398` cells, `TAP-0004`):** Columns of boundary cells lining row edges.
  3. **Tapcell Columns (`1,932` cells, `TAP-0005`):** When you zoom in on the core area, you see vertical checkerboard columns of tiny `TAPCELL_X1` rectangles spaced every **`120 µm`** across the floorplan.

---

### Q23: Tapcell (`TAPCELL_X1`) vs. Tie Cell (`LOGIC0_X1`/`LOGIC1_X1`)

**Timestamp:** `2026-11-29 03:31 IST`  
**Stage:** Stage 2.3 — Silicon Physics vs. Logic Tie-Offs  
**Screenshots:** [step2_3_tapcell_macro_edge.png](stage2_floorplan/images/step2_3_tapcell_macro_edge.png) & [step2_3_tapcell_zoom.png](stage2_floorplan/images/step2_3_tapcell_zoom.png)

**No — Tapcells do NOT give logic `1` or logic `0` to standard cells or macros!** That is the job of **Tie Cells (`LOGIC0_X1` / `LOGIC1_X1`)**, which were already inserted in Step `2_1`.

| Feature | **Tie Cell** (`LOGIC0_X1`, `LOGIC1_X1`) | **Tapcell** (`TAPCELL_X1` in your GUI zoom) |
| :--- | :--- | :--- |
| **Stage Inserted** | Step `2_1` (`847` + `6` = `853` cells) | Step `2_3` (`1,932` taps + `1,398` endcaps) |
| **Has Signal Pins?** | **Yes** — output pin (`Z`) wired to logic inputs | **No** — zero signal pins! Only `VDD` & `VSS` metal1 tabs |
| **Connects To** | **Gate inputs** of standard cells / macros needing constant `0` or `1` | **Silicon substrate & N-well body** underneath transistors |
| **Problem Solved** | Protects delicate gate oxides from ESD/antenna damage | Clamps N-well (`VDD`) & P-sub (`VSS`) every `120 µm` to prevent **CMOS Latch-Up** |

---

### Q24: Why SRAM power pins are on `metal4` & how PDN shares metal layers with signals

**Timestamp:** `2026-11-29 03:36 IST`  
**Stage:** Stage 2.4 — SRAM Macro Pins & PDN Stack

1. **Why SRAM `VDD`/`VSS` pins are on `metal4` (`fakeram45_256x32.lef` lines 971–1025):**
   - Inside the SRAM macro, `metal1`, `metal2`, and `metal3` are **100% occupied (`OBS`)** by internal bitlines, wordlines, sense-amps, and peripheral decoders.
   - Signal pins emerge along the left perimeter on `metal3`, while `PIN VDD` (`USE POWER`) and `PIN VSS` (`USE GROUND`) are exposed on **`metal4`** across the top roof of the SRAM (`17` vertical stripes per rail in `256x32`), allowing Step `2_4` PDN (`metal5`/`metal6`/`metal7`) to drop power straight down onto the SRAM without colliding with `M1–M3`.
2. **Does PDN use separate layers or the same 10 metal layers?**
   - **Same 10 physical metal layers (`metal1`–`metal10`)!**
   - **Step `2_4` (`pdngen`) routes Power (`VDD`, `1.1 V`) and Ground (`VSS` = `GND`, `0 V`) FIRST** on dedicated stripes (`metal1` rails, `metal4`/`5`/`6`/`7` grid).
   - **Stage 5 (`TritonRoute`) routes Signals AFTER PDN**, treating all PDN metal/vias as keep-out obstacles so signal nets route around them cleanly.

---

### Q25: Where to see the `853` tie cells right now

**Timestamp:** `2026-11-29 03:36 IST`  
**Stage:** Stage 2.1 $\rightarrow$ Stage 3

- Verified in [2_2_floorplan_macro.def](stage2_floorplan/artifacts/2_2_floorplan_macro.def#L1442): tie cells (`LOGIC0_X1`, `LOGIC1_X1`) are currently **`+ UNPLACED`** in Stage 2 (just like the `137,427` logic gates!).
- Right now (`2_3`), only the `20` SRAMs and `3,330` tapcells/endcaps have physical `(X, Y)` boxes on the canvas. You can **query tie cells in Tcl**, and you will **see them physically on the canvas starting in Stage 3 (`place`)**.

---

### Q26: SRAM M4 power & who decides what each metal layer does

**Timestamp:** `2026-11-29 03:44 IST`  
**Stage:** Stage 2.4 / Stage 5 — Layer Governance

1. **SRAM `M1–M3` vs `M4`:** **Yes, 100% correct!** Because `fakeram45` uses `M1–M3` internally (`OBS`), power (`PIN VDD`/`PIN VSS`) is exposed on `metal4`, and PDN delivers current down `M7 → M6 → M5 → M4`.
2. **Who decides which metal layer does what?**
   - **PDK Tech LEF (`NangateOpenCellLibrary.tech.lef`) — Fixed Foundry Rules:** Sets min width, spacing, pitch, and alternating H/V preferred directions.
   - **PDN Strategy (`grid_strategy-M1-M4-M7.tcl`) — PD Engineer / Platform Tcl (Configurable):** Explicitly assigns `metal1` (follow-pins), `metal4`/`metal7` (core stripes), and `metal5`/`metal6` (macro stripes).
   - **Signal & Clock Routers (`TritonCTS` / `FastRoute` / `TritonRoute`) — Automatic within Engineer Bounds (`fastroute.tcl`):** Engineer sets layer min/max & congestion adjustments; the router automatically assigns nets across layers by congestion, wirelength, and RC delay.

---

### Q27: Can you manually flip/rotate standard cells in OpenROAD after placement?

**Timestamp:** `2026-11-29 03:44 IST`  
**Stage:** Stage 3 / Stage 5 — Cell Mirroring & Physical ECO

- **Yes — both automatically and manually!**
- **Which flips are legal on standard cells:** Only **horizontal left $\leftrightarrow$ right flips** that preserve the row's `VDD`/`VSS` power-rail orientation (`R0` $\leftrightarrow$ `MY` on `N` rows; `MX` $\leftrightarrow$ `R180` on `FS` rows). `R90`/`R270` is **illegal** for standard cells because their VDD/VSS rails would short across rows.
- **Why flipping helps:** Mirroring a cell swaps its left/right signal pins closer to its driver/receiver, reducing wire crossings, wirelength, and `M1/M2` pin-access DRC shorts.
- **In OpenROAD:** `detailed_placement` (`optimize_mirroring`) runs this automatically; you can also do manual ECOs via OpenDB Tcl (`$inst setOrient MY`, followed by `check_placement`).

---

## Concept 6: Step 2.4 Power Distribution Network (`pdn.tcl` & `grid_strategy-M1-M4-M7.tcl`)

**Timestamp:** `2026-11-29 03:45 IST`  
**Stage:** Stage 2.4 — Power Grid Synthesis (`2_4_floorplan_pdn.odb`)  
**Scripts:** [pdn.tcl](../orfs_config/flow_scripts/pdn.tcl) + [grid_strategy-M1-M4-M7.tcl](../orfs_config/flow_scripts/grid_strategy-M1-M4-M7.tcl)

1. **`global_connect` (`VDD` / `VSS`):** Verilog cells don't carry power ports, so `add_global_connection` + `global_connect` links every instance's `VDD`/`VDDPE`/`VDDCE` pins to global `VDD` and `VSS`/`VSSE` pins to global `VSS` inside voltage domain `CORE`.
2. **Standard-Cell Grid (`grid`: `M1` $\rightarrow$ `M4` $\rightarrow$ `M7`):**
   - **`-pins {metal7}` (Why no outer core ring?):** Because MemPool Tile is a sub-chip tile macro (not a standalone pad-ring chip), `metal7` stripes act as the top power interface so full-chip integration hooks `metal8/9/10` cleanly from above.
   - **`metal1 -width 0.17 -followpins`:** Draws the actual horizontal `VDD`/`VSS` follow-pin railings right along all **`699` alternating `N`/`FS` row borders** (`1.40 µm` apart)!
   - **`metal4` (`width 0.48 µm`, `pitch 56.0 µm`, `offset 2`):** Vertical core straps feeding `metal1` rails via stacked `via1–via3`.
   - **`metal7` (`width 1.40 µm`, `pitch 30.0 µm`, `offset 2`):** Thick low-resistance horizontal straps feeding `metal4` via stacked `via4–via6`.
3. **Macro Power Grid (`CORE_macro_grid_1` for `{R0 R180 MX MY}`):**
   - Matches all 20 of our `MY`/`R0` SRAM macros cleanly (`halo 2.0 µm`), adding `metal5` + `metal6` (`0.93 µm` wide, `10.0 µm` pitch) straps over each SRAM and dropping vias `metal7 → metal6 → metal5 → metal4` (SRAM power pins).

---

### Q28: Why PDN uses `M1/M4/M7` & `M5/M6`, and what max layer we are on
**Timestamp:** `2026-11-29 03:48 IST`  
**Stage:** Stage 2.4 / Stage 5 — Layer Stack Strategy

1. **Why `M1` + `M4` + `M7` for standard cells (`grid`):**
   * **`M1` (Horiz):** Standard cells have `VDD`/`VSS` pins on `metal1` along row borders.
   * **Why skip `M2`–`M3`?** `M2`–`M3` are thin/high-resistance (`3.57e-3 kΩ/µm`) and are the busiest local gate-pin & SRAM-pin (`metal3`) routing layers — putting wide PDN straps on `M2`–`M3` would block local routing and cause DRC shorts.
   * **`M4` (Vert):** First doubled-width layer (`0.14 µm` min width, `1.50e-3 kΩ/µm`), orthogonal to `M1`.
   * **Why jump to `M7` (Horiz)?** Leaves `M5`–`M6` open across the core for medium/long signals & clocks, while `M7` drops resistance another ~8× (`1.88e-4 kΩ/µm`). Leaves `M8`–`M10` open above the tile for full-chip integration!
2. **Why `M5` + `M6` for SRAM macros (`CORE_macro_grid_1`):**
   * Preserves strict 90° orthogonal crossovers between vertical `M4` SRAM power pins and horizontal `M7` core stripes: **`M4` (Vert) $\rightarrow$ `M5` (Horiz) $\rightarrow$ `M6` (Vert) $\rightarrow$ `M7` (Horiz)**.
3. **Exact Routing Layer Limits & Congestion Adjustments (verified in `platforms/nangate45/config.mk` + [fastroute.tcl](../orfs_config/flow_scripts/fastroute.tcl)):**
   * **Physical PDK Stack:** `10` metal layers (`metal1`–`metal10`). PDN stops at **`metal7`**.
   * **`MIN_ROUTING_LAYER = metal2`:** Signal routing uses **`metal2`–`metal10`**, keeping `metal1` reserved for cell pins & `VDD`/`VSS` follow-pin rails.
   * **`MIN_CLK_ROUTING_LAYER = metal4`:** Clock Tree (`TritonCTS`) routes strictly on **`metal4`–`metal10`** (never `M1–M3`, keeping clock slew sharp & low-R).
   * **`MAX_ROUTING_LAYER = metal10`:** Standalone NanGate45 uses up to **`metal10`** (unlike chip-top-constrained tiles that cap at `M6`/`M8`).
   * **Congestion Adjustments (`fastroute.tcl`):** Reserves **`50%` (`0.5`)** capacity on `metal2–metal3` for dense pin access and **`25%` (`0.25`)** on `metal4–metal10` for PDN & detours.

---

### Q29: Physical layer order from silicon substrate to `M10` & power grid layers
**Timestamp:** `2026-11-29 03:52 IST`  
**Stage:** Stage 2.4 / Physical Stack Order

* **From Silicon Substrate UPWARD (Fabrication Order):**
  1. **Silicon Substrate (`P-sub` / `N-well`)** *(bottom wafer)*
  2. **Transistors (`Active` diffusion + `Poly` gate)**
  3. **Contacts** *(connect transistors up to `M1`)*
  4. **`metal1` (`M1`) comes FIRST!** *(Smallest, thinnest, closest to transistors — NOT `M10`!)*
  5. **`M2` $\rightarrow$ `M3` $\rightarrow$ `M4` $\rightarrow$ `M5` $\rightarrow$ `M6` $\rightarrow$ `M7` $\rightarrow$ `M8` $\rightarrow$ `M9` $\rightarrow$ `metal10` (`M10`) at the VERY TOP** *(thickest, widest, facing package bumps/pads)*.
* **How the Power Grid sits across that stack (Power flows TOP-DOWN):**
  * *(Chip-Top Integration)* `M10` / `M9` / `M8` $\rightarrow$ **`M7`** (`1.40 µm` core power highways of our tile)
  * **To Standard Cells:** `M7` $\xrightarrow{\text{via4–6}}$ **`M4`** (`0.48 µm` vertical straps) $\xrightarrow{\text{via1–3}}$ **`M1`** (`0.17 µm` horizontal follow-pin rails right above transistors!)
  * **To SRAM Macros:** `M7` $\xrightarrow{\text{via6}}$ **`M6`** (`0.93 µm` vertical) $\xrightarrow{\text{via5}}$ **`M5`** (`0.93 µm` horizontal) $\xrightarrow{\text{via4}}$ **`M4`** SRAM power pins

---

### Q30: Layer thickness/width vs. resistance & IR voltage drop
**Timestamp:** `2026-11-29 03:58 IST`  
**Stage:** Stage 2.4 / Stage 6 — Resistance & IR Drop Physics

1. **Yes — Resistance is inversely proportional to BOTH Width ($W$) and Thickness ($T$):**
   $$R = \rho \cdot \frac{L}{W \times T}$$
   * **Lower layers (`M1–M3`)** are thin and narrow (`0.07 µm` min width $\rightarrow$ `M1 = 5.43e-3 kΩ/µm`, `via1–3 = 5 Ω`).
   * **Higher layers (`M7–M10`)** are thick and wide (`M7–8 = 1.88e-4 kΩ/µm`, `M9–10 = 3.75e-5 kΩ/µm` — **145× lower R than M1!**, `via9 = 0.5 Ω`).
2. **Yes — Resistance directly causes IR Voltage Drop ($\Delta V = I \times R$):**
   * Current cannot travel hundreds of microns across thin `M1` without collapsing the `1.1 V` supply!
   * **How our `M7 → M4 → M1` grid prevents IR Drop:** Thick parallel `M7` (`30 µm` pitch) and `M4` (`56 µm` pitch) carry current across the `1000 µm` chip, so any transistor on `M1` (`0.17 µm` wide rail) only pulls current over **`≤ 28 µm`** to the nearest `M4` via drop.
   * **Why IR Drop breaks chips if unchecked:** Reduced effective $V_{\text{DD}}$ (and raised ground bounce on $V_{\text{SS}}$) slows transistors $\rightarrow$ **setup violations & clock skew**, plus high current density on thin wires causes **Electromigration (EM)** failures over time.

---

### Q31: PDN Visual Audit — Why `offset 2`, channel straps & `MY`/`R0` shifts look unaligned
**Timestamp:** `2026-11-29 04:00 IST`  
**Stage:** Stage 2.4 — Visual Inspection (`step2_4_pdn_macro_channel_zoom.png`, `step2_4_pdn_core_corner_zoom.png`)

**Yes — everything in both zoom-in screenshots is 100% normal and driven directly by `grid_strategy-M1-M4-M7.tcl`:**

1. **Core Corner Offset ([step2_4_pdn_core_corner_zoom.png](stage2_floorplan/images/step2_4_pdn_core_corner_zoom.png)):**
   * `metal1` (`-offset {0}`) starts **flush** with the Core left/top boundary (`10.07, 989.80`).
   * `metal4` & `metal7` (`-offset {2}`) intentionally start **`2.0 µm` inside** the Core boundary — so one blue `metal1` rail sits just above the top pink `metal7` strap, and the first vertical `metal4` strap sits `2 µm` inside the left edge!
2. **Macro Channel Straps ([step2_4_pdn_macro_channel_zoom.png](stage2_floorplan/images/step2_4_pdn_macro_channel_zoom.png)):**
   * Core `metal4` straps stop cleanly outside SRAM `2 µm` halos, while narrow cut-row regions between/beside macros get localized `metal4` sub-straps extending slightly to hook onto the nearest horizontal `metal7` highway.
3. **`MY` vs `R0` Macro Grid (`metal5`/`metal6`) Shift:**
   * `-offset {2}` inside `CORE_macro_grid_1` is referenced to each SRAM macro's **local `(0, 0)` origin**, so mirroring `MY` flips which side shows the `2 µm` offset vs remainder — all straps still stay safely over the SRAM's `metal4` pins and hook cleanly into `metal7`.
   * *(Optional electrical proof: `check_power_grid -net VDD` & `-net VSS` in OpenROAD verifies zero floating/disconnected power shapes!)*

---

## Concept 7: Stage 3 Placement Sequence (`3_1` $\rightarrow$ `3_5`) & Why Global Placement Runs Twice

**Timestamp:** `2026-11-29 04:05 IST`  
**Stage:** Stage 3 — Standard-Cell & I/O Pin Placement (`ORFS 26Q2 Makefile` lines 443–469)

1. **`3_1_place_gp_skip_io.odb` (`global_place_skip_io.tcl`):** Initial `RePlAce` global placement **ignoring edge I/O pins** so internal logic spreads naturally relative to the 20 SRAM macros instead of pulling toward unplaced `(0, 0)` pins.
2. **`3_2_place_iop.odb` (`io_placement.tcl`):** Places all **`1,272` I/O pins** inside `PLACE_PINS_ARGS` (`left:300-800`) aligned opposite the internal logic blocks placed in Step 3.1.
3. **`3_3_place_gp.odb` (`global_place.tcl`):** Second `RePlAce` pass **with fixed I/O pins** + `PLACE_DENSITY_LB_ADDON = 0.20` + timing/routability weights.
4. **`3_4_place_resized.odb` (`resize.tcl`):** `Resizer` buffers long nets, fixes `max_fanout 16`/slew/cap, and sizes cells for `6.8 ns` timing using estimated wire parasitics.
5. **`3_5_place_dp.odb` (`detail_place.tcl`) $\rightarrow$ `3_place.odb`:** `OpenDP` snaps every cell cleanly onto legal `0.19 × 1.40 µm` sites inside the `3,007` cut rows (`0` overlaps) and optimizes `R0`/`MY` cell mirroring.

---

### Q32: Decoding `RePlAce` Global Placement Logs (`Bins`, `Overflow`, `HPWL`, `Penalty`)
**Timestamp:** `2026-11-29 04:22 IST`  
**Stage:** Stage 3.1 / 3.3 — Global Placement Convergence Metrics

* **`Number of bins: 262144` (`1.914 × 1.911 µm`):** OpenROAD splits the `979.83 × 978.60 µm` core into a **$512 \times 512$ grid** (`979.83/512 = 1.914 µm`) to measure local cell density in every tiny square.
* **`Iteration`:** Nesterov gradient-descent optimization steps (typically converges in `~350–550` iterations).
* **`Overflow` (`0.9947` $\rightarrow$ `~0.10`):** Fraction of cell area piled over the target density limit inside bins. Starts near `1.0` (cells clustered together) and must drop steadily toward `< 0.10` as cells spread smoothly.
* **`HPWL (um)` (Half-Perimeter Wirelength):** Sum of `(bounding_box_width + height)` across all ~`142,812` nets (e.g., `1.58e6 µm` = `1.58 m` total wire!). Drops first while connected cells attract, then rises gently as `Penalty` forces cells apart out of overlaps.
* **`Penalty` (`1.16e-16` $\rightarrow$ grows exponentially):** Electrostatic repulsion weight balancing wirelength (`HPWL`) vs. spreading (`Overflow`).

---

### Q33: Decoding `RePlAce` initialization metrics (`0.458` density, `30.255%` util & `512×512` FFT bins)
**Timestamp:** `2026-11-29 04:23 IST`  
**Stage:** Stage 3.1 — Global Placement Initialization (`GPL-0001`..`GPL-0051`)

* **`Placement density 0.458` (from `LB 0.31` + `ADDON 0.20`, `-pad_left 0 -pad_right 0`):** Target clustering density is **`45.8%`** (`CELL_PAD_IN_SITES_GLOBAL_PLACEMENT = 0`).
* **`GPL-0035 Pin density area adjust (+20,529.6 µm²)`:** Instead of fixed padding, `RePlAce` virtually inflates pin-heavy cells (`206,189` $\rightarrow$ `226,719 µm²`, ~`+10%`) so dense gates keep routing breathing room.
* **`GPL-0019 Utilization: 30.255%`:** Stdcell-only utilization inside non-macro/non-fixed core space (`226,719 / (958,862 - 209,497) = 30.255%`, whereas `41%` includes the 20 SRAMs).
* **`Movable (138,258)` vs `Fixed (7,966)` vs `Dummy (4,556)`:** Movables = logic + 853 tie cells; Fixed/Dummy = 20 SRAMs + 3,330 taps/endcaps + internal grid-blockage/density tiles representing halos & macro cutouts.
* **`Core center = 138258` + `Conjugate Gradient`:** Drops all 138k cells at core center `(500, 500)` first, solves linear wire-springs (`CG`), then spreads across a power-of-2 **`512 × 512` (`262,144`) 2D FFT** density grid (`ideal_bin_area = 1.640 / 0.458 = 3.580 µm²`).
* **Final Convergence (`GPL-1001..1014`, `107 s` RePlAce / `121 s` total, `640 MB` RAM):**
  * **3-Phase Trajectory:** (1) Iter `0–10` attraction (`HPWL` `-14.15%` to `1.36 m`), (2) Iter `180–390` repulsion expansion (`Overflow` `0.93 -> 0.42`, `HPWL` peaks `2.92 m`), (3) Iter `400–522` clean settling (**`Overflow = 0.0993` `< 0.10`**, `HPWL` relaxes `-3.6%` down to **`2.82 m`**!).
  * **`GPL-1006..1009` Suggested Target Densities:** `0.3362` (90% free area), `0.3782` (80%), `0.6051` (50%) — our `0.4580` sits cleanly in the middle without congestion. (`Final placement area = 226,719 (+0.00%)`; real `Design area = 395,494 µm²`, `41%` util.)

---

### Q34: What to check in the Step 3.1 GUI before moving to Step 3.2
**Timestamp:** `2026-11-29 04:38 IST`  
**Stage:** Stage 3.1 — `3_1_place_gp_skip_io.odb` Visual Signoff

From the full-die screenshot (`step3_1_global_place_skip_io_1000x1000.jpg`):
* **Natural Organic Cloud:** The 138,258 standard cells wrap cleanly around all 4 I-cache SRAMs (`left`) and stream between the top/bottom data-bank channels, leaving deliberate black outer breathing margin (confirming `0.458` clustering rather than sparse edge scattering).
* **GUI Checks Before Step 3.2:**
  1. **Placement Density Heatmap:** Turn on `Heat Maps -> Placement Density` to verify no dark-red hotspots (`>80–90%`) formed in narrow SRAM pin channels.
  2. **Macro Halo & Left I/O Gutter:** Zoom into the `10 µm` halo around any SRAM (especially `MY`/`R0` pin channels and the `...tance0..3` I-cache) to confirm zero cells invade SRAM bodies, and verify standard-cell logic naturally sits near the left edge (`Y ≈ 300–800 µm`) ready to meet incoming I/O pins in Step `3.2`.
  3. **Macro Channel Fill & Overlaps (`Normal` at 3.1):** Notice slight dark-grey density variations (local core/crossbar clustering) and tiny micro-overlaps — overlaps resolve in Step `3.5`, and left-edge pins are placed next in Step `3.2`.

---

### Q35: Why toggling Timing Path in GUI throws STA-2141 after read_db
**Timestamp:** `2026-11-29 04:45 IST`  
**Stage:** Stage 3.1 GUI (`Timing Path` overlay + Density Heatmap Audit)

* **Cause (`STA-2141`):** Running `openroad -gui` followed by only `read_db 3_1_place_gp_skip_io.odb` loads physical geometry and connectivity (`.odb`), **not** Liberty timing libraries (`.lib`), `.sdc` constraints, or parasitics (`setRC.tcl`). Without `.lib` + `.sdc`, OpenSTA cannot compute path arrival/required times, so turning on **Timing Path** in the GUI throws `STA-2141`.
* **Fix (whenever you want Timing Paths or Timing Report in GUI):** Load the `.lib` files, `.odb`, `.sdc`, and `setRC.tcl` together (exact same sequence ORFS scripts run):
  ```tcl
  read_liberty /ORFS/flow/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib
  read_liberty ./designs/nangate45/mempool_tile/fakeram45_256x32.lib
  read_liberty ./designs/nangate45/mempool_tile/fakeram45_64x64.lib
  read_db ./results/nangate45/mempool_tile/hier/3_1_place_gp_skip_io.odb
  read_sdc ./results/nangate45/mempool_tile/hier/2_floorplan.sdc
  source /ORFS/flow/platforms/nangate45/setRC.tcl
  ```
* **Placement Density Heatmap Audit (`step3_1_density_heatmap_1000x1000.jpg`):**
  * Standard cells show calm uniform **cyan/light-green (`~45%`)** across the core and inside the `39.9 µm` SRAM pin channels; narrow `20.14 µm` back-to-back channels stay cool blue (`<30%`); **zero stdcell red hotspots**. (The 20 SRAM rectangles themselves appear dark red purely because hard macros occupy `100%` of their physical silicon footprint.)

---

### Q36: Decoding PPL-0024 — why 500 µm only held 893 pin slots instead of 1785
**Timestamp:** `2026-11-29 04:49 IST`  
**Stage:** Stage 3.2 — `io_placement.tcl` (`place_pins`)

* **The Log Message:**
  * `Using 2 tracks default min distance between IO pins.`
  * `[ERROR PPL-0024] Number of IO pins (1272) exceeds maximum number of available positions (893). Increase the die perimeter from 4000.00um to 712.32um.`
* **Exact Math Behind Every Number:**
  1. `metal5` horizontal track pitch = **`0.28 µm`**.
  2. Our active `left:300-800` window = **`500 µm`** (`1,785` raw tracks).
  3. OpenROAD enforces **`2 tracks` default spacing** between adjacent pins (`2 × 0.28 = 0.56 µm` center-to-center) so signal vias (`via4`/`via5`) and wires don't short at the chip wall $\rightarrow$ $500 / 0.56 \approx \mathbf{893\ \text{legal positions}}$.
  4. Exact boundary length required for `1,272` pins at `0.56 µm` spacing: $1,272 \times 0.56 = \mathbf{712.32\ \mu\text{m}}$ (literally the `712.32um` printed in `PPL-0024`!).
* **Why `2000×2000` didn't hit this vs `1000×1000`:** On `0..2000`, excluding `left:0-300` and `left:800-1000` left `300..800` AND `1000..2000` (`1,500 µm` open). Shrinking to `1000×1000` cut off `1000..2000`, leaving only `500 µm`.
* **Decision — Option 1 (`left:50-950`) Chosen & Why We Rejected Option 2 (2nd Edge) & Option 3 (`1-track` spacing):**
  * **Chose Option 1 (`-exclude left:0-50 -exclude left:950-1000`):** Gives **`900 µm`** of active left wall = $900 / 0.56 \approx \mathbf{1,607\ \text{legal 2-track positions}}$ for `1,272` pins (**`79.2%` occupancy**, **335 spare slots**), preserves `50 µm` corner safety margins, and fits our full `94.43 µm` left gutter cleanly.
  * **Rejected Option 2 (Opening top/bottom/right edges):** `mempool_tile` is a **hierarchical tiled block** meant to be abutted edge-to-edge alongside sibling MemPool tiles inside a larger Group/Cluster! Keeping **top, right, and bottom 100% pin-free** allows multiple tiles to be stacked/tiled tightly together (sharing PDN boundaries cleanly without pin-to-pin collisions or routing detours between adjacent tiles) while routing all `1,272` tile ports cleanly out the dedicated **left** interconnect wall.
  * **Rejected Option 3 (Forcing `1-track` `0.28 µm` spacing):** Packing pins on every adjacent track crowds `via4`/`via5` access and invites DRC spacing shorts along the die wall in Stage 5 routing.

---

### Q37: Decoding PPL-0001..0012 from Step 3.2 I/O Pin Placement
**Timestamp:** `2026-11-29 04:56 IST`  
**Stage:** Stage 3.2 — `3_2_place_iop.odb` Verified Metrics

* **`[INFO PPL-0001] Number of available slots 1607`:** Exact match to our formula `900 µm / (2 tracks × 0.28 µm) = 1,607` legal `metal5` pin slots along `left:50-950` (`79.2%` slot occupancy, `335` spare slots).
* **`[INFO PPL-0003] 1228 w/sink` vs `[INFO PPL-0004] 44 w/o sink`:** `1,228` I/O pins connect to internal standard-cell/macro nets (`3_1` clusters), so Hungarian/bipartite matching puts each pin right opposite its logic. The `44` `w/o sink` pins are top-level ports without internal sink fanout after synthesis (e.g., unused/constant sideband bits pruned by Yosys or unconnected ports); `place_pins` still assigns them legal boundary positions cleanly.
* **`[INFO PPL-0005] Slots per section 200`:** `place_pins` divides the available slots into `200`-slot chunks (`~8` sections across `1,607` slots) for fast Hungarian/bipartite optimization.
* **`[INFO PPL-0012] I/O nets HPWL: 820308.50 um` (`0.82 m`):** Total Manhattan bounding-box wirelength from the left-wall pins to their connected `3_1` cell clusters (`~668 µm` average HPWL per connected I/O net on our `1000×1000 µm` die).

---

### Q38: What does Step 3.3 (global_place.tcl) actually do
**Timestamp:** `2026-11-29 05:05 IST`  
**Stage:** Stage 3.3 — Timing-Driven & I/O-Aware Global Placement

Think of Step **`3.1`** as a **"blind warm-up"** (wirelength-only, ignoring all 1,272 I/O pins and ignoring timing). Now that Step **`3.2`** locked all **1,272 pins** along `left:50-950`, Step **`3.3`** does **4 main jobs**:

1. **Refresh Buffers & Protect Chip Pins (`remove_buffers` + `buffer_ports`):** Strips old blind Yosys buffers *(if timing-driven is active)* and places dedicated **I/O port buffers** right inside the left wall so external nets don't fight internal fanout loads.
2. **Re-Place Cells WITH the 1,272 Fixed Left Pins (`global_placement`):** Unlike `3.1` (`-skip_io`), the 1,272 pins at `X = 0.07 µm` now physically pull their connected AXI/TCDM logic closer to the left wall while SRAMs pull memory banks inward.
3. **Timing-Driven + Routability-Driven Optimization (`-timing_driven`, `-routability_driven`):** Runs incremental `OpenSTA` timing checks mid-placement (pulling critical `6.8 ns` paths closer via slack-based net weighting) and softly inflates cells in any trial-routed congested channels so wires stay routable.
4. **First Wire-Aware Timing & Power Scoreboard (`estimate_parasitics -placement` + `report_metrics`):** Estimates Steiner-tree wire `R`/`C` between placed `(X, Y)` cells and prints our **first real physical WNS, TNS, slew, area, and power report** before Step `3.4` (`resize`) fixes remaining violations and Step `3.5` (`detail_place`) snaps cells cleanly onto rows.

---

### Q39: Why Step 3.3 pauses for RSZ buffer tables at Iter 292 & is placement still running
**Timestamp:** `2026-11-29 05:05 IST`  
**Stage:** Stage 3.3 — Live Timing-Driven `RePlAce` (`GPL-0100` / `RSZ`)

* **Yes — placement IS actively running! Do NOT `Ctrl+C`.**
* **What just happened between `Iter 292` and `final (+1.1% area)`:**
  1. **Pre-GP Prep (`RSZ-0026..0028`):** Stripped `9,376` old Yosys buffers and inserted `1,149` `BUF_X1` port buffers (`525` input + `624` output) behind the left-wall pins (`130,031` movable cells at `0.4500` target density).
  2. **Nesterov Phase (`Iter 0` $\rightarrow$ `292`):** Spread cells cleanly down to `Overflow = 0.632`.
  3. **`[INFO GPL-0100] Timing-driven iteration 1/2, virtual: false` (`Iter 292`):** Because `-timing_driven` is enabled, `RePlAce` temporarily pauses cell movement at `overflow 0.632` and calls **`Resizer` (`RSZ`)** + **`OpenSTA`** inside the placer!
     * **Pass 1 (`Resized 379`, `Inserted 4,828 buffers`, `+1.2%` area):** Fixed `600` slew, `1,615` fanout, `423` cap violations, and `14` long wires.
     * **Pass 2 (`Removed 4,828`, `Inserted 9,125 buffers`, `+1.1%` area):** Re-buffered setup/repair paths across `133,907 -> 0 pins remaining`. Because `virtual: false` (`-keep_resize_below_overflow`), these real gate resizes/buffers are kept in the netlist!
  4. **What runs next before completion:** OpenSTA finishes updating net timing weights (`slack`-based springs) $\rightarrow$ `RePlAce` resumes Nesterov iterations (`293+`) $\rightarrow$ runs **`Timing-driven iteration 2/2`** + **`-routability_driven`** check $\rightarrow$ finishes `< 0.10` overflow $\rightarrow$ prints `report_metrics` and writes `3_3_place_gp.odb`.

---

### Q40: Decoding Step 3.3 full run — routability loop (1.1571 -> 1.0676), GRT-0281 & -70 ps slack
**Timestamp:** `2026-11-29 05:16 IST`  
**Stage:** Stage 3.3 — `3_3_place_gp.odb` Complete Run Signoff

* **Routability Loop (`11` trial FastRoute loops, `Iter 303` $\rightarrow$ `1240`):**
  * `RePlAce` saved a checkpoint at `Iter 303` (`GPL-0038`) and repeatedly ran trial global routing (`FastRoute`) + soft cell inflation in congested tiles, cutting overflowed tiles from **`2,876` (`2.35%`) down to `2,225` (`1.82%`)** (`1.1571` $\rightarrow$ `1.1072` minimum at Iter 8; total overflow `215.44 -> 128.83`). After `Iter 9..11` showed 3 consecutive non-improvements, `RePlAce` reverted cleanly to the `Iter 8` minimum snapshot (`GPL-0055..0057`), ending with final weighted congestion **`1.0676` (`GPL-1005`)** and top-5% tile congestion already `< 1.0` (`0.9905`).
* **`[WARNING GRT-0281] Net clk_i has a large fanout of 12368 terminals.`:**
  * **100% expected before Stage 4 CTS!** Right now all `12,368` flip-flop/SRAM clock pins share one single unbuffered `clk_i` net until **Stage 4 (`TritonCTS`)** builds the balanced clock tree.
* **Timing-Driven `2/2` (`Iter 1368`) & `-7e-11` (`-70 ps`) Slack:**
  * Violations plummeted vs `1/2`: Slew **`600 -> 7`**, Fanout **`1,615 -> 1`**, and Pass `2/2` actually **deleted `1,034` redundant buffers** (`-1,821.30 µm²` / `-0.76%` area saved!). Worst slack held at **`-7e-11 s` (`-70 ps`)** against `6.80 ns` — tiny (~`1%`), ready for Step `3.4` (`resize`) to close `>= 0`.
* **Why `1,751 MB` RAM & `10:22.90` Runtime vs `3_1`'s `640 MB` / `2:01`:**
  * Running `11` trial `FastRoute` global-routing grids + `2` full `OpenSTA`/`Resizer` optimization loops across `135k` nets took `567 s` (`275%` multi-core CPU, well inside our `13.1 GiB` VM RAM + swap). Real silicon area only grew `+379 µm²` (`395,494 -> 395,873 µm²`, **`41%` util**).

---

### Q41: Complete ORFS roadmap after Stage 3 (Stages 4–6)
**Timestamp:** `2026-11-29 05:26 IST`  
**Stage:** Flow Roadmap — Post-Placement (`4_cts` $\rightarrow$ `5_route` $\rightarrow$ `6_finish`)

Yes — you nailed the exact sequence! After Stage 3 Placement (`3_4_resize` $\rightarrow$ `3_5_detail_place`), **3 major stages remain**:

1. **Stage 4 — Clock Tree Synthesis (`cts`):**
   * **`TritonCTS`:** Replaces the single high-fanout `clk_i` net (`12,368` terminals from `GRT-0281`) with a balanced buffer/inverter tree targeting low **clock skew** and fast transition on `MIN_CLK_ROUTING_LAYER = metal4` and above, then runs post-CTS **Setup & Hold timing repair** (`Resizer`) with real propagated clock arrival times + legalizes any new clock buffers (`OpenDP`).
2. **Stage 5 — Routing (`route`):**
   * **Global Routing (`FastRoute` / `GRT`):** Plans 3D track corridors across `metal2..metal10`, resolves congestion, and checks antenna violations.
   * **Detailed Routing (`TritonRoute` / `DRT`):** Draws the actual physical metal wires and vias (`via1`..`via9`) for all ~140k+ nets while fixing every foundry **DRC** (spacing/width/via/short) rule *(longest compute step in the flow)*.
3. **Stage 6 — Finishing, Parasitic Extraction & Signoff (`finish`):**
   * **Filler Cells (`FILLCELL_*`):** Fills remaining row gaps so well/diffusion/density rules are legal everywhere.
   * **RC Extraction + Final Signoff (`OpenSTA` + `PSM`):** Extracts true 3D metal resistance & coupling capacitance (**`.spef`**), runs final **Setup/Hold STA, Power, and IR Drop** signoff checks with real routed wires, and merges stdcells + 20 SRAM GDS macros into the final **`KLayout` GDSII** layout!

---

### Q42: Why Step 3.4 found only 1 slew + 18 cap violations and skipped repair_timing_helper
**Timestamp:** `2026-11-29 05:29 IST`  
**Stage:** Stage 3.4 — `3_4_place_resized.odb` Run Analysis

* **Why almost zero violations remained (`1` slew + `18` cap out of `153,447` nets):**
  * During Step `3.3` (`Timing-driven 1/2` & `2/2`), `RePlAce` ran `Resizer` with `keep_resize_below_overflow = 1` (`virtual: false`). That had already resolved `600 -> 7` slew and `1,615 -> 1` fanout violations *during* placement, so by Step `3.4`, only **`1` instance resize** and **`18` buffers** (`+36` pins, `+29 µm²` area) were needed to hit **0 slew / 0 cap / 0 fanout / 0 floating nets**!
* **Why `Repair setup and hold violations...` did not run:**
  * In ORFS `resize.tcl` (`if { $::env(ENABLE_PLACE_REPAIR_TIMING) }`), `ENABLE_PLACE_REPAIR_TIMING` defaults to `0`, because timing-driven `3_3` already kept timing slack near `0` (`-0.070 ns`) and full setup/hold closure is run after Stage 4 CTS once real propagated clock skew is known (avoiding premature hold buffering before the clock tree exists).

---

### Q43: Decoding Step 3.5 detailed placement — 100% legalization & net HPWL win
**Timestamp:** `2026-11-29 05:35 IST`  
**Stage:** Stage 3.5 — `3_5_place_dp.odb` Final Stage 3 Signoff

* **1. `detailed_placement` (`OpenDP`, `3.63 s`):** Snapped all **`138,140` movable cells** onto `0.19 × 1.40 µm` rows with **`100.00%` diamond-move success** (`0` failures, `0` rip-ups), moving cells an average of only **`0.9 µm`** (`max 32.5 µm`). Row snapping temporarily nudged HPWL `+3%` (`3,214,635.4` $\rightarrow$ `3,321,343.5 µm`).
* **2. `improve_placement -max_displacement "5 1"` (`DPO`, `73 s`):** Reclaimed **`-3.3%` HPWL** (`3,321,343.5` $\rightarrow$ **`3,210,947.5 µm`**) via:
  * Independent set matching (`-0.13%`), global swaps (`-1.45%`), vertical swaps (`-0.19%`), cell reordering (`-0.10%`), random improver (`-0.5969%` across `2.76M` trials), and **`46,274` cell flips (`-0.87%`)** — all while maintaining **`0` wrong-region / alignment / overlap / spacing violations** (`DPL-0311..0315`).
* **3. `optimize_mirroring` + `FLW-0012`:** Mirrored **`5,337` instances** (`3,210,947.5` $\rightarrow$ **`3,210,299.5 µm`**, literally **`-4,336 µm` shorter than pre-legalized `3_4`!**), verified **`0` placement violations (`FLW-0012`)**, Area **`395,902 µm²` (`41%` util)**, **`2:58.36` (`178 s`)**, **`1,147 MB` RAM**, SHA1 `bffdb51a2116ac0771e1`.

---

### Q44: Hidden timing & power metrics from Stage 3 rpt & json reports
**Timestamp:** `2026-12-03 21:08 IST`  
**Stage:** Stage 3.3–3.5 (`3_*.json` + `3_*.rpt` Extracted Signoff)

* **Setup Already Closed (`0.00 ns` WNS / `0.00 ns` TNS) From `3_3` Onward:** Even though mid-GP `Iter 292`/`1368` showed `-70 ps`, final `3_3` convergence + `estimate_parasitics` closed setup cleanly to **`0.00 ns`** (`Fmax = 258.69 MHz`), improving further in `3_5` to **`Fmax = 259.92 MHz` (`period_min = 3.85 ns`)** after `DPO` + `mirroring`! Critical reg-to-reg path: I-cache `data_req_q_reg_addr__29_` $\rightarrow$ `clk_en_reg` (`DLL_X1` negative latch) arriving in `1.2023 ns` using `1.21 ns` time borrow (of `3.35 ns` max).
* **Zero DRVs (`3_4` & `3_5`):** `0` `max_slew`, `0` `max_cap`, `0` `max_fanout`, `0` floating nets/pins.
* **Why `351` Pre-CTS Hold Violations Exist (`-0.0353 ns` WNS):** Strictly caused by `0.080 ns` pre-CTS `clock_uncertainty` exceeding fast latch/flop-to-SRAM paths while clock is still ideal (`0` skew) — e.g., `clk_en_reg (DLL_X1) -> U2` (`-0.04 ns`) and `i_refill.response_data_reg_45_ -> fakeram45_64x64/wd_in[45]` (`-0.03 ns`). Fixed after Stage 4 CTS.
* **Total Power (`95.19 mW` at `3_5`):** Switching power rose from `13.19 mW` (`2_1` pre-place wire-load) to `29.51 mW` once real placed wire capacitance entered STA (`Sequential 18.6 mW` / `19.6%`, `Combinational 45.9 mW` / `48.2%`, `20 SRAM Macros 30.6 mW` / `32.2%`).

---

### Q45: Is PDN complete after placement or does anything happen in Stages 4–6
**Timestamp:** `2026-12-03 21:29 IST`  
**Stage:** Stage 2.4 / Stage 3.5 $\rightarrow$ Stage 6 (`PDN` & `PSM`)

* **Yes — physical PDN mesh building is 100% DONE!**
  1. Stage `2.4` built the full `VDD`/`VSS` grid (`metal1` follow-pins, `metal4` vertical straps, `metal7` horizontal highways, plus `CORE_macro_grid_1` `metal5`/`metal6` $\rightarrow$ `metal4` on all 20 SRAMs), and `check_power_grid` verified zero floating islands (`PSM-0040`).
  2. Step `3.5` (`detailed_placement`) snapped every standard cell + buffer onto those live `metal1` follow-pin rails with matching `N`/`FS` polarity. Future CTS clock buffers (Stage 4) and optimization buffers (Stage 5) also snap straight onto the same pre-built `metal1` rails — PDN is **never re-run**.
* **Two power/rail steps that happen later in Stage 6 (`finish`):**
  1. **Filler cells (`FILLCELL_*`):** Fill remaining empty row gaps after routing so N-well and `M1` power rails are physically continuous across every row.
  2. **Final IR-Drop Analysis (`PSM`):** With real switching currents & routed parasitics present, Stage 6 runs static IR-drop verification (`VDD` droop / `VSS` bounce) across the finished grid.

---

### Q46: How does Stage 4 (and every ORFS stage) receive data from the previous stage?
* **Date / Time:** `2026-12-04 11:57 IST` | **Topic:** ORFS Architecture — Stage Cascading (`load_design`, `$RESULTS_DIR`, `Makefile` handoff)
* **The Observation:** Inside `cts.tcl`, line 5 just says `load_design 3_place.odb 3_place.sdc` with no explicit path, and there is no obvious mention of Stage `3_5` inside `cts.tcl`.
* **How the Cascading Chain Works (Two Mechanisms Together):**
  1. **`Makefile` Stage-Boundary Handoff Copies:** When you ask `make` for `results/nangate45/mempool_tile/hier/4_1_cts.odb`, `Makefile` first resolves its prerequisites — copying the last placement snapshot `3_5_place_dp.odb` $\rightarrow$ `3_place.odb` (and earlier `2_1_floorplan.sdc` $\rightarrow$ `2_floorplan.sdc` $\rightarrow$ `3_place.sdc`).
  2. **`load_design` Inside `$::env(SCRIPTS_DIR)/load.tcl`:** Reads `$::env(LIB_FILES)` (`.lib` timing/power models via `read_liberty`), sets RC parasitics (`setRC.tcl`), and prepends **`$::env(RESULTS_DIR)`** (set by `Makefile` from `PLATFORM=nangate45`, `DESIGN_NICKNAME=mempool_tile`, `FLOW_VARIANT=hier` $\rightarrow$ `./results/nangate45/mempool_tile/hier/`) to load `3_place.odb` and `3_place.sdc`.
  3. **Cumulative `.odb` Snapshot:** An OpenDB `.odb` file is not a diff — every stage saves the *entire* design state so far (netlist + 20 placed SRAMs + 3,007 cut rows + 3,330 tap/endcap cells + PDN grid + 1,272 fixed pins + 138,140 legalized cells). Each stage reads the previous `.odb`, mutates it in memory, and writes the next `.odb` (`1_synth` $\rightarrow$ `2_floorplan` $\rightarrow$ `3_place` $\rightarrow$ `4_cts` $\rightarrow$ `5_route` $\rightarrow$ `6_final`).

---

### Q47: How to judge live `repair_timing` progress in Stage 4?
* **Date / Time:** `2026-12-04 12:05 IST` | **Topic:** Stage 4.1 — Reading `repair_timing` Convergence (`WNS`, `EnTNS`, Endpoint Rotation)
* **Live Observed Data (`Iter 0* -> 110*`):**
  * `WNS`: **`-0.938` $\rightarrow$ `-0.735 ns`** (`+203 ps` recovered monotonically).
  * `EnTNS`: **`-3749.4` $\rightarrow$ `-3116.2 ns`** (`633.2 ns` / ~17% cleared); `StTNS`: `-2848.2` $\rightarrow$ `-2350.1 ns`.
  * Moves: `107` gates upsized (`SizeUpMove`), `2` buffers removed (`UnbufferMove`), **`+0.0%` area overhead**.
  * **Endpoint Rotation:** Worst endpoint actively shifts across blocks (`cores_0/sb_q_reg_21_` $\rightarrow$ `cores_3/pc_q_reg_26_` $\rightarrow$ `banks_9/amo_operand_b_q_reg_3_` $\rightarrow$ `core_mux_2/mem_q_reg_0__2_` $\rightarrow$ `cores_1/pc_q_reg_5_`), proving Resizer is resolving each bottleneck rather than failing on one impossible path.
* **Healthy vs. Stuck Criteria:**
  * **Healthy (current state):** Monotonic improvement in both `WNS` and `EnTNS` every 10 iterations + rotating `Worst St/EnPt` + low area growth. Since `-repair_tns 100` repairs all `7,903` endpoints before starting Hold repair, runtime will be several minutes — let it continue.
  * **Stuck / Oscillation Red Flag (do NOT confuse with slow progress):** High iteration counts where `Resized Gates` jumps and rolls back to the exact same `WNS`/`EnTNS` while only `Pin Swaps` climbs (`51 -> 52 -> 53`).

---

### Q48: Why `repair_timing` crawled at `Iter 1750*` and how to triage it?
* **Date / Time:** `2026-12-04 13:07 IST` | **Topic:** Stage 4.1 — Asymptotic Tail & CTS Skew Triage (`7,903` Viol Endpts)
* **Observed Symptom (`13:07 IST`, >1 hr runtime):**
  * `Iter 1070* -> 1750*` (`680` iterations): `WNS` crept only `-0.459 -> -0.387 ns` (`EnTNS -1985.2 -> -1612.7 ns`), **`Viol Endpts` stayed locked at `7,903`**, and the last `200` iters (`1550* -> 1750*`) gained only `12 ps` (`~0.06 ps/iter`) with rollbacks appearing (`-0.393 -> -0.410 -> -0.392`).
* **Why This Happens:**
  1. Stage `3.5` (`3_detailed_place.rpt`) had **`+2.95 ns` setup margin** (`period_min = 3.85 ns` on a `6.80 ns` clock). Losing ~`3.89 ns` right after `TritonCTS` points to large **propagated clock skew / insertion-latency mismatch** (e.g., `clk_i` macro tree w/ `48` delay buffers vs. 8-level `clk_i_regs` vs. `68` depth-2 gated I-cache sub-trees vs. virtual `vclk_i`).
  2. Trying to compensate clock-tree skew using *data-path* gate upsizing across `7,903` endpoints (`-repair_tns 100`) forces OpenSTA to re-evaluate the entire 142k-cell graph per move for diminishing picosecond gains.
* **Safe Triage Workflow:**
  * Run a ~40-second snapshot (`CTS_SNAPSHOTS=1 SKIP_CTS_REPAIR_TIMING=1`) to save `4_1_pre_repair_hold_setup.odb` / `4_1_cts.odb` without running the slow repair loop, then run `report_clock_skew`, `report_clock_latency`, and `report_checks -path_delay max -fields {slew cap input_pins nets}` to pinpoint the true root cause of the `-0.938 ns` post-CTS drop.

---

### Q49: Wait — if we skip timing repair, won't the chip fail timing? What next?
* **Date / Time:** `2026-12-04 13:26 IST` | **Topic:** Stage 4.1 — Diagnostic Snapshot vs. Final Timing Closure
* **Answer:** **We will NEVER move on to Stage 5/6 with timing repair skipped!** You are 100% right that a chip with unfixed hold (`351+` violations) or setup (`-0.938 ns`) cannot work on silicon.
* **`SKIP_CTS_REPAIR_TIMING=1` is ONLY a temporary 40-second microscope:** Right now `repair_timing` runs blind inside a black box for hours, so we cannot even see `report_clock_skew` or the failing path. Running once with `SKIP_CTS_REPAIR_TIMING=1` prints the post-CTS report (`report_metrics 4`) in ~40 s.
* **Three concrete next steps once we see that 40-second report (before re-running timing repair cleanly):**
  1. **Fix any CTS skew/buffer root cause first** (e.g., `CTS_BUF_LIST` drive strength, automatic sink clustering by omitting fixed clustering args as `[INFO CTS-0205]` noted, or latency balancing between `clk_i` macros and `clk_i_regs`) so the post-CTS setup jump shrinks at the source.
  2. **Check virtual clock `vclk_i` latency** (`0.07 ns` in SDC vs. propagated `clk_i` tree delay) so fake I/O skew isn't inflating the violation count.
  3. **Re-run Stage 4 with `repair_timing` ENABLED** (and tuned if needed via `SETUP_REPAIR_TNS` / clean CTS) so BOTH **Setup (`WNS >= 0.00 ns`)** and **Hold (`0` violations)** are fully closed and legalized (`detailed_placement`) before entering Stage 5 Routing!

---

### Q50: Why did our `+2.95 ns` margin drop to `-0.94 ns` after CTS? (Root Cause)
* **Date / Time:** `2026-12-04 14:06 IST` | **Topic:** Stage 4.1 — Root Cause of Post-CTS Skew & DRVs (`16` unbuffered `gen_latch_i_clk_gate` nets)
* **What `4_cts_final.rpt` Proved:**
  * Even after CTS, `period_min = 3.87 ns` (`258.51 MHz`) — our core logic STILL has `~2.93 ns` of frequency headroom on `6.80 ns`.
  * **100% of our post-CTS shock** (`-0.94 ns` Setup WNS across `7,903` endpoints, `-0.63 ns` Hold WNS across `4,895` endpoints, `1.31 ns` clock skew, and ALL `16` max_slew / max_cap / max_fanout violations) traces to **16 unbuffered I-cache prefetcher clock-gate nets**:
    `gen_prefetcher_{0..3}__i_snitch_icache_l0.gen_array_{0..3}__gen_latch_i_clk_gate.U2/ZN` (`AND2_X1`).
  * Unlike `i_lookup` (`64` `CG_Inst` nets driven directly by `clk_i`, which `TritonCTS` buffered), these `16` `AND2_X1` gates sit downstream of **`i_clk_inv` (`INV_X1` cloned by `repair_clock_inverters`)**. `TritonCTS` stopped at the inverter, leaving each tiny `AND2_X1` driving **`256` `DLH_X1` latches (`414–435 fF` cap vs. `60.58 fF` limit, `0.87–0.91 ns` slew vs. `0.20 ns` limit)**.
  * Result: `+0.82 ns` cell delay + `+0.31 ns` wire delay = **`+1.13 ns` late arrival** on launch latches (causing `-0.94 ns` setup WNS) and **`+0.60 ns` late capture** on hold paths (`-0.63 ns` hold WNS).
* **Next Step:** Buffer those 16 `U2/ZN` nets (via `CTS` config or `POST_CTS` / `PRE_CTS` `repair_design` / clock tree check) and **re-run Stage 4 with `repair_timing` ENABLED**.

---

### Q51: Why and how the 2-phase CTS flow works (& remaining Stage 4 steps)
* **Date / Time:** `2026-12-04 17:34 IST` | **Topic:** Stage 4.1 — 2-Phase CTS Architecture (`CTS_PHASE1_ONLY` / `CTS_PHASE2`) & Wrap-Up
* **Why 2 Phases Are Needed:**
  1. Primary `TritonCTS` stops at cloned `i_clk_inv` (`INV_X1`) cells and skips the `16` downstream `gen_latch_i_clk_gate.U2/ZN` nets (`256` latch sinks each). Calling `clock_tree_synthesis -clk_nets ... -dont_use_dummy_load` buffers all `16` cleanly in `12.94 s` (cutting Setup TNS `-3749.36 -> -15.28 ns`).
  2. Calling `clock_tree_synthesis` **twice inside the same OpenROAD process** throws `[ERROR CTS-0065]` (*"Normalized values in the LUT should be in the range [1, 1023]"*) because `TritonCTS`'s internal LUT state isn't reset between calls. And spawning a child process inside one `flow.sh` run would get `4_1_cts.json` overwritten by the parent's `-metrics` flag on exit.
* **How the 2 Phases Work (`orfs_config/flow_scripts/cts.tcl` + `extra_cts.tcl`):**
  * **Phase 1 (`CTS_PHASE1_ONLY=1`):** Loads `3_place.odb`, runs `repair_clock_inverters` + main `clock_tree_synthesis` (`70` trees) + Pass 1 `detailed_placement` $\rightarrow$ saves **`4_0_cts_main.odb` / `4_0_cts_main.sdc`** and exits cleanly without generating `4_1_cts.odb`.
  * **Phase 2 (`CTS_PHASE2=1`):** Starts a fresh OpenROAD process, loads `4_0_cts_main.odb` / `.sdc`, runs `extra_cts.tcl` (`16` latch trees with `-dont_use_dummy_load`), legalizes Pass 1, runs **full `repair_timing_helper`** (Setup + Hold), legalizes Pass 2 (`check_placement -verbose`), runs `report_metrics 4 "cts final"`, and writes genuine `4_1_cts.odb`, `4_cts.sdc`, `4_1_cts.json`, `4_cts_final.rpt`, and `4_1_cts.log`.
* **What Remains in Stage 4:** `4_1_cts.odb` is the **only** compute sub-step in ORFS Stage 4 (`cts`). After Phase 2 finishes: extract `4_*` reports/logs, visually inspect `4_1_cts.odb` in `openroad -gui` (clock tree + timing + density screenshots), and hand off `4_cts.odb` into Stage 5 Routing (`5_1_grt` $\rightarrow$ `5_2_route` $\rightarrow$ `5_3_fillcell`).

### Q52: Why does OpenROAD GUI need `.lib`, `.sdc`, and `setRC.tcl` alongside a single `.odb` file?
* **Date / Time:** `2026-12-05 12:56 IST` | **Topic:** OpenDB Architecture — What `.odb` Stores vs. External Timing/RC Collateral
* **Answer:** You CAN run **`read_db ./results/nangate45/mempool_tile/hier/4_1_cts.odb`** all by itself if you only want to inspect **physical layout** (SRAMs, rows, `CLKBUF_X3` cells, hold buffers, PDN stripes, and net connectivity). However, `.odb` intentionally does **not** bake in timing/electrical corner models so one database stays small and reusable across multiple corners:
  1. **`read_liberty` (`×3` `.lib` files):** Supplies transistor **nanosecond cell delays, slew/cap limits, and switching power tables** for Nangate45 standard cells + `256x32` & `64x64` SRAMs (without `.lib`, OpenROAD throws `STA-2141` in Timing/CTS views).
  2. **`read_sdc` (`4_cts.sdc`):** Supplies the **`6.80 ns` clock period, `set_propagated_clock`, I/O budgets, and uncertainty**.
  3. **`setRC.tcl` + `estimate_parasitics -placement`:** Supplies metal **wire resistance/capacitance per micron** (`M2..M10`) and recomputes pre-route Steiner wire RC in RAM so **Clock Tree Viewer**, **Timing Path**, and `report_clock_skew` display exact `0.00 ns` / `0.42 ns` delays.
  * *(Shortcut: running `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk gui_4_1_cts.odb` automatically executes those exact Tcl commands inside `openroad -gui`.)*

### Q53: Why does `Nets -> Clock` show empty black space on `4_1_cts.odb` before Stage 5 routing?
* **Date / Time:** `2026-12-05 22:59 IST` | **Topic:** Stage 4 GUI — Logical CTS Netlist vs. Physical Metal Wires (`Clock Tree Viewer`)
* **Answer:** Inside Stage 4 (`4_1_cts.odb`), **`TritonCTS` has placed all clock buffers (`CLKBUF_X3`) and built the logical clock tree, NOT the physical `metal4–metal10` wire rectangles (`dbWire`)** — physical wires are drawn in **Stage 5 (`global_route` / `detail_route`)**! That is why turning on `Nets -> Clock` with `Instances` off only shows the tiny red `clk_i` boundary port triangle at `X = 0` and the `20` SRAM outlines.
* **How to Inspect CTS Visually in Stage 4:**
  1. **Windows $\rightarrow$ Clock Tree Viewer** (click **Update**): Draws the actual H-tree graph, buffer levels (`3–7`), and **`0.42 ns` skew** across all clock domains.
  2. **Heat Maps (`Placement Density`, `Power Density`, `Estimated Congestion`):** Already captured & verified (`42.23%` smooth stdcell density, expected core/I-cache power warm spots, and clean crossbar/SRAM congestion estimates ready for `5_1_grt`).

### Q54: Reading the Stage 4 `Clock Tree Viewer` Diagram & `Timing Report` GUI
* **Date / Time:** `2026-12-06 09:06 IST` | **Topic:** Stage 4.1 GUI Verification — Decoding `clk_i` Tree Levels, Phase-2 Latch Sub-Trees & Setup/Hold Tables
* **Screenshots:** [`step4_1_clock_tree_viewer.png`](stage4_cts/images/step4_1_clock_tree_viewer.png), [`step4_1_clock_tree_die_flylines.jpg`](stage4_cts/images/step4_1_clock_tree_die_flylines.jpg), [`step4_1_timing_report_setup.png`](stage4_cts/images/step4_1_timing_report_setup.png), [`step4_1_timing_report_hold.png`](stage4_cts/images/step4_1_timing_report_hold.png)
* **What You Literally See Inside `Clock Tree Viewer`:**
  1. **Main H-Tree Trunk (`0.00 -> ~0.52 ns`):** Enters at `clk_i` (`0.00 ns`), branches symmetrically across `0.08 -> 0.17 -> 0.24 -> 0.30 -> 0.38 ns`, and lands in a flat horizontal blue register band around `~0.50–0.53 ns` (`clk_i_regs` + `i_lookup` `CG_Inst` domains).
  2. **Rightmost SRAM Macro + ICG Arm (`~0.46 -> 0.70 ns`):** Grey clock-gating/inverter segments feeding the `22` SRAM macro pins.
  3. **4 Deeper Hanging Sub-Trees (`~0.53 -> 0.77 ns`):** Those four distinct hanging blue sub-trees starting under grey `i_clk_inv`/`U2` stems are the `16` Phase-2 `gen_latch_clk_vld` trees buffered by `extra_cts.tcl`! Before Phase 2, those `256`-latch trees hung off the bottom at `~1.7 ns` (`1.31 ns` skew); now they sit cleanly around `~0.75 ns`, giving `0.4195 ns` setup skew and `0` slew/cap violations.
* **What Else Needed?** **Zero additional Stage 4 reports are needed** (all `4` ORFS outputs + `7` GUI screenshots are archived). Optional `Charts` tab (Slack Histogram) is the only extra GUI view before running `4_cts.odb` handoff and entering Stage 5 (`route`).

### Q55: Why do edge I/O pins look unconnected to standard cells in `5_1_grt.odb` (`Global Route`)?
* **Date / Time:** `2026-12-06 11:23 IST` | **Topic:** Stage 5.1 vs Stage 5.2 — Abstract GCell Guides vs. Physical Pin-to-Cell Metal Polygons
* **Screenshot:** [`step5_1_io_pins_before_detail_route.png`](stage5_routing/images/step5_1_io_pins_before_detail_route.png)
* **Observation:** Zooming into the left boundary (`X = 0 -> 10.07 µm`) on `5_1_grt.odb` shows the column of `metal5` I/O pin squares (`0.56 µm` pitch), the `10.07 µm` dark die-to-core margin, and the `M1/M4/M7` PDN grid + endcap boundary — with no visible wires bridging the `10.07 µm` gap to the `BUF_X1` port buffers yet.
* **Why This Is 100% Expected:**
  1. **Step `5_1_grt` (`FastRoute`)** only assigns coarse **3D GCell corridor guides** (`route.guide`) and Steiner topology estimates (`pin_access` computed legal entry points, zero physical shapes drawn yet!).
  2. **Step `5_2_route` (`TritonRoute`)** is the engine that actually draws real **physical `metal5` tracks, `via4`/`via3`/`via2` stacks, and `metal2/metal3` pin-access stubs** connecting every single `1,272` left-edge I/O pin cleanly across the `10.07 µm` gutter into your core cells!

### Q56: Are the `5` markers in `Global route - iter 10` (`congestion-10.rpt`) physical DRC violations that remain?
* **Date / Time:** `2026-12-06 11:26 IST` | **Topic:** Stage 5.1 — Mid-Iteration Congestion Checkpoints vs. Final `0/0/0` Overflow & Real Physical DRCs
* **Answer:** **They are ALREADY GONE (`0`)!** Two things to understand:
  1. **`congestion-10.rpt` (`4` Horiz + `1` Vert = `5` markers) is a mid-run *congestion* checkpoint, NOT a physical DRC violation:** `-congestion_report_iter_step 5` dumps snapshots during extra iterations (`congestion-5.rpt` = `143 KB` $\rightarrow$ `congestion-10.rpt` = `4.5 KB`). By the end of Iteration `10` inside [`5_1_grt.log`](stage5_routing/artifacts/5_1_grt.log), `FastRoute` cleared all `5` tiles down to **`0 / 0 / 0` overflow** across all `10` layers! (OpenROAD GUI simply loaded the last snapshot file `congestion-10.rpt` automatically.)
  2. **Actual physical DRC rules** (wire shorts, min spacing, via cuts, min area) are checked and resolved to **`0`** next in **Step `5_2_route` (`TritonRoute` $\rightarrow$ `5_route_drc.rpt`)**.

### Q57: How does `make ... 5_2_route.odb` know to run `detail_route.tcl` (and skip `5_1_grt` / wait on `5_3_fillcell`)?
* **Date / Time:** `2026-12-06 11:30 IST` | **Topic:** ORFS `Makefile` Engine — `do-step` Target Resolution & Dependency Chain
* **Rule Inside ORFS `Makefile` (lines 529–543):**
  ```makefile
  $(eval $(call do-step,5_1_grt,$(RESULTS_DIR)/4_cts.odb ...,global_route))
  $(eval $(call do-step,5_2_route,$(RESULTS_DIR)/5_1_grt.odb,detail_route))
  $(eval $(call do-step,5_3_fillcell,$(RESULTS_DIR)/5_2_route.odb,fillcell))
  ```
* **How `Make` Decides What Runs:**
  1. **Target Name = Output File:** Asking for `results/.../5_2_route.odb` matches line 533 (`do-step` target `5_2_route`).
  2. **Prerequisite Timestamp Check:** Line 533 requires `5_1_grt.odb`. Because `5_1_grt.odb` already exists and is newer than `4_cts.odb`, `Make` **skips `5_1_grt`** automatically.
  3. **3rd Argument = Tcl Script:** `detail_route` tells `flow.sh` to run `scripts/detail_route.tcl` (`flow.sh 5_2_route detail_route`).
  4. **Stopping Before `5_3_fillcell`:** Unlike `make route` (which chains `5_1_grt` $\rightarrow$ `5_2_route` $\rightarrow$ `5_3_fillcell` $\rightarrow$ `5_route.odb`), requesting the specific file `5_2_route.odb` stops cleanly right after Detailed Route so we can audit `5_route_drc.rpt` first!

### Q58: What is the use of Magic (`Magic VLSI`) in ASIC Physical Design, and why did ORFS (`nangate45`) use KLayout + OpenRCX instead?
* **Date / Time:** `2026-12-07 18:33 IST` | **Topic:** Open-Source EDA Ecosystem — `Magic VLSI` vs. `KLayout` / `OpenRCX` (`ORFS` vs. `OpenLane`)
* **What Magic Is:** **Magic** is a classic open-source **VLSI layout editor and physical signoff/extraction engine** (originally from UC Berkeley, maintained by Open Circuit Design / Tim Edwards) built around a fast *corner-stitching* polygon database.
* **4 Main Uses in Open-Source Tapeout Flows (e.g., OpenLane on SKY130 / GF180MCU):**
  1. **Foundry Signoff DRC:** Runs full mask-level Design Rule Checks directly on the final GDS using a foundry `.tech` file (`magic -dnull -noconsole` + `drc check`), catching transistor/well/implant rules that abstract LEF-only routers don't check.
  2. **SPICE Extraction for LVS (`ext2spice`):** Extracts a transistor-level SPICE netlist (devices + parasitic C/R) directly from final GDS polygons, which **Netgen** compares against the gate/RTL netlist for **LVS (Layout vs. Schematic)**.
  3. **Custom Analog / StdCell / Top-Level Layout Editing:** Lets engineers paint layers (`poly`, `ndiff`, `metal1`, vias) interactively to draw custom blocks, padframes, or fix tricky DRC markers by hand.
  4. **GDS Stream-Out / Merge:** Used in OpenLane alongside or as an alternative to KLayout to write/read GDSII layouts.
* **Why Our ORFS `nangate45` Flow Used KLayout + OpenRCX Instead:**
  1. **GDS Streaming & Viewing (`6_1_merge`):** ORFS calls **KLayout** ([`klayout.sh`](../orfs_config/flow_scripts/klayout.sh) + [`def2stream.py`](../orfs_config/flow_scripts/def2stream.py)) to merge `6_final.def` with cell GDS libraries into `6_final.gds`.
  2. **Parasitic Extraction (`6_report`):** ORFS uses **OpenRCX** ([`final_report.tcl`](../orfs_config/flow_scripts/final_report.tcl)) to generate `6_final.spef` directly inside OpenDB for OpenSTA timing/IR signoff, rather than SPICE-level `ext2spice`.
  3. **PDK Target:** **Nangate45** (`FreePDK45`) is a predictive educational PDK rather than an active foundry tapeout node with Magic/Netgen signoff decks like **SKY130** or **GF180MCU**.

### Q59: Where are I/O Pads placed and connected in ASIC Physical Design, and why does `mempool_tile_wrap` have `1,272` `metal5` edge pins instead of a Padring?
* **Date / Time:** `2026-12-07 18:52 IST` | **Topic:** Full-Chip Top-Level Padring vs. Hierarchical Block Pins (`Stage 2 Floorplan` / `Stage 3.2 I/O Placement`)
* **1. Why `mempool_tile_wrap` Has `metal5` Edge Pins (No Bond Pads):**
  * `mempool_tile_wrap` is a **hierarchical sub-system tile** (meant to tile together inside the larger MemPool many-core SoC), not a standalone packaged chip.
  * Therefore, in **Step `3.2` (`3_2_place_iop.odb`)**, OpenROAD placed **`1,272` `metal5` block-level boundary pins** along `left:50-950` (connected internally in `5_2_route`), ready to wire into neighboring tiles/interconnect at chip top-level — rather than bulky external package bond pads (`Nangate45` also has no foundry I/O pad library in ORFS).
* **2. Where Real External I/O Pads Are Placed & Connected in Top-Level SoC Physical Design:**
  * **RTL (`chip_top`):** Top-level wrapper instantiates I/O pad cells (`IN`/`OUT`/`INOUT`, `VDD`/`VSS` core power pads, `VDDIO`/`VSSIO` I/O power/ESD pads, corner pads).
  * **Stage 2 (`Floorplan`, before `PDN`):** An I/O padring script (`make_io_sites`, `place_pad`, `place_corners`, `place_io_fill` in OpenROAD — or `padring` config) snaps pads end-to-end into a continuous **perimeter ring** inside the `DIE_AREA` *outside* the `CORE_AREA`.
  * **Stage 2.4 (`PDN`):** Hooks core `VDD`/`VSS` power pads directly into the chip's `VDD`/`VSS` core rings/stripes (`M9`/`M10`), while `VDDIO`/`VSSIO` runs cleanly through the padring for ESD protection.
  * **Stage 5 (`Detail Route`):** `TritonRoute` wires the **inner logic pin** of each I/O pad cell into the core flip-flops/buffers. The **outer metallic bond pad opening (passivation cut)** is bonded to package pins/bumps later during chip packaging.

<!-- NEW ENTRIES GO BELOW THIS LINE -->
