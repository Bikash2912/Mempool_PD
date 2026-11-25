# Stage 2.1: Floorplan Initialization Report (`2_1_floorplan`)
**Design**: `mempool_tile_wrap`  
**Config**: `config_hier.mk` (`FLOW_VARIANT = hier`)  
**Clock Target**: `6.8 ns` (147 MHz) — Relaxed from 4.0 ns (250 MHz) to resolve Resizer rollback oscillation  
**Tool**: OpenROAD `26Q2-2270-g4c26918f5a` (7 threads)  

---

## 1. Execution Summary

Stage 2.1 initialized the die boundary, standard-cell row grid, metal routing tracks, tie cells, and pre-placement timing check in **40.85 seconds** with **0 errors** (Peak RAM: 715 MB).

| Metric | Measured Value | Notes |
| :--- | :--- | :--- |
| **Die Bounding Box** | `(0.000, 0.000)` to `(2000.000, 2000.000)` $\mu\text{m}$ | Area: $4,000,000\ \mu\text{m}^2$ ($4.0\text{ mm}^2$) |
| **Core Bounding Box** | `(10.070, 11.200)` to `(1989.870, 1989.400)` $\mu\text{m}$ | Snapped to site grid ($0.19 \times 1.40\ \mu\text{m}$) |
| **Core Area** | **3,916,440.36** $\mu\text{m}^2$ | 1,413 rows $\times$ 10,420 sites = 14,723,460 sites |
| **Total Instances** | **138,278** | 138,258 stdcells + 20 SRAM macros |
| **Tie Cells Inserted** | **853** | 847 `LOGIC0_X1` + 6 `LOGIC1_X1` |
| **Total Design Area** | **393,380** $\mu\text{m}^2$ | Stdcells: $206,189\ \mu\text{m}^2$ + Macros: $187,191\ \mu\text{m}^2$ |
| **Effective Utilization** | **10.04%** | Stdcell utilization in non-macro area: 5.53% |
| **Total Electrical Nets** | **143,643** | 1,272 top-level I/O pins |

---

## 2. Timing & Power Estimates (Pre-Placement, Wire-Load Model)

| Metric | Measured Value | Status |
| :--- | :--- | :--- |
| **Setup WNS (`floorplan__timing__setup__ws`)** | **0.000 ns** | ✅ Clean (`[INFO RSZ-0098] No setup violations found`) |
| **Setup TNS (`floorplan__timing__setup__tns`)** | **0.000 ns** | ✅ Clean (`repair_timing` finished in 2.40 s) |
| **Estimated $F_{\max}$ (`clk_i`)** | **320.47 MHz** | Intrinsic register-to-register ceiling |
| **Hold WNS / TNS** | **-0.0355 ns / -4.000 ns** | Normal pre-CTS (fixed after CTS in Stage 4) |
| **Estimated Total Power** | **77.94 mW** | Internal: 49.98 mW \| Switching: 13.19 mW \| Leakage: 14.77 mW |

---

## 3. Parasitics Table Loaded (`setRC.tcl`)

| Metal Layer | Unit Resistance ($\text{k}\Omega/\mu\text{m}$) | Unit Capacitance ($\text{fF}/\mu\text{m}$) |
| :---: | :---: | :---: |
| `metal1` | $5.43 \times 10^{-3}$ | $7.42 \times 10^{-2}$ |
| `metal2` | $3.57 \times 10^{-3}$ | $8.34 \times 10^{-2}$ |
| `metal3` | $3.57 \times 10^{-3}$ | $1.04 \times 10^{-1}$ |
| `metal4` – `metal6` | $1.50 \times 10^{-3}$ | $1.09\text{--}1.19 \times 10^{-1}$ |
| `metal7` – `metal8` | $1.88 \times 10^{-4}$ | $0.95\text{--}1.17 \times 10^{-1}$ |
| `metal9` – `metal10` | $3.75 \times 10^{-5}$ | $1.06\text{--}7.37 \times 10^{-1}$ |
