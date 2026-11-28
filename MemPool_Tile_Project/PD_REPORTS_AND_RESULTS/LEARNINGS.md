# MemPool Tile — ASIC PD Learnings, Tool Glossary & Q&A Index

> A living engineering reference of every EDA tool, physical-design concept, trade-off, and Q&A from our MemPool Tile ASIC flow.  
> **Rule:** Every question asked is indexed in the **Q&A Index** with an exact date/timestamp and answered in detail below.  
> **Last Updated:** `2026-11-29 01:05 IST`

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
|---|---|---|---|---|
| **Small (100)** | Almost every module stays hierarchical. Many tiny blocks preserved. | Easy to debug, hierarchy readable in reports. | Optimizer can't see across module boundaries $\rightarrow$ **worse timing QoR**. | Early debug, readability. |
| **Medium (1000–5000)** | Only meaningful functional blocks survive. Small glue logic merges up. | **Best balance** — optimizer flattens trivial modules, major blocks (core, cache, crossbar) stay for placement. | Some medium modules may lose identity. | **Production flows with macro placement.** |
| **Large / ORFS Default (10000)** | Only large functional blocks ($\ge 10,000$ gate eq.) survive; small/medium modules merge up. | Strong cross-module timing optimization inside major blocks while still keeping top-level macro groupings. | Sub-modules below 10k get merged into parent. | Large multi-core tiles (`mempool_tile` kept **26 major modules**). |
| **Not set / Flat (`SYNTH_HIERARCHICAL=0`)** | Everything flattened into one single module. | Maximum optimization freedom for ABC/Yosys. | Loses structural hierarchy needed for RTL macro grouping; harder debug. | Small designs, no macros. |

### How It Actually Executed in Our Run

In `/ORFS/flow/scripts/synth.tcl` (captured in [synth_tcl_snippet.tcl](RUN_LOGS_ORFS/ORFS_flow_files/synth_tcl_snippet.tcl)):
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
Verified directly in [1_2_yosys.log](reports/stage1_synthesis/1_2_yosys.log#L4710-L4723):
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
   - For final layout control, we bypassed automatic `rtl_macro_placer` and placed all 20 macros **manually** in `openroad -gui` ([2_2_floorplan_macro.tcl](results/stage2_floorplan/2_2_floorplan_macro.tcl)), giving clean mirrored `MY`/`R0` pin-facing channels along the top, bottom, and left-center.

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
1. OpenROAD `26Q2` throws a fatal error if both `FLOORPLAN_DEF` and `DIE_AREA`/`CORE_AREA` are active (`Error: Floorplan initialization methods are mutually exclusive, pick one.` — see [HIT_AND_TRIALS_DEBUG_LOG.md](HIT_AND_TRIALS_DEBUG_LOG.md) Entry #10).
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
   - [DESIGN_SOURCE/constraints/mempool_tile.sdc](../DESIGN_SOURCE/constraints/mempool_tile.sdc): Clean 59-line reference SDC at `6.8 ns`.
   - [results/stage1_synthesis/1_synth.sdc](results/stage1_synthesis/1_synth.sdc) & [results/stage2_floorplan/2_1_floorplan.sdc](results/stage2_floorplan/2_1_floorplan.sdc): Active stage SDCs updated to **`6.8000 ns`** (147 MHz).
   - [ORFS_NANGATE45/mempool_tile_wrap.sdc](../ORFS_NANGATE45/mempool_tile_wrap.sdc): Original flattened copy in Windows still shows `-period 4` on lines 12 & 16 (whereas on the Ubuntu VM inside `~/ORFS/flow/designs/nangate45/mempool_tile/` we relaxed it to `6.8`). *(We will walk through the entire `.sdc` line-by-line next!)*

---

### Q4: What inputs flow from Synthesis (Stage 1) into Floorplan (Stage 2)?
**Timestamp:** `2026-11-29 00:15 IST`  
**Stage:** Stage 1 $\rightarrow$ Stage 2 Handoff

**Verified Directly from [1_synth.log](reports/stage1_synthesis/1_synth.log) and [2_1_floorplan.log](reports/stage2_floorplan/2_1_floorplan.log):**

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
   - On our exploratory `config_hier.mk` floorplan (`2000 × 2000 µm` = $4\text{ mm}^2$), verified in [2_1_floorplan.json](reports/stage2_floorplan/2_1_floorplan.json):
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
**Full Guide:** [SDC_EXPLAINED.md](reports/stage1_synthesis/SDC_EXPLAINED.md)

### Key Takeaways
* **Zero geometry in `.sdc`:** Contains timing, clocks, slews, fanout limits, and mode tie-offs — never `DIE_AREA` or `CORE_AREA`.
* **Clock (`clk_i`) & Virtual Clock (`vclk_i`):** `6.8000 ns` (`147 MHz`), `80 ps` uncertainty, `70 ps` pre-CTS latency, `40 ps` max clock transition. `vclk_i` has no port because it models external neighboring clocks.
* **Mode & Static Exclusions:** `set_case_analysis 0 [get_ports scan_enable_i]` selects functional mode; `set_false_path -from tile_id_i_*` ignores static tie-off tile ID pins; `set_max_fanout 16` forces buffer trees on high-fanout nets.
* **Senior PD Observation:** Our active ORFS bundle SDC uses `1.2 ns` input delay on `rst_ni` (`vclk_i`) and `0.0 ns` on TCDM/AXI ports (whereas original `DESIGN_SOURCE/constraints/mempool_tile_wrap.sdc` budgeted `0.65T`–`0.85T` for multi-tile boundary links).

---

### Q6: Is there a JSON file in synthesis (`1_synth.json` explained)?
**Timestamp:** `2026-11-29 01:05 IST`  
**Stage:** Stage 1 — Synthesis (`reports/stage1_synthesis/1_synth.json`)

**Short Answer:** **Yes!** OpenROAD outputs [1_synth.json](reports/stage1_synthesis/1_synth.json) (22 lines) at the end of Stage 1 (`1_synth`), acting as the machine-readable QoR (Quality of Results) scorecard used to track metrics from Synthesis through Signoff.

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

<!-- NEW ENTRIES GO BELOW THIS LINE -->

