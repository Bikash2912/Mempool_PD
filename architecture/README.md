# MemPool Tile — Architecture & Diagrams

Visual architecture, physical-design flow diagrams (`png/` 2x + `svg/` vector), and textual hierarchy/connectivity specifications for `mempool_tile_wrap`.

## Architectural Specifications ([`specs/`](specs/))

| File | Description |
| :--- | :--- |
| [`specs/architecture_report.md`](specs/architecture_report.md) | Verified block breakdown (4 Snitch cores, 16 TCDM banks, 2 KiB I-cache, sequential counts) |
| [`specs/tile_architecture.txt`](specs/tile_architecture.txt) | Detailed netlist-verified microarchitecture & parameter decoding |
| [`specs/extracted_hierarchy_diagram.txt`](specs/extracted_hierarchy_diagram.txt) | Exact module/instance hierarchy tree extracted from `mempool_tile_wrap.v` |
| [`specs/processor_memory_connectivity.txt`](specs/processor_memory_connectivity.txt) | Core-to-TCDM local/remote crossbar & AXI refill data paths |
| [`specs/conceptual_block_diagram.txt`](specs/conceptual_block_diagram.txt) | High-level conceptual ASCII block diagram |

## Diagrams (`png/` & `svg/`)

| # | Figure | Shows |
| :---: | :--- | :--- |
| | **Architecture** | |
| 01 | [tile_architecture](png/01_tile_architecture.png) | Complete tile: cores, I-cache, crossbars, 16 banks, ports |
| 02 | [module_hierarchy](png/02_module_hierarchy.png) | Instance tree with cells, flip-flops, latches, macros |
| 03 | [core_complex](png/03_core_complex.png) | Inside one Snitch core complex |
| 04 | [instruction_cache](png/04_instruction_cache.png) | L0, L1 lookup, miss and refill path |
| 05 | [three_routes_of_a_load](png/05_three_routes_of_a_load.png) | Local, remote and SoC access paths |
| 06 | [address_map](png/06_address_map.png) | Address bits to tile, bank, row; address scrambler |
| 07 | [sram_macros](png/07_sram_macros.png) | Both macros: ports, size, timing, pin edge |
| 08 | [tcdm_adapter](png/08_tcdm_adapter.png) | Atomics and LR/SC in front of each bank, state machine |
| 09 | [tile_pins](png/09_tile_pins.png) | The 1,272 pins by interface |
| | **Physical design** | |
| 10 | [pd_flow_status](png/10_pd_flow_status.png) | Six stages and current status |
| 11 | [file_handoff](png/11_file_handoff.png) | Files read and written per step |
| 12 | [floorplan_to_scale](png/12_floorplan_to_scale.png) | Macro placement reference, to scale |
| 13 | [floorplan_options](png/13_floorplan_options.png) | Reference, compact and current die comparisons |
| 14 | [clock_and_io_timing](png/14_clock_and_io_timing.png) | Clock and I/O budgets, active vs original SDC |
| 15 | [clock_target_debug](png/15_clock_target_debug.png) | Why 4.0 ns became 6.8 ns |
| | **Project and results** | |
| 16 | [tool_environment](png/16_tool_environment.png) | Windows, VM, Docker; what persists |
| 17 | [area_and_cells](png/17_area_and_cells.png) | Area, cell and register breakdown |
| 18 | [run_metrics](png/18_run_metrics.png) | Power, timing, run time, memory |
| 19 | [debug_timeline](png/19_debug_timeline.png) | Early debug timeline summary |

## How far to trust them

* **Traced from the 2022 gate netlist:** blocks, links, widths and counts in 01–05 and 09, counts in 02 and 17.
* **From HEAD RTL (newer than 2022 netlist):** address rules (05, 06) and adapter internals (08).
* **Inferred:** the four-tile, 16-core system in 06.
* **Note:** Diagrams `10–19` reflect the Stage 2.1 snapshot; live Stage 2.2–3.5 results and screenshots are tracked in [`../physical_design/progress_tracker.md`](../physical_design/progress_tracker.md) and [`../physical_design/metrics_ledger.md`](../physical_design/metrics_ledger.md).
