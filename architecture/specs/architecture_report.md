# Architecture report (see [../README.md](../README.md) for diagrams)
- Top: `mempool_tile_wrap` > `i_tile` (`mempool_tile_00000000_00001000`).
- **4 Snitch cores confirmed**: gen_cores_0..3__gen_mempool_cc_riscv_core (mempool_cc_00001000_3..0, each with i_snitch).
- **16 L1 scratchpad banks**: gen_banks_0..15 (tcdm_adapter + fakeram45_256x32), 16 KiB. Bank select = addr[5:2] (word interleaved) [RTL-HEAD, consistent with 12-bit tgt_addr ports].
- **Shared I-cache**: 2 KiB; netlist parameters decode to 256-bit lines, 32 lines, **2 ways** (not 4 as in the paper/brief). Data array = 4 x 64x64 macros width-sliced into 64x256. Tags in standard cells (L1_TAG_SCM=1 in HEAD RTL); L0 caches x4 in standard cells.
- Interconnect: stream_xbar + rr_arb_tree round-robin; TCDM master/slave ports north/northeast/east/local; AXI master port.
- Sequential cells: DFF family 12,339 (DFFR_X1 8,230; DFF_X1 4,038; DFFR_X2 30; DFFS_X1 35; DFFS_X2 1; DFFRS_X1 4; SDFF_X1 1) + latches 5,650 (DLH_X1 5,568, DLL_X1 82). Flat leaf cell count 137,347 (incl. 20 macros).
- **Benchmark flop count 18,278 NOT reproduced**: DFF+latch = 17,989 (difference 289); DFF-only = 12,339. The counting method behind the TILOS figure is unknown; do not quote 18,278 as verified.
- Unresolved: ISA/extension configuration of Snitch, wire-level connectivity, read-latency, arbitration details.
