# MemPool Tile Physical Design — Master Progress Tracker

**Design**: `mempool_tile_wrap` (4-Core RISC-V Snitch Tile, 16 TCDM Banks, 4 I-Cache Slices)  
**Target PDK**: NanGate 45nm (`nangate45`)  
**Tools**: Yosys `0.64+post` | OpenROAD `26Q2-2270-g4c26918f5a`  
**GitHub Repo**: `https://github.com/Bikash2912/Mempool_PD`  

---

## 1. Environment & Docker Persistence Map

Because ORFS runs inside Docker (`openroad/orfs:latest`) via `make gui_container`, the filesystem works as follows:

| Location | Persistence Across Container Restarts | Notes |
| :--- | :--- | :--- |
| **`/ORFS/...`** (Maps to `~/ORFS/...` on Ubuntu) | **PERMANENT** | All `designs/`, `results/`, `logs/`, `objects/`, and `Makefile` are saved directly on the Ubuntu hard drive. |
| **`/usr/local/bin/*` & `/ORFS/tools/install/*`** | **RESETS ON NEW CONTAINER** | Tool symlinks inside the container OS reset when `exit` is called. Run `make fix_tools` (and symlink Yosys if needed) on fresh container launch. |
| **`/media/sf_MemPool_Tile_Project`** (Ubuntu Host only) | **PERMANENT (Windows Sync)** | Shared folder linked to `C:\Users\bikas\Downloads\MemPool_Tile_Project`. Copy reports here from Ubuntu host (outside container). |

---

## 2. Log of All Changes & Fixes Applied

| # | Area | File / Target | Change Made & Reason |
| :---: | :--- | :--- | :--- |
| **1** | **Ubuntu VM RAM** | `/swapfile` & `/etc/fstab` | Added **8 GB swap file** (total working memory: ~13.1 GB) to prevent OpenROAD OOM crashes on 137k cells. |
| **2** | **Flow Makefile** | `~/ORFS/flow/Makefile` | Custom targets `container`, `gui_container` (X11 display forwarding), and `fix_tools`. |
| **3** | **Design Collateral** | `~/ORFS/flow/designs/nangate45/mempool_tile/` | Copied 11 files from `ORFS_NANGATE45/` + `mempool_tile_wrap.v` (20.9 MB netlist, SDC, 4 LEFs, 4 LIBs, configs). |
| **4** | **Tool Symlink Fix** | `/ORFS/tools/install/yosys/bin/yosys` | Linked to `/usr/local/bin/yosys` inside container so `scripts/synth.sh` locates Yosys. |
| **5** | **Config Drift Fix** | `designs/nangate45/mempool_tile/config.mk` & `config_hier.mk` | Commented out `export FLOORPLAN_DEF` (`#export FLOORPLAN_DEF = ...`) because OpenROAD `26Q2` rejects defining both `FLOORPLAN_DEF` and `DIE_AREA`/`CORE_AREA` (`Error: Floorplan initialization methods are mutually exclusive`). |
| **6** | **Windows Repo** | `PD_REPORTS_AND_RESULTS/` & `.gitignore` | Organized Stage 1 reports, created `SYNTHESIS_METRICS_REPORT.md`, and tracked project cleanly in Git. |

---

## 3. Stage-by-Stage Execution Checklist

### ✅ Stage 1: Synthesis & Database Creation (`COMPLETE`)
- **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk synth`
- **Outputs**: `results/nangate45/mempool_tile/hier/1_synth.odb`, `1_synth.sdc`, `1_2_yosys.v`
- **Key Metrics**:
  - Standard Cells: **137,427** ($205,747\ \mu\text{m}^2$)
  - SRAM Macros: **20** ($187,191\ \mu\text{m}^2$) — 16 $\times$ `fakeram45_256x32` + 4 $\times$ `fakeram45_64x64`
  - Total Area: **$392,938\ \mu\text{m}^2$** | Nets: **142,812** | I/O Pins: **1,272**
  - Target Clock: **4.0 ns (250 MHz)**
  - Runtime: Yosys 91.08 s (773 MB peak) | OpenROAD link 14.97 s (719 MB peak)

---

### 🔄 Stage 2: Manual Floorplanning & Macro Placement (`IN PROGRESS`)

- [ ] **Step 2.1: Die, Core, Tracks & Pre-Place Timing Repair (`2_1_floorplan.odb`)** — *Currently Running*
  - Command: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/2_1_floorplan.odb`
  - Measured Die BBox: `(0, 0)` to `(2000, 2000) um` ($4.0\text{ mm}^2$)
  - Measured Core BBox: `(10.070, 11.200)` to `(1989.870, 1989.400) um` ($3,916,440\ \mu\text{m}^2$, 1,413 placement rows)
  - Effective Utilization: **10.0%**
  - Tie Cells Inserted: `847 LOGIC0_X1`, `6 LOGIC1_X1`
  - Resizer (`repair_timing`): Repairing 5,186 setup-violating endpoints (WNS improving from `-0.333 ns`).

- [ ] **Step 2.2: I/O Pin Placement (`2_2_floorplan_io.odb`)** — *Up Next*
  - Snap all 1,272 pins along the die edge (`PLACE_PINS_ARGS`).

- [ ] **Step 2.3: Manual Macro Placement (GUI + Custom Placement)** — *Planned*
  - Launch `openroad -gui`, load `2_2_floorplan_io.odb`.
  - Manually place, orient (`FN`/`FS`/`S`), and set halos ($10\ \mu\text{m}$) / channels ($20\ \mu\text{m}$) for all **20 SRAM macros**:
    - 16 $\times$ TCDM Data Banks (`gen_banks_0..15`)
    - 4 $\times$ Shared I-Cache Data Slices (`genblk1_fr_sp_instance0..3`)
  - Inspect wire flightlines and lock macros.

- [ ] **Step 2.4: Power Distribution Network (PDN)** — *Planned*
  - Generate VDD/VSS rings around the manually placed macros and core power grid stripes.

---

### ⏳ Upcoming Stages
- [ ] **Stage 3**: Global & Detailed Standard Cell Placement (`place`) + Density Heatmap inspection
- [ ] **Stage 4**: Clock Tree Synthesis (`cts`) + Skew/Latency analysis
- [ ] **Stage 5**: Global & Detailed Routing (`route`) + Congestion & DRC inspection
- [ ] **Stage 6**: Final Signoff Timing, Parasitics & KLayout GDSII Export (`finish`)
