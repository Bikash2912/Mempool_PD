# ==============================================================================
# Manual Macro Placement for 1000 x 1000 um Die (MemPool Tile - NanGate45)
# Core BBox (site-aligned 0.19 x 1.40 um): (10.07, 11.20) to (989.90, 989.80)
# - Bottom Row (Banks 0-7):  Y = 30.80  (H=169.40 -> top=200.20, below left:300-800 pins)
# - Top Row    (Banks 8-15): Y = 800.80 (H=169.40 -> top=970.20, above left:300-800 pins)
#   Mirrored MY/R0 pairs: 39.90 um pin-facing channels, 20.14 um back-to-back channels
# - 4 I-Cache Slices (64x64, W=56.05, H=102.20): 2x2 MY grid at X=104.50, 200.45
#   Leaves 94.43 um open gutter from left core edge for 1,272 I/O pins!
# ==============================================================================

# Bottom Row: TCDM Banks 0-7 (fakeram45_256x32)
place_macro -macro_name {i_tile/gen_banks_0__mem_bank/genblk1_sram_instance} -location {264.29 30.80} -orientation MY
place_macro -macro_name {i_tile/gen_banks_1__mem_bank/genblk1_sram_instance} -location {364.80 30.80} -orientation R0
place_macro -macro_name {i_tile/gen_banks_2__mem_bank/genblk1_sram_instance} -location {445.55 30.80} -orientation MY
place_macro -macro_name {i_tile/gen_banks_3__mem_bank/genblk1_sram_instance} -location {546.06 30.80} -orientation R0
place_macro -macro_name {i_tile/gen_banks_4__mem_bank/genblk1_sram_instance} -location {626.81 30.80} -orientation MY
place_macro -macro_name {i_tile/gen_banks_5__mem_bank/genblk1_sram_instance} -location {727.32 30.80} -orientation R0
place_macro -macro_name {i_tile/gen_banks_6__mem_bank/genblk1_sram_instance} -location {808.07 30.80} -orientation MY
place_macro -macro_name {i_tile/gen_banks_7__mem_bank/genblk1_sram_instance} -location {908.58 30.80} -orientation R0

# Top Row: TCDM Banks 8-15 (fakeram45_256x32)
place_macro -macro_name {i_tile/gen_banks_8__mem_bank/genblk1_sram_instance}  -location {264.29 800.80} -orientation MY
place_macro -macro_name {i_tile/gen_banks_9__mem_bank/genblk1_sram_instance}  -location {364.80 800.80} -orientation R0
place_macro -macro_name {i_tile/gen_banks_10__mem_bank/genblk1_sram_instance} -location {445.55 800.80} -orientation MY
place_macro -macro_name {i_tile/gen_banks_11__mem_bank/genblk1_sram_instance} -location {546.06 800.80} -orientation R0
place_macro -macro_name {i_tile/gen_banks_12__mem_bank/genblk1_sram_instance} -location {626.81 800.80} -orientation MY
place_macro -macro_name {i_tile/gen_banks_13__mem_bank/genblk1_sram_instance} -location {727.32 800.80} -orientation R0
place_macro -macro_name {i_tile/gen_banks_14__mem_bank/genblk1_sram_instance} -location {808.07 800.80} -orientation MY
place_macro -macro_name {i_tile/gen_banks_15__mem_bank/genblk1_sram_instance} -location {908.58 800.80} -orientation R0

# Left-Center: 4 I-Cache Slices (fakeram45_64x64, MY -> pins face Right into core)
place_macro -macro_name {i_tile/gen_caches_0__i_snitch_icache/i_lookup/i_data/genblk1_fr_sp_instance0} -location {104.50 380.80} -orientation MY
place_macro -macro_name {i_tile/gen_caches_0__i_snitch_icache/i_lookup/i_data/genblk1_fr_sp_instance1} -location {104.50 511.00} -orientation MY
place_macro -macro_name {i_tile/gen_caches_0__i_snitch_icache/i_lookup/i_data/genblk1_fr_sp_instance2} -location {200.45 380.80} -orientation MY
place_macro -macro_name {i_tile/gen_caches_0__i_snitch_icache/i_lookup/i_data/genblk1_fr_sp_instance3} -location {200.45 511.00} -orientation MY
