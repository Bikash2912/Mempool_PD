# Acceptance checklist (honest status)
- [x] Official MemPool repo retrieved (shallow, HEAD 41493e7; deps/submodules not fetched)
- [x] Official TILOS repo retrieved (20eddb6)
- [x] Nangate45 MemPool Tile testcase located; archive name/contents recorded
- [x] Revisions recorded
- [x] 4 Snitch cores identified (paths in [`architecture_report.md`](../../architecture/specs/architecture_report.md))
- [ ] **18,278 flip-flops: NOT reproduced** (12,339 DFF; 17,989 with latches)
- [x] 16 x 256x32 and 4 x 64x64 macros found (20 total)
- [x] Master names and all 20 instance paths recorded
- [~] Models: LEF yes, Liberty yes, **Verilog model absent**, GDS absent
- [~] Interfaces extracted from LEF/Liberty (no Verilog model to read); polarities/latency unresolved
- [x] Macro-to-bank/cache mapping proved from netlist (banks 0-15; I-cache data slices 0-3)
- [x] SDC and DEF located and classified
- [x] ORFS configs located; variable drift flagged
- [ ] **Compatibility with the user's installed ORFS: NOT checked** (install inaccessible)
- [x] Existing GCD environment untouched
- [x] No functional-verification claims; none run
- [~] 4-core/8-GB considered by static assumptions only; nothing measured
- [x] Package, reports, and compatibility notes organized (`CHECKSUMS/` & empty `LOCAL_MODIFICATIONS/` removed during repo cleanup)
- [x] No RTL redesign; experiment progress tracked in [`physical_design/progress_tracker.md`](../../physical_design/progress_tracker.md)
## Open questions for you
1. Your ORFS commit/version and its variables list.
2. Which config (config.mk or config_hier.mk) and which die size for the baseline - they conflict.
3. Do you want the TILOS RTL snapshot (21 MB) added for RTL-level work?
