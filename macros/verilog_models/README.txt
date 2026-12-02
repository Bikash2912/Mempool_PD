NO Verilog functional model of fakeram45_256x32 / fakeram45_64x64 is supplied.
- The ORFS bundle (mempool_tile.tar.gz) contains only .lef/.lib for the fakeram macros.
- The supplied gate-level netlist instantiates the masters as black boxes (no module definition in the 20 MB file).
- Enablements/NanGate45 in TILOS MacroPlacement carries LEF/LIB only (no .v, no .gds).
- Behavioural RAM in upstream RTL is the tc_sram module (tech_cells_generic dependency fetched by Bender; NOT fetched here).
Nothing was fabricated to fill this gap.
