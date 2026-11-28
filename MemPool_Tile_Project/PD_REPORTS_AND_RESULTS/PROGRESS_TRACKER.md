# MemPool Tile Physical Design — Master Progress Tracker

**Design**: `mempool_tile_wrap` (4-Core RISC-V Snitch Tile, 16 TCDM Banks, 4 I-Cache Slices)  
**Target PDK**: NanGate 45nm (`nangate45`)  
**Tools**: Yosys `0.64+post` | OpenROAD `26Q2-2270-g4c26918f5a`  
**GitHub Repo**: `https://github.com/Bikash2912/Mempool_PD`  
**Debug Journal**: See [HIT_AND_TRIALS_DEBUG_LOG.md](HIT_AND_TRIALS_DEBUG_LOG.md) for the timestamped log of all errors, root causes, and fixes.  
**Learnings & Q&A Index**: See [LEARNINGS.md](LEARNINGS.md) for the EDA Tool Stack Glossary, trade-off notes, and timestamped Q&A index.  

---

## 1. Environment & Docker Persistence Map

Because ORFS runs inside Docker (`openroad/orfs:latest`) via `make gui_container`, the filesystem works as follows:

| Location | Persistence Across Container Restarts | Notes |
| :--- | :--- | :--- |
| **`/ORFS/...`** (Maps to `~/ORFS/...` on Ubuntu) | **PERMANENT** | All `designs/`, `results/`, `logs/`, `objects/`, and `Makefile` are saved directly on the Ubuntu hard drive. |
| **`/usr/local/bin/*` & `/ORFS/tools/install/*`** | **RESETS ON NEW CONTAINER** | Tool symlinks inside the container OS reset when `exit` is called. Run `make fix_tools` (and symlink Yosys if needed) on fresh container launch. |
| **`/media/sf_MemPool_Tile_Project`** (Ubuntu Host only) | **PERMANENT (Windows Sync)** | Shared folder linked to `C:\Users\bikas\Downloads\MemPool_Tile_Project`. Add with **Auto-mount + Make Permanent** in VirtualBox. |

---

## 2. Log of All Changes & Fixes Applied

| # | Area | File / Target | Change Made & Reason |
| :---: | :--- | :--- | :--- |
| **1** | **Ubuntu VM RAM** | `/swapfile` & `/etc/fstab` | Added **8 GB swap file** (total working memory: ~13.1 GB) to prevent OpenROAD OOM crashes on 137k cells. |
| **2** | **Flow Makefile** | `~/ORFS/flow/Makefile` | Custom targets `container`, `gui_container` (X11 display forwarding), and `fix_tools`. |
| **3** | **Design Collateral** | `~/ORFS/flow/designs/nangate45/mempool_tile/` | Copied 11 files from `ORFS_NANGATE45/` + `mempool_tile_wrap.v` (20.9 MB netlist, SDC, 4 LEFs, 4 LIBs, configs). |
| **4** | **Tool Symlink Fix** | `/ORFS/tools/install/yosys/bin/yosys` | Linked to `/usr/local/bin/yosys` inside container so `scripts/synth.sh` locates Yosys. |
| **5** | **Config Drift Fix** | `designs/nangate45/mempool_tile/config.mk` & `config_hier.mk` | Commented out `export FLOORPLAN_DEF` (`#export FLOORPLAN_DEF = ...`) because OpenROAD `26Q2` rejects defining both `FLOORPLAN_DEF` and `DIE_AREA`/`CORE_AREA`. |
| **6** | **Clock Target Fix** | `mempool_tile_wrap.sdc`, `1_synth.sdc`, `config*.mk` | Relaxed clock period from `4.0 ns` (250 MHz) to **`6.8 ns` (147 MHz)** (original MemPool SDC) to eliminate the Resizer rollback loop at `-0.193 ns` WNS during `2_1_floorplan`. |
| **7** | **Windows Repo** | `RUN_LOGS_ORFS/` & `PD_REPORTS_AND_RESULTS/` | Organized logs stage-wise (`stage1_synthesis` .. `stage6_final`) and updated reports. |

---

## 3. Stage-by-Stage Execution Checklist

### ✅ Stage 1: Synthesis & Database Creation (`COMPLETE`)
- **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk synth`
- **Outputs**: `results/nangate45/mempool_tile/hier/1_synth.odb`, `1_synth.sdc` (updated to 6.8 ns / 6800 ps), `1_2_yosys.v`
- **Key Metrics**:
  - Standard Cells: **137,427** ($205,747\ \mu\text{m}^2$) | SRAM Macros: **20** ($187,191\ \mu\text{m}^2$)
  - Total Area: **$392,938\ \mu\text{m}^2$** | Nets: **142,812** | I/O Pins: **1,272**
  - Target Clock: **6.8 ns (147 MHz)** (updated from initial 4.0 ns)
  - Runtime: Yosys 91.08 s (773 MB peak) | OpenROAD link 14.97 s (719 MB peak)

---

### 🔄 Stage 2: Manual Floorplanning & Macro Placement (`IN PROGRESS`)

- [x] **Step 2.1: Die, Core, Tracks & Pre-Place Timing Check (`2_1_floorplan.odb`) — COMPLETE ✅**
  - Command: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/2_1_floorplan.odb`
  - Runtime: **40.85 s** | Peak RAM: **715 MB** | Errors: **0**
  - Die BBox: `(0, 0)` to `(2000, 2000) um` ($4.0\text{ mm}^2$)
  - Core BBox: `(10.070, 11.200)` to `(1989.870, 1989.400) um` ($3,916,440\ \mu\text{m}^2$, 1,413 placement rows)
  - Tie Cells Inserted: `847 LOGIC0_X1`, `6 LOGIC1_X1` (Total instances: **138,278**)
  - Design Area: **$393,380\ \mu\text{m}^2$** | Effective Utilization: **10.04%**
  - Setup WNS / TNS: **0.000 ns / 0.000 ns** (`[INFO RSZ-0098] No setup violations found`)
  - Est. Power: **77.94 mW** | Est. $F_{\max}$: **320.47 MHz**

- [ ] **Step 2.2: Manual Macro Placement (`2_2_floorplan_macro.odb`)** — *Resizing Die from `2000×2000` (`10%`) $\rightarrow$ Practical `1000×1000 µm` (`~41%`)*
  - Earlier `2000×2000` manual placement saved as baseline (`results/stage2_floorplan/2_2_floorplan_macro.tcl` & `.def`).
  - **2026-11-29 (`1000×1000` Practical Target):** Updated [config_hier.mk](../ORFS_NANGATE45/config_hier.mk) + generated site-aligned 20-macro script [manual_macro_1000x1000.tcl](../ORFS_NANGATE45/manual_macro_1000x1000.tcl) (`MY`/`R0` mirrored pairs, `39.90 µm` pin channels, `20.14 µm` back-to-back channels, `94.43 µm` left I/O gutter for `left:300-800`). Pending re-run of `2_1` & `2_2` in Docker.

- [ ] **Step 2.3: Tapcell & Welltie Insertion (`2_3_floorplan_tapcell.odb`)** — *Up Next*

- [ ] **Step 2.4: Power Distribution Network (`2_4_floorplan_pdn.odb`)** — *Planned*
  - Generate VDD/VSS rings around the manually placed macros and core power grid stripes.

---

### ⏳ Upcoming Stages
- [ ] **Stage 3**: Global & Detailed Standard Cell Placement (`place`) + Density Heatmap inspection
- [ ] **Stage 4**: Clock Tree Synthesis (`cts`) + Skew/Latency analysis
- [ ] **Stage 5**: Global & Detailed Routing (`route`) + Congestion & DRC inspection
- [ ] **Stage 6**: Final Signoff Timing, Parasitics & KLayout GDSII Export (`finish`)
