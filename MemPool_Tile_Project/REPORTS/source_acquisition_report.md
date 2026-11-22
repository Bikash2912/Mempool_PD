# Source acquisition report
**Repos / commits**: see REPOSITORY_REVISIONS.txt (MemPool 41493e79..., TILOS 20eddb6b...). Both cloned shallow.
**Testcase**: `Flows/NanGate45/mempool_tile/` in TILOS MacroPlacement. Archive `scripts/OpenROAD/mempool_tile.tar.gz` (2,900,500 B) holds 10 files under a stale absolute path `home/ravi/zf4_home/OpenROAD-flow.bp_single_v3/.../flow/designs/nangate45/mempool_tile/`:
config.mk, config_hier.mk, fakeram45_256x32.{lef,lib}, fakeram45_64x64.{lef,lib}, fakeram45_64x256.{lef,lib} (unused), mempool_tile_wrap.v (20.9 MB, Synopsys DC R-2020.09, 1 Jun 2022), mempool_tile_wrap.sdc.
**Other collateral in TILOS**: netlist/ (also protobuf, CT grouping outputs), constraints/ (mempool_tile.sdc, mempool_tile_wrap.sdc), def/ (2 DEFs), scripts/cadence/ (Genus/Innovus), screenshots, run/README.md (placeholder).
**Technology files** (Enablements/NanGate45): NangateOpenCellLibrary tech LEF + macro LEF, typical Liberty, qrc/, plus fakeram45_* LEF/LIB for many sizes. Not copied (4 GB repo); your ORFS nangate45 platform supplies its own.
**Dependency list**: for the ORFS run: Nangate45 platform in ORFS, the 10 bundle files. For RTL work: TILOS Testcases/mempool/rtl (21 MB) or upstream + Bender deps (not fetched).
**DEF classification**: `mempool_tile_wrap_fp.def` = die + 1272 pins only (no components). `..._fp_placed_macros.def` = die + pins + 20 PLACED macros (reference macro placement). Die 900.03 x 900.06 um (UNITS 2000).
**SDC**: clk_i 4 ns (250 MHz) with 0.07 ns latency, 0.08 ns uncertainty; vclk_i; max_fanout 16; all data ports input/output delay 0 ns relative to clk_i, rst_ni 1.2 ns on vclk_i; scan_enable_i case analysis 0; tile_id false paths. ABC_CLOCK_PERIOD_IN_PS=4000 matches.
**Missing**: Verilog models for fakeram, GDS, reference run logs/reports, RTL deps, user's ORFS version.
