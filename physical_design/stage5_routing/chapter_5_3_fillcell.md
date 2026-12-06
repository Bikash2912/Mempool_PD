# Chapter 5.3: Standard-Cell Filler Insertion (`5_3_fillcell.odb` $\rightarrow$ `5_route.odb`)

**Created:** `2026-12-06 13:27 IST`  
**ORFS Script:** [`fillcell.tcl`](../../orfs_config/flow_scripts/fillcell.tcl)  
**Engine:** OpenROAD `filler_placement` + `check_placement`

---

## 1. Brief Explanation

After Step `5_2_route` (`TritonRoute`) finishes wiring all `151,427` nets with **`0` DRC violations**, our `3,007` cut standard-cell rows sit at **`42.3%` area utilization** — meaning ~`57.7%` of stdcell row sites across the core remain empty silicon gaps between gates.

If left empty before GDSII tape-out, those gaps cause **breaks in the N-well, P-well, active implant layers, and `metal1` power/ground follow-pin geometry**, triggering foundry DRC density and well-continuity failures.

**[`fillcell.tcl`](../../orfs_config/flow_scripts/fillcell.tcl) does 3 quick things (~10–20 seconds):**
1. **Loads `5_2_route.odb` & `5_1_grt.sdc`** (`set_propagated_clock [all_clocks]`).
2. **Runs `filler_placement $::env(FILL_CELLS)`:** Packs largest-to-smallest physical-only **`FILLCELL_X*`** cells cleanly into every remaining empty `0.19 × 1.40 µm` site gap without touching any signal wires or pins.
3. **Verifies & Hands Off:** Runs `check_placement` + `report_design_area`, writes `5_3_fillcell.odb`, and copies **`5_3_fillcell.odb` $\rightarrow$ `5_route.odb`** (`5_1_grt.sdc` $\rightarrow$ `5_route.sdc`) for **Stage 6 (`finish`)**!

---

## 2. Command to Execute

```bash
make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk NUM_CORES=4 results/nangate45/mempool_tile/hier/5_route.odb
```
*(Because `5_route.odb` depends on `5_3_fillcell.odb`, which depends on your already-finished `5_2_route.odb`, Make skips `5_1` & `5_2`, runs `fillcell.tcl`, and creates `5_route.odb` + `5_route.sdc` in seconds!)*

---

## 3. Actual Run Results (`2026-12-06 20:45 IST` — COMPLETE ✅)

> **Status:** `5_3_fillcell.odb` **COMPLETE** in **`0:30.17` (`30 s`)**, Peak RAM **`887 MB`** (`908,736 KB`), **`0` placement violations (`design__violations = 0`)**, **`0` errors**, SHA1 `4e73ca0250c3ac99b10e`.  
> **Artifacts Archived:** [`5_3_fillcell.log`](artifacts/5_3_fillcell.log) | [`5_3_fillcell.json`](artifacts/5_3_fillcell.json)

* **`filler_placement` (`12 s`):** Packed **`202,085` `FILLCELL_X*` instances** (`FILLCELL_X1`, `X2`, `X4`, `X8`, `X16`, `X32`) cleanly into every remaining row gap (`[INFO DPL-0001]`).
* **Legality (`check_placement`):** **`0` violations** (`design__violations = 0`); active logic silicon area unchanged at **`405,596 µm²` (`42%` utilization)** while making `N-well` / `P-well` / `metal1` rails physically continuous across all `3,007` cut rows.
* **Warnings (`1`):** Only `[WARNING STA-0450] virtual clock vclk_i can not be propagated` (expected).
* **Stage 5 Handoff:** `5_3_fillcell.odb` $\rightarrow$ `5_route.odb` & `5_1_grt.sdc` $\rightarrow$ `5_route.sdc` ready for **Stage 6 (`finish`)**!
