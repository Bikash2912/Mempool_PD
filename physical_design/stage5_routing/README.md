# Stage 5: Global & Detailed Routing (`route`)

* **Sub-Steps (ORFS `Makefile` lines 529–547):**
  1. **`5_1_grt.odb`** ([`global_route.tcl`](../../orfs_config/flow_scripts/global_route.tcl) + [`fastroute.tcl`](../../orfs_config/flow_scripts/fastroute.tcl)) — [`chapter_5_1_global_route.md`](chapter_5_1_global_route.md) — **COMPLETE ✅ (`0/0/0` overflow, `28.73%` usage, `259.0 MHz`, `0` antennas, `21:44.51`)**
  2. **`5_2_route.odb`** ([`detail_route.tcl`](../../orfs_config/flow_scripts/detail_route.tcl)) — **Ready Next ⏳**
  3. **`5_3_fillcell.odb` $\rightarrow$ `5_route.odb`** ([`fillcell.tcl`](../../orfs_config/flow_scripts/fillcell.tcl)) — **Pending ⏳**
* **Stage 5.1 Artifacts:** [`5_1_grt.json`](artifacts/5_1_grt.json) | [`5_global_route.rpt`](artifacts/5_global_route.rpt) | [`5_1_grt.log`](artifacts/5_1_grt.log) | [`5_1_grt.sdc`](artifacts/5_1_grt.sdc)
