# Stage 1: Synthesis & Database Metrics Report
**Design**: `mempool_tile_wrap` (4-Core MemPool Tile)  
**Technology**: NanGate 45nm (`nangate45`)  
**Tools**: Yosys `0.64+post` & OpenROAD `26Q2-2270`  
**Target Clock Frequency**: 147 MHz ($T_{\text{clk}} = 6.8\text{ ns}$; relaxed from initial 4.0 ns / 250 MHz)

---

## 1. Executive Summary & Quality of Results (QoR)

Stage 1 completed with **0 errors** and generated `1_synth.odb` and `1_synth.sdc`. All 20 physical SRAM macros were successfully recognized, preserved as blackboxes, and bound to their NanGate45 LEF/LIB models.

| Metric | Measured Value | Unit / Details |
| :--- | :--- | :--- |
| **Total Standard Cells** | **137,427** | Leaf standard cell gates |
| **Total Macro Blocks** | **20** | 16 TCDM Data Banks + 4 I-Cache Slices |
| **Total Instances (Cells + Macros)** | **137,447** | Bound physical instances |
| **Total Electrical Nets** | **142,812** | Interconnect signal wires |
| **Top-Level I/O Pins** | **1,272** | Clock, reset, TCDM directional, AXI |
| **Standard Cell Area** | **205,747** | $\mu\text{m}^2$ |
| **Macro Area** | **187,191** | $\mu\text{m}^2$ (47.6% of active silicon) |
| **Total Active Instance Area** | **392,938** | $\mu\text{m}^2$ ($0.393\text{ mm}^2$) |
| **Yosys Synthesis Runtime** | **91.08** | Seconds (Peak RAM: 773 MB) |
| **OpenROAD Link & ODB Runtime** | **14.97** | Seconds (Peak RAM: 719 MB) |
| **Flow Errors** | **0** | Clean run |

---

## 2. Macro Preservation & Memory Mapping

All 20 SRAM macros were protected from logic flattening and verified in the database:

| Macro Master | Instances | Physical Dimensions | Aggregate Area | Role in Architecture |
| :--- | :---: | :---: | :---: | :--- |
| **`fakeram45_256x32`** | **16** | $60.61\ \mu\text{m} \times 169.40\ \mu\text{m}$ | $164,277\ \mu\text{m}^2$ | 16 KiB TCDM L1 Scratchpad Data Memory |
| **`fakeram45_64x64`** | **4** | $56.05\ \mu\text{m} \times 102.20\ \mu\text{m}$ | $22,913\ \mu\text{m}^2$ | 2 KiB Shared L1 Instruction Cache (256-bit line) |
| **Total** | **20** | - | **$187,191\ \mu\text{m}^2$** | **23.1% of $900\ \mu\text{m}$ Die / 4.7% of $2000\ \mu\text{m}$ Die** |

---

## 3. Floorplan Density Projections for Stage 2

Using our compiled active area of **$392,938\ \mu\text{m}^2$**:

* **Hierarchical Floorplan (`config_hier.mk` - $2000\ \mu\text{m} \times 2000\ \mu\text{m}$)**:
  $$\text{Die Area} = 4,000,000\ \mu\text{m}^2 \implies \mathbf{9.82\%\ \text{Core Utilization}}$$
  *(Very low congestion, wide routing channels, optimal for baseline convergence).*
* **Compact Floorplan (`config.mk` - $1000\ \mu\text{m} \times 1000\ \mu\text{m}$)**:
  $$\text{Die Area} = 1,000,000\ \mu\text{m}^2 \implies \mathbf{39.29\%\ \text{Core Utilization}}$$
  *(Standard commercial ASIC density, tight macro channels).*

---

## 4. Key Output Files Generated

* `reports/stage1_synthesis/1_2_yosys.log` (Complete gate mapping log)
* `reports/stage1_synthesis/1_synth.json` (OpenROAD JSON metrics dump)
* `results/stage1_synthesis/1_synth.sdc` (Exported timing constraints)
* `results/stage1_synthesis/1_2_yosys.sdc` (Pre-processed clock constraints)
