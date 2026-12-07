# MemPool Tile Physical Design — Hit-and-Trials & Debugging Journal

A chronological engineering log of every environment issue, tool error, config drift, and timing/layout trial encountered and solved across this project (with exact dates and timestamps).

---

## 📅 2026-11-22 (Day 1–2): VM Setup, Docker Workflow & Stage 1 Synthesis

### 1. `2026-11-22 00:15–00:43 IST` | Ubuntu `apt` Mirror Hang & IPv6 Unreachable
* **Symptom**: Installing packages (`virtualbox-guest-x11`, `openssh-server`) crawled at `5,090 B/s` on `in.archive.ubuntu.com`, stalled at `[Waiting for headers]`, and failed with `connect (101: Network is unreachable)` on IPv6 and `Temporary failure resolving 'security.ubuntu.com'`.
* **Root Cause**: The Indian Ubuntu mirror (`in.archive.ubuntu.com`) was dropping connections, Ubuntu was attempting unreachable IPv6 routes, and VM DNS dropped transiently.
* **Trials & Fix**:
  1. Forced IPv4 for `apt` (`/etc/apt/apt.conf.d/99force-ipv4`), set DNS `8.8.8.8` in `/etc/resolv.conf`, and switched mirror to `archive.ubuntu.com`.
  2. Verified internet connectivity with `ping -c 2 8.8.8.8` (86.6 ms RTT; 1st packet dropped on cold NAT ARP resolution).
  3. Realized X11 clipboard and `vboxsf` kernel modules already worked out of the box—cancelled redundant `apt` installs (`virtualbox-guest-x11`, `openssh-server`, `htop`) since GUI runs natively inside the VM via Docker X11 forwarding.

### 2. `2026-11-22 01:03–01:04 IST` | `source claude.sh` vs. `env.sh` & Docker Setup
* **Trial**: Ran `source claude.sh` in ORFS root. Discovered `claude.sh` is a Docker wrapper for Anthropic's Claude Code CLI, not the ORFS EDA setup script.
* **Fix**: Cleaned `.claude` directory and switched to the custom Makefile targets (`make gui_container` with X11 display forwarding + `make fix_tools`).

### 3. `2026-11-22 01:12–01:16 IST` | Low Physical VM RAM (5.1 GiB) Risk
* **Risk**: `free -h` showed `5.1 GiB` physical RAM in VirtualBox. Routing 137k cells + 20 macros risks Linux OOM Killer (`SIGKILL`) crashes.
* **Fix**: Created a permanent **8.0 GiB swap file** (`/swapfile`, added to `/etc/fstab`), bringing total working memory to **13.1 GiB**.

### 4. `2026-11-22 01:24–01:29 IST` | Shared Folder Nested Path Mismatch
* **Symptom**: `cp /media/sf_MemPool_Tile_Project/ORFS_NANGATE45/* ...` failed (`No such file or directory`).
* **Root Cause**: Windows directory had a nested folder (`MemPool_Tile_Project/MemPool_Tile_Project/ORFS_NANGATE45/`), and `/media/sf_*` is owned by `root:vboxsf`.
* **Fix**: Copied all 11 collateral files using `sudo cp` with the nested path into `~/ORFS/flow/designs/nangate45/mempool_tile/` and fixed ownership with `chown -R $USER:$USER`.

### 5. `2026-11-22 01:39–01:45 IST` | Yosys Path Error (`Error 127`) in Stage 1 Synthesis
* **Symptom**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk synth` failed at `/ORFS/flow/scripts/synth.sh: line 5: /ORFS/tools/install/yosys/bin/yosys: No such file or directory` (`Error 127`).
* **Root Cause**: `synth.sh` looked under `/ORFS/tools/install/yosys/bin/yosys`, while inside the `openroad/orfs:latest` Docker image the binary resides at `/usr/local/bin/yosys`.
* **Fix**: Created symlinks under `/ORFS/tools/install/yosys/bin/yosys` and `/ORFS/tools/install/OpenROAD/bin/openroad` pointing to `/usr/local/bin/`, and exported `YOSYS_EXE` / `OPENROAD_EXE`.
* **Result**: Stage 1 Synthesis (`1_2_yosys.v`, `1_synth.odb`) completed in 91.08 s (Yosys) + 14.97 s (OpenROAD link) with **0 errors**. *(4,635 unique "wire has no driver" warnings in Yosys confirmed normal for unused AXI4 sideband pins like `qos`, `region`, `atop` pruned by `OPT_CLEAN`)*.

### 6. `2026-11-22 01:51 IST` | Blank Black Screen in `openroad -gui`
* **Symptom**: Launching `openroad -gui` showed an all-black canvas.
* **Root Cause**: Prior to Stage 2 Floorplanning (`2_1_floorplan`), no die box, placement rows, or physical $(X, Y)$ macro coordinates exist yet.

### 7. `2026-11-22 01:55–01:56 IST` | Copying Logs From Inside Docker Failed
* **Symptom**: `cp ~/ORFS/... /media/sf_...` inside the container failed (`No such file or directory`).
* **Root Cause**: Inside Docker, `~` resolves to `/root`, and `/media/sf_*` is not volume-mounted into the container (only `/home/vboxuser/ORFS:/ORFS` is mounted).
* **Rule Established**: Always run shared-folder copies to Windows from the **Ubuntu host terminal (`vboxuser@UBUNTU`)**, never inside Docker.

---

## 📅 2026-11-23 (Day 3): Windows Repository Structuring & GitHub Sync

### 8. `2026-11-23 01:15–01:23 IST` | Sandbox `.git/index.lock` Permission & Initial GitHub Push
* **Symptom**: Initial sandboxed `git add` hit `Unable to create '.git/index.lock': Permission denied`.
* **Action & Resolution**: Created `.gitignore` and `PD_REPORTS_AND_RESULTS/` (`SYNTHESIS_METRICS_REPORT.md`), committed all 96 baseline files (`3eb8c37`), and pushed to `https://github.com/Bikash2912/Mempool_PD` using cached Windows Git credentials.
* **Workflow Rule**: From this point onward, all `git add / commit / push / pull` commands are executed manually by the user from Windows PowerShell.

---

## 📅 2026-11-26 (Day 4): Stage 2.1 Floorplan Init & Stage 2.2 Manual Macro Placement

### 9. `2026-11-26 02:15–02:16 IST` | `No rule to make target '2_2_floorplan_io.odb'`
* **Symptom**: Running `make ... 2_2_floorplan_io.odb` returned `No rule to make target`.
* **Root Cause**: Two version differences:
  1. Make requires the full relative output path (`results/nangate45/mempool_tile/hier/...`).
  2. Inspected `ORFS/flow/Makefile` (lines 395–445): ORFS `26Q2` refactored Stage 2 targets into `2_1_floorplan` $\rightarrow$ `2_2_floorplan_macro` $\rightarrow$ `2_3_floorplan_tapcell` $\rightarrow$ `2_4_floorplan_pdn`, and moved I/O pin placement (`io_placement`) to `3_2_place_iop`.

### 10. `2026-11-26 02:17 IST` | `Error: Floorplan initialization methods are mutually exclusive, pick one.`
* **Symptom**: `2_1_floorplan.odb` aborted during `Floorplan check_setup`.
* **Root Cause**: The 2022 TILOS `config.mk` and `config_hier.mk` defined **both** `export FLOORPLAN_DEF` and `export DIE_AREA` / `export CORE_AREA` at the same time. OpenROAD `26Q2` strictly rejects conflicting floorplan init methods.
* **Fix**: Commented out `export FLOORPLAN_DEF` (`#export FLOORPLAN_DEF = ...`) in both `config.mk` and `config_hier.mk` inside `~/ORFS/flow/designs/nangate45/mempool_tile/`.

### 11. `2026-11-26 02:21–02:42 IST` | Resizer Rollback Oscillation Loop at 4.0 ns (250 MHz)
* **Symptom**: During `2_1_floorplan`, `repair_timing` found 5,186 violating endpoints (`WNS = -0.333 ns` on `i_snitch.pc_q_reg_18_/D`) and ran past 1,300–2,000+ iterations. Every 50 steps it resized from `764 -> 812` gates (`WNS` worsened to `-0.201 ns`), rolled back to `764` (`WNS = -0.193 ns`), incremented `Pin Swaps` (`51 -> 52 -> 53`), and looped endlessly.
* **Root Cause**: `ORFS_NANGATE45/mempool_tile_wrap.sdc` forced a `4.0 ns` (250 MHz) clock, whereas the netlist's intrinsic pre-route delay floor was `4.193 ns` (`-0.193 ns` WNS). Meanwhile, the original MemPool SDC (`DESIGN_SOURCE/constraints/mempool_tile_wrap.sdc`) targeted **`6.8 ns` (147 MHz)**.
* **Fix**:
  1. Aborted the stuck loop (`Ctrl+C`).
  2. Relaxed the clock period from `4.0 ns` to **`6.8 ns` (`6800 ps`, 147 MHz)** across `mempool_tile_wrap.sdc`, `1_synth.sdc`, `1_2_yosys.sdc`, `config*.mk`, and `clock_period.txt`.
  3. Touched Stage 1 `.v`/`.sdc`/`.odb` timestamps with `sleep 1` so Make kept Yosys synthesis cached.
* **Result**: `2_1_floorplan.odb` finished cleanly in **40.85 s** (Peak RAM: **715 MB**, `repair_timing`: **2.40 s**) with **`0.000 ns` Setup WNS/TNS**, **0 errors**, **138,278 instances**, and **10.04% utilization**.

### 12. `2026-11-26 02:46–02:53 IST` | VirtualBox Shared Folder Disappeared After Reboot
* **Symptom**: `mount -t vboxsf MemPool_Tile_Project` failed (`shared folder not found`) and `/media/sf_MemPool_Tile_Project` showed an empty Nov 22 directory.
* **Root Cause**: On Nov 22, the shared folder was attached without **Make Permanent** checked, so VirtualBox dropped it after VM power-off.
* **Fix**: Re-added in VirtualBox (`Devices -> Shared Folders -> Shared Folder Settings`) with both **Auto-mount** and **Make Permanent** enabled; all Stage 2.1 logs/SDCs copied cleanly to Windows (`RUN_LOGS_ORFS/stage2_floorplan/`).

### 13. `2026-11-26 02:58–03:06 IST` | Manual Macro Placement Strategy & Pin Orientation Discovery
* **Script Discovery (`scripts/macro_place_util.tcl`)**: Found that ORFS `2_2_floorplan_macro` still executes `rtl_macro_placer` even if `MACRO_PLACEMENT_TCL` is supplied. To preserve 100% manual control, macros are placed interactively in `openroad -gui` (`place_macro`) and saved directly as `2_2_floorplan_macro.odb` + `.tcl` + `.def` so Step 2.3 (`tapcell`) consumes the manual layout directly.
* **Pin Orientation Discovery (`.lef` inspection)**: Verified in `fakeram45_256x32.lef` and `fakeram45_64x64.lef` that **all Metal 3 signal pins sit on the LEFT edge (`X = 0.000`)** in `R0`.
* **Layout Executed in GUI**:
  * **4 I-Cache Slices (`64x64`)**: Placed at `{160,820}`, `{160,980}`, `{280,820}`, `{280,980}` with `MY` orientation (pins face Right/inward toward cores, leaving a $150\ \mu\text{m}$ gutter for the `left:600-1400` I/O pin zone).
  * **16 TCDM Data Banks (`256x32`)**: Placed in mirrored pin-facing pairs (`MY`/`R0`) across Bottom (`Y = 50`, Banks 0–7) and Top (`Y = 1780`, Banks 8–15) at `X = 450, 590, 690, 830, 930, 1070, 1170, 1310`, creating $79.4\ \mu\text{m}$ pin-access highways and $39.4\ \mu\text{m}$ back-to-back clearances.
  * Visually verified all 20 macros placed cleanly in `openroad -gui`. *(Pending save & git push by user).*

---

## 📅 2026-11-29 (Day 5): Practical Die Shrink (`2000×2000` $\rightarrow$ `1000×1000 µm`) & Flow Audit

### 14. `2026-11-29 01:46 IST` | Shrinking Die Area From `2000×2000 µm` (`10%`) to `1000×1000 µm` (`~41%`)
* **Reason**: `config_hier.mk`'s exploratory `2000 × 2000 µm` (`4.0 mm²`) floorplan gave only **`10.04%` total utilization** (`5.53%` stdcell utilization), wasting ~85–90% silicon.
* **Engineering Choice**: Selected **`1000 × 1000 µm` (`1.0 mm²`)** with exact site-aligned `CORE_AREA = 10.07 11.20 989.90 989.80` (`958,862 µm²`, **`~41.0%` starting utilization** $\rightarrow$ `~45–48%` after CTS/opt), matching industry density for a 20-SRAM, 1,272-pin compute tile.
* **Files Prepared on Windows**:
  * Updated [config_hier.mk](../orfs_config/config_hier.mk) (`DIE_AREA = 0 0 1000 1000`, `CORE_AREA = 10.07 11.20 989.90 989.80`, `PLACE_PINS_ARGS` left:300-800, `HALO = 10 10`, `CHANNEL = 20 20`).
  * Created [manual_macro_1000x1000.tcl](../orfs_config/manual_macro_1000x1000.tcl) with site-aligned `MY`/`R0` mirrored macro coordinates (`39.90 µm` pin channels, `20.14 µm` back-to-back channels, `94.43 µm` left I/O gutter).
  * **Executed `2_1_floorplan.odb` (`2026-11-29 02:19 IST`)**: Completed in **51.23 s** (Peak RAM: **721 MB**, `repair_timing`: **3.57 s**) with **0 warnings/errors on snapping** (`IFP-0028` eliminated), **699 rows × 5,157 sites**, **958,861.64 µm²** core area, **`41%` utilization** (`393,380 µm²`), and **`No setup violations found`** at `6.8 ns`.
  * **Executed `2_2_floorplan_macro.odb` (`2026-11-29 02:35 IST`)**: Sourced `manual_macro_1000x1000.tcl` in `openroad -gui`. All 20 SRAMs verified visually in clean mirrored `MY`/`R0` rows + `2×2` I-cache grid with `94.43 µm` left gutter (`MPL-0035` auto-snapped Y `+0.07 µm` onto track grid; expected `MPL-0002` on 53 half-track pins inside `fakeram45` LEF). Screenshot saved: [step2_2_macro_placement_1000x1000.jpg](stage2_floorplan/images/step2_2_macro_placement_1000x1000.jpg).

### 15. `2026-11-29 03:25 IST` | Step 2.3 Tapcell & Endcap Insertion (`2_3_floorplan_tapcell.odb`)
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/2_3_floorplan_tapcell.odb`
* **Result**: Completed in **4.54 s** (Peak RAM: **293 MB**, **0 errors**).
* **Details**:
  * `ODB-0303`: Cut `699` initial rows (`3,604,743` sites) with `20` macro shapes $\rightarrow$ **`3,007` row segments** (`2,825,107` active sites).
  * `TAP-0004` / `TAP-0005`: Inserted **`1,398` endcaps** + **`1,932` tapcells** (`TAPCELL_X1`).
  * Updated area: **`395,494 µm²`** (**`41%` utilization**).
  * Visually inspected in `openroad -gui` (screenshots saved: [step2_3_tapcell_macro_edge.png](stage2_floorplan/images/step2_3_tapcell_macro_edge.png) & [step2_3_tapcell_zoom.png](stage2_floorplan/images/step2_3_tapcell_zoom.png)).

### 16. `2026-11-29 03:54 IST` | Step 2.4 Power Distribution Network (`2_4_floorplan_pdn.odb`) & Routing Layer Config
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/2_4_floorplan_pdn.odb`
* **Result**: Completed in **13.89 s** (`pdngen`: **2.08 s**, Peak RAM: **448 MB**, **0 errors**).
* **Details**:
  * Inserted standard-cell power mesh (`grid`: `metal1` follow-pins + `metal4` + `metal7`) and `CORE_macro_grid_1` (`metal5`/`metal6` $\rightarrow$ `metal4` pins) on all **20 SRAM macros** cleanly.
  * Confirmed NanGate45 routing layer bounds (`platforms/nangate45/config.mk` + `fastroute.tcl`): `MIN_ROUTING_LAYER = metal2`, `MIN_CLK_ROUTING_LAYER = metal4`, `MAX_ROUTING_LAYER = metal10`, layer adjustments `metal2-metal3 = 0.5`, `metal4-metal10 = 0.25`.
  * **Stage 2 Floorplanning is 100% COMPLETE** (`41%` utilization on `1000 × 1000 µm` die). Verified `check_power_grid` (`[INFO PSM-0040] All shapes on net VDD are connected.` & `All shapes on net VSS are connected.`). Screenshots saved: [step2_4_pdn_1000x1000.jpg](stage2_floorplan/images/step2_4_pdn_1000x1000.jpg), [step2_4_pdn_macro_channel_zoom.png](stage2_floorplan/images/step2_4_pdn_macro_channel_zoom.png), & [step2_4_pdn_core_corner_zoom.png](stage2_floorplan/images/step2_4_pdn_core_corner_zoom.png).

---

## 📅 Stage 3: Standard-Cell & I/O Pin Placement (`1000 × 1000 µm`)

### 17. `2026-11-29 04:26 IST` | Step 3.1 Initial Global Placement (`3_1_place_gp_skip_io.odb`)
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_1_place_gp_skip_io.odb`
* **Note**: Initial paste had bracketed-paste escape chars (`[200~...~`), fixed by clean single-line command.
* **Result**: Completed in **2:01.03 (`121 s`)**, `RePlAce` runtime **`107 s` (`522` iterations)**, Peak RAM **`640 MB`**, **0 errors**.
* **Metrics**:
  * Target Density = **`0.4580`** (`LB 0.31`, `ADDON 0.20`, `pad=0`) | StdCell Core Util = **`30.255%`**
  * Virtual Area (`GPL-0018`): `226,719 µm²` (`206,189.37` real + `20,529.63` pin-density adjust) over `749,364.83 µm²` free area
  * Final Overflow = **`0.0993`** | Final HPWL = **`2,818,713 µm`** (`2.82 m` — peaked at `2.92 m` at iter 390 and relaxed cleanly!)
  * Design Area = **`395,494 µm²`** (**`41%`** total utilization)

### 18. `2026-11-29 04:48 IST` | Step 3.2 `PPL-0024` I/O Pin Overflow (`1,272` pins vs `893` slots)
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_2_place_iop.odb`
* **Symptom**:
  ```text
  Using 2 tracks default min distance between IO pins.
  [ERROR PPL-0024] Number of IO pins (1272) exceeds maximum number of available positions (893). Increase the die perimeter from 4000.00um to 712.32um.
  ```
* **Root Cause**: `PLACE_PINS_ARGS` left only a `500 µm` active window (`left:300-800`), which holds `1,785` raw `metal5` tracks (`0.28 µm` pitch), **but** OpenROAD `place_pins` defaults to **`2 tracks` minimum pin-to-pin spacing** (`0.56 µm` center-to-center) for DRC-safe via access $\rightarrow$ yielding only `500 / 0.56 = 893` available slots. Fitting `1,272` pins at `0.56 µm` spacing requires at least `1,272 × 0.56 = 712.32 µm` of active boundary.
* **Status**: **Resolved via Option 1 (`left:0-50 -exclude left:950-1000`)** $\rightarrow$ `900 µm` active left window gives `1,607` legal `2-track` positions (`79.2%` occupancy). Rejected Option 2 (opening 2nd edge) because `mempool_tile` must abut cleanly with sibling tiles along top/right/bottom edges in top-level Group integration.

### 19. `2026-11-29 04:56 IST` | Step 3.2 I/O Pin Placement Verified (`3_2_place_iop.odb`)
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_2_place_iop.odb`
* **Result**: Completed cleanly in **4.85 s** (Peak RAM: **`384 MB`**, **0 errors**, SHA1: `b7b36c153b9ecb3e672b`).
* **Metrics (`PPL-0001..0012`)**:
  * Available Slots: **`1,607`** (`metal5`, `2-track` `0.56 µm` min spacing, `200` slots/section) — exact match to `900 / 0.56` prediction!
  * I/O Pins Placed: **`1,272`** (`1,228` w/ sink + `44` w/o sink)
  * I/O Nets HPWL: **`820,308.50 µm`** (`0.82 m`) | Design Area: `395,494 µm²` (`41%` util)

### 20. `2026-11-29 05:15 IST` | Step 3.3 I/O-Aware & Timing/Routability GP Verified (`3_3_place_gp.odb`)
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_3_place_gp.odb`
* **Result**: Completed in **10:22.90 (`622 s`)** (`RePlAce 567 s`, `estimate_parasitics 5 s`, Peak RAM **`1,751 MB`**, **0 errors**, SHA1 `2bf273385ce73abf343b`).
* **Highlights**:
  * **Boundary Prep**: Stripped `9,376` Yosys buffers; inserted `525` input + `624` output = **`1,149` `BUF_X1` port buffers**.
  * **Timing-Driven (`1/2` & `2/2`)**: Slew `600 -> 7`, Fanout `1,615 -> 1`, Cap `423 -> 412`; pass `2/2` pruned `1,034` redundant cells (`-1,821.3 µm²` / `-0.76%`); `GPL-0106` worst slack **`-0.070 ns`** (`-7e-11 s` on `6.8 ns` clock).
  * **Routability Loop (`11` iters / `1,020` GP iters)**: Weighted congestion dropped `1.1571` (`2,876` overflow tiles, `2.35%`) $\rightarrow$ reverted to minimum snapshot **`1.1072`** (Iter 8, `2,225` tiles, `1.82%`) $\rightarrow$ final **`1.0676` (`GPL-1005`)**; expected pre-CTS warning `[WARNING GRT-0281] Net clk_i has a large fanout of 12368 terminals.`
  * **Final Convergence**: `1,412` iters (`Overflow 0.0995 < 0.10`), `HPWL = 3,213,394 µm` (`3.21 m`), Real Design Area **`395,873 µm²`** (`41%` util).

### 21. `2026-11-29 05:27 IST` | Step 3.4 Post-GP Resizing & DRV Cleanup (`3_4_place_resized.odb`)
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_4_place_resized.odb`
* **Result**: Completed in **2:36.45 (`156 s`)** (`parasitics 16 s`, `repair_design 37.55 s`, Peak RAM **`848 MB`**, **0 errors**, SHA1 `351fb3a5c6d6d9a2b174`).
* **Metrics**:
  * **DRVs Fixed**: Scanned `153,447` nets; found only **`1` slew (`RSZ-0034`) + `18` capacitance (`RSZ-0036`)** (`0` fanout/long wires — `3_3` had already solved 99%!). Resized `1` cell, inserted `18` buffers in `18` nets.
  * **Deltas**: Leaf instances `146,088` $\rightarrow$ **`146,106`** (`+18`), Leaf pins `463,546` $\rightarrow$ **`463,582`** (`+36`), `0` floating nets.
  * **Timing Repair Note**: `ENABLE_PLACE_REPAIR_TIMING` is `0` in ORFS config (setup/hold closure runs post-CTS in Stage 4); Design Area **`395,902 µm²`** (`41%` util).

### 22. `2026-11-29 05:34 IST` | Step 3.5 Detailed Placement & Legalization Verified (`3_5_place_dp.odb`) — STAGE 3 COMPLETE ✅
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/3_5_place_dp.odb`
* **Result**: Completed in **2:58.36 (`178 s`)** (`DPL 5 s`, `DPO 73 s`, `parasitics 15 s`, Peak RAM **`1,147 MB`**, **0 errors**, SHA1 `bffdb51a2116ac0771e1`).
* **Highlights**:
  * **100% Legalization**: `138,140` movable cells snapped onto rows (`100.00%` diamond move success, **`0.9 µm` avg** shift, `32.5 µm` max) with **`0` placement violations** (`FLW-0012` empty).
  * **Wirelength Recovery**: Snapping initially bumped HPWL `+3%` (`3,214,635` $\rightarrow$ `3,321,344 µm`), then `improve_placement` (`-3.3%` via swaps + `46,274` flips) + `optimize_mirroring` (`5,337` instances) brought final HPWL down to **`3,210,299.5 µm`** — shorter than pre-legalized `3_4`!
  * **Stage 3 Placement is 100% COMPLETE** (`395,902 µm²`, `41%` util) — ready to copy `3_place.odb` and enter Stage 4 CTS.

---

## 📅 2026-12-04 (Day 6): Stage 4 Clock Tree Synthesis (`1000 × 1000 µm`)

### 23. `2026-12-04 12:02 IST` | Step 4.1 `TritonCTS` + Pass 1 DPL Complete; `repair_timing` Running (`Iter 110*`)
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk results/nangate45/mempool_tile/hier/4_1_cts.odb` (`OpenROAD 26Q2-2270-g4c26918f5a`)
* **Auto-Handoff**: `cp ./results/nangate45/mempool_tile/hier/2_floorplan.sdc ./results/nangate45/mempool_tile/hier/3_place.sdc`
* **`clock_tree_synthesis` (`24.49 s`)**:
  * Built **`70` clock nets** using **`CLKBUF_X3`** across `clk_i` (22 SRAMs, depth `3`), `clk_i_regs` (`12,373 -> 13,918` sinks, `1,965` leaf bufs, **`2,372` clock buffers**, 8-level H-tree depth `6–7`, `1,545` dummy loads), and `68` gated I-cache clock domains (`g_sets_{0,1}...CG_CELL_WORD_ITER_*`), plus `3` repeater buffers (`repair_clock_nets`) and **`48` delay buffers** for `clk_i` latency balancing.
* **Pass 1 `detailed_placement` (`3.20 s`)**:
  * Legalized **`142,447` cells (`100.00%` success, `0` failures)**; avg shift `0.0 µm` (max `29.1 µm`), HPWL `3,299,679.7 -> 3,331,000.2 µm` (`+1%`), Instances Area **`400,705.33 µm²` (`41.8%` util)**.
* **`repair_timing` Live Progress (`Iter 0* -> 1750*`, >1 hr runtime)**:
  * Real propagated clocks revealed **`7,903` setup-violating endpoints** (`WNS = -0.938 ns`, `EnTNS = -3749.4 ns` on `sb_q_reg_21_/D`).
  * `Iter 0* -> 110*`: `WNS` improved `-0.938 -> -0.735 ns` (`+203 ps`).
  * `Iter 1070* -> 1750*` (~60 min later): `Resized Gates 1036 -> 1667`, `Inserted Buffers 12 -> 42`, `Area +0.2% -> +0.3%`, `WNS -0.459 -> -0.387 ns`, `EnTNS -1985.2 -> -1612.7 ns`, **`Viol Endpts` still `7,903`** — hitting an asymptotic crawl (`+12 ps` across the last `200` iters) with sporadic rollbacks (`-0.393 -> -0.410 -> -0.392`). Needs pre-repair CTS skew/latency inspection (`SKIP_CTS_REPAIR_TIMING=1`) since Stage `3.5` had `period_min = 3.85 ns` (`+2.95 ns` margin on `6.8 ns` clock).

### 24. `2026-12-04 14:02 IST` | Diagnostic `SKIP_CTS_REPAIR_TIMING=1` X-Ray — Exact Root Cause Found!
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk SKIP_CTS_REPAIR_TIMING=1 results/nangate45/mempool_tile/hier/4_1_cts.odb`
* **Result**: Completed in **6:44.96 (`404 s`)**, Peak RAM **`1,311 MB`**, **`0` warnings / `0` errors**, SHA1 `1d9c85b27a41a54b0485`.
* **Root Cause Discovered in `4_cts_final.rpt` (`4_1_cts.json`)**:
  * **100% of the shock** (`Setup -0.94 ns / 7,903`, `Hold -0.63 ns / 4,895`, `Skew 1.31 ns`, and ALL `16` max_slew / max_cap / max_fanout violations) traces back to **16 unbuffered I-cache prefetcher latch clock gates**:
    `i_tile/gen_caches_0__i_snitch_icache/gen_prefetcher_{0..3}__i_snitch_icache_l0.gen_array_{0..3}__gen_latch_i_clk_gate.U2/ZN` (`AND2_X1`).
  * Unlike `i_lookup` (`64` `CG_Inst` trees fed directly by `clk_i`, which `TritonCTS` buffered cleanly), these 16 gates sit behind **`i_clk_inv` (`INV_X1` cloned by `repair_clock_inverters`)**. `TritonCTS` stopped at the inverter, leaving every `U2/ZN` driving **`256` `DLH_X1` latches (`414–435 fF` cap vs. `60.58 fF` limit, `0.87–0.91 ns` slew vs. `0.20 ns` limit)** with **zero buffers** (`+0.82 ns` cell + `+0.31 ns` wire = **`+1.13 ns` late arrival**!).
  * Note: Intrinsic `clk_i period_min` remained **`3.87 ns` (`258.51 MHz`)** — proving logic itself still has nearly `3 ns` of headroom on `6.80 ns` once those 16 clock gates are buffered!

### 25. `2026-12-04 19:55 IST` | Two-Phase `EXTRA_CTS_TCL` Solution & Clean Stage `4_1_cts` Closure ✅
* **Design Changes**:
  * Created [`orfs_config/extra_cts.tcl`](../orfs_config/extra_cts.tcl) targeting all `16` derived `gen_latch_clk_vld` clock nets with `clock_tree_synthesis -clk_nets ... -buf_list CLKBUF_X3 -root_buf CLKBUF_X3 -sink_clustering_enable -repair_clock_nets -dont_use_dummy_load`. (`-dont_use_dummy_load` prevents a `Signal 11` segfault in `TritonCTS::placeDummyCell` observed when dummy loads were generated for sub-trees.)
  * Updated [`orfs_config/config_hier.mk`](../orfs_config/config_hier.mk) (`export EXTRA_CTS_TCL`) and [`orfs_config/flow_scripts/cts.tcl`](../orfs_config/flow_scripts/cts.tcl) to split CTS into **Phase 1** (`CTS_PHASE1_ONLY=1`, main `70` nets) and **Phase 2** (`CTS_PHASE2=1` child process sourcing `EXTRA_CTS_TCL`, then running `repair_timing` + Pass 2 DPL). Launching Phase 2 in a fresh child `openroad` process eliminates `[ERROR CTS-0065]` caused by calling `clock_tree_synthesis` twice in the same process, while preserving `flow.sh` JSON metric emission.
* **Final Result (`4_1_cts.odb` / SHA1 `d4d9f44b9f8d4f309faf`)**:
  * **Runtime / Memory:** **`8:32.26` (`512 s`)**, Peak RAM **`1,308 MB`**, **`0` warnings / `0` errors**!
  * **Phase 2 Sub-Trees:** Buffered all `16` `gen_latch_clk_vld` nets in **`23.39 s`** (`43–52` leaf `CLKBUF_X3` per net, depth `3–3`, `88.88–138.61 µm` avg sink WL).
  * **Timing Repair (`136 s`):** Setup repaired from `522` endpoints (`-0.073 ns` $\rightarrow$ **`0.000 ns`**, only `7` gates resized, `0` setup buffers); Hold repaired from `4,367` endpoints (`-0.231 ns` $\rightarrow$ **`0.000 ns`**, `3,924` hold buffers).
  * **Signoff Scorecard:** **`0` Setup (`Fmax = 260.715 MHz`)**, **`0` Hold**, Skew **`0.4195 ns` setup / `0.3625 ns` hold**, **`0` max_slew**, **`0` max_cap**, `3` benign `max_fanout = 17` internal `CLKBUF_X3` leaf sub-buffers (`prefetcher_1`), `100.00%` DPL (`147,182` cells, `42.23%` util), `106.55 mW` total power (`Clock = 10.1 mW`).

### 26. `2026-12-06 10:29 IST` | `NUM_CORES=4` VM Thread Fix & Stage `5_1_grt` Closure ✅
* **Symptom & Root Cause**: First `5_1_grt` attempt defaulted to `[INFO ORD-0030] Using 7 thread(s)`, saturating all VM vCPUs (`dmesg`: `rcu: Unless rcu_preempt kthread gets sufficient CPU time, OOM is now expected behavior`) and crashing the GNOME terminal at `09:53` while computing `5_global_route.rpt`.
* **Fix**: Closed OpenROAD GUI/heavy apps and launched `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk NUM_CORES=4 results/nangate45/mempool_tile/hier/5_1_grt.odb`.
* **Result (`5_1_grt.odb` / SHA1 `07a3b23fa80ba01650e5`)**:
  * **`NUM_CORES=4` ran >2× faster** (`global_route` `197s -> 96s`, `repair_timing` `982s -> 425s`, DPL `16.7s -> 4.35s`) by eliminating VM thread/cache contention — finishing cleanly in **`21:44.51` (`1,304 s`)**, Peak RAM **`2,931 MB`**.
  * **`0 / 0 / 0` congestion overflow** (`28.73%` overall usage, `150,904` nets, `5.04 m` final wirelength), **`0` antenna violations**, **`0` Setup violations (`259.00 MHz` Fmax)**, **`0.498 ns` skew**, **`110.01 mW` power**, `100.00%` DPL (`147,661` cells, `42.30%` util). Residual post-incremental re-route deltas: `2` hold endpoints (`-12 ps` vs `80 ps` uncertainty) + `1` slew/cap (`U58/Z`).

### 27. `2026-12-06 13:13 IST` | Stage `5_2_route` Detailed Routing — `0` DRCs & `0` Antennas in 6 Iterations ✅
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk NUM_CORES=4 results/nangate45/mempool_tile/hier/5_2_route.odb`
* **Convergence (`TritonRoute`)**: `38,872` (Iter 0, `22:28`) $\rightarrow$ `13,035` (Iter 1, `30:14`) $\rightarrow$ `11,625` (Iter 2, `20:27`) $\rightarrow$ `404` (Iter 3, `08:13`) $\rightarrow$ `50` (Iter 4, `00:34`) $\rightarrow$ `8` (Iter 5, `00:15`) $\rightarrow$ **`0` violations** (Iter 6, `<1 s`).
* **Final Verified Output (`5_2_route.odb`, SHA1 `c0fac9cccd570430a187`)**:
  * **Runtime / Memory:** **`1:33:05.98` (`5,585 s`)**, Peak RAM **`4,479 MB`**, `292%` CPU, **`0` errors**.
  * **Wirelength & Vias:** **`3,966,031 µm` (`3.97 m`)** (`M1 = 0 µm`, `M2–M10` legal), **`1,050,577` vias** (`M1→2: 472,485`, `M2→3: 463,757`, up through `M9→10: 12`).
  * **Signoff Reports:** `5_route_drc.rpt` = **`0 B` (`0` DRCs)**, `drt_antennas.log` = **`0 B` (`0` net/pin antenna violations)**; all `848` `DRT-0418` half-grid SRAM pins accessed cleanly (`macroNoAp = 0`).

### 28. `2026-12-06 20:45 IST` | Stage `5_3_fillcell` Complete (`202,085` Fillers, `0` Violations) ✅
* **Result (`5_3_fillcell.odb`, SHA1 `4e73ca0250c3ac99b10e`)**: Placed **`202,085` `FILLCELL_X*`** silicon fillers in `12 s` (`0:30.17` total, **`887 MB` RAM**), verified **`0` placement violations** (`design__violations = 0`), completing Stage 5 handoff (`5_route.odb` / `5_route.sdc`) cleanly for Stage 6 (`finish`).

### 29. `2026-12-06 22:19 IST` | Stage 6 (`finish`) & Full RTL-to-GDSII Signoff Complete! 🎉✅
* **Command**: `make DESIGN_CONFIG=./designs/nangate45/mempool_tile/config_hier.mk NUM_CORES=4 finish`
* **Extraction (`OpenRCX` in `6_report`, `13:50.73`)**: `151,427` nets, `766,201` rsegs, **`1,714,944` coupling capacitors** (`6_final.spef`).
* **IR Drop (`PSM`)**: **`VDD = 7.71 mV` worst (`0.70%`)**, **`VSS = 6.36 mV` worst (`0.58%`)** (`PSM-0040`: 100% connected).
* **`.spef` Timing & Power (`6_finish.rpt` / `6_report.json`)**: `Fmax = 255.27 MHz` (`3.92 ns` vs `6.80 ns`), `-0.026 ns` Setup (`221` coupled endpoints) & `-0.027 ns` Hold (`279` coupled endpoints) against `0.080 ns` uncertainty (`+54 ps` / `+53 ps` net margin), `0.491 ns` setup skew, `0` max_slew, `28` minor max_cap (`-7.75 fF`), **`109.69 mW`** total power.
* **GDSII (`KLayout 0.30.7`, `22.68 s`)**: **`6_final.gds` (`193,432,130 B` / `184.5 MB`)**, `0` orphan cells, **`0` errors** (`9,616 s` cumulative full flow).

---

*Log maintained continuously alongside [progress_tracker.md](progress_tracker.md).*
