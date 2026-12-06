# Stage 5: Global & Detailed Routing (`route`)

* **Sub-Steps (ORFS `Makefile` lines 529–547):**
  1. **`5_1_grt.odb`** ([`global_route.tcl`](../../orfs_config/flow_scripts/global_route.tcl) + [`fastroute.tcl`](../../orfs_config/flow_scripts/fastroute.tcl)) — [`chapter_5_1_global_route.md`](chapter_5_1_global_route.md) — **COMPLETE ✅ (`0/0/0` overflow, `28.73%` usage, `259.0 MHz`, `0` antennas, `21:44.51`)**
  2. **`5_2_route.odb`** ([`detail_route.tcl`](../../orfs_config/flow_scripts/detail_route.tcl)) — [`chapter_5_2_detail_route.md`](chapter_5_2_detail_route.md) — **COMPLETE ✅ (`0` DRCs in `6` iters, `0` antennas, `3.97 m` wirelength, `1.05M` vias, `1:33:05.98`)**
  3. **`5_3_fillcell.odb` $\rightarrow$ `5_route.odb`** ([`fillcell.tcl`](../../orfs_config/flow_scripts/fillcell.tcl)) — [`chapter_5_3_fillcell.md`](chapter_5_3_fillcell.md) — **COMPLETE ✅ (`202,085` `FILLCELL_X*` placed, `0` viols, `30 s`)**
* **Stage 5 Artifacts:** [`5_1_grt.json`](artifacts/5_1_grt.json) | [`5_global_route.rpt`](artifacts/5_global_route.rpt) | [`5_2_route.json`](artifacts/5_2_route.json) | [`5_2_route.log`](artifacts/5_2_route.log) | [`5_route_drc.rpt`](artifacts/5_route_drc.rpt) | [`drt_antennas.log`](artifacts/drt_antennas.log) | [`5_3_fillcell.log`](artifacts/5_3_fillcell.log) | [`5_3_fillcell.json`](artifacts/5_3_fillcell.json)
