# MemPool Tile — ASIC PD Learnings & Concepts

> A running reference of every concept, trade-off, and "why" encountered during the physical design flow.  
> New entries are added as we progress through each stage.

---

## Table of Contents

1. [Hierarchical Synthesis — Keep Size Threshold](#1-hierarchical-synthesis--keep-size-threshold)

---

## 1. Hierarchical Synthesis — Keep Size Threshold

**Date:** 2026-11-28  
**Stage:** Stage 1 — Synthesis  
**Variables:** `SYNTH_MINIMUM_KEEP_SIZE` / `MAX_UNGROUP_SIZE`

### What is it?

When `SYNTH_HIERARCHICAL = 1`, Yosys keeps the RTL module hierarchy intact instead of flattening everything into one giant netlist. But the question is: **which sub-modules should stay as separate blocks, and which are too small and should be dissolved (ungrouped / flattened) into their parent?**

That's what this threshold controls:

- **`MAX_UNGROUP_SIZE`** — older ORFS variable name.
- **`SYNTH_MINIMUM_KEEP_SIZE`** — newer ORFS variable name (same purpose).

> Any module with **fewer cells** than this threshold → **flattened** into its parent.  
> Any module with **≥ this many cells** → **preserved** as a separate hierarchical block.

### Trade-off Table

| Threshold Value | What Happens | Pros | Cons | Good For |
|---|---|---|---|---|
| **Small (100)** | Almost every module stays hierarchical. Many tiny blocks preserved. | Easy to debug, hierarchy readable in reports. | Optimizer can't see across module boundaries → **worse timing QoR**. | Early debug, readability. |
| **Medium (1000–5000)** | Only meaningful functional blocks survive. Small glue logic merges up. | **Best balance** — optimizer flattens trivial modules, major blocks (core, cache, crossbar) stay for placement. | Some medium modules may lose identity. | **Production flows with macro placement.** |
| **Large (10000+)** | Only very large blocks survive. Most medium modules get flattened. | Better cross-module timing optimization. | Loses hierarchy info → **RTLMP can't group macros** properly. | Flat designs without macros. |
| **Not set / Flat** | Everything flattened into one single module. | Maximum optimization freedom for the synthesizer. | Impossible to do guided macro placement. Very long runtime on large designs. | Small designs, no macros. |

### How it applies to MemPool Tile

```
mempool_tile_wrap                       ← TOP (always preserved)
  └── i_tile                            ← ~95k cells → PRESERVED (always above threshold)
        ├── gen_banks_X__mem_bank        ← ~300 cells (excl. SRAM) → FLATTENED into i_tile
        │     └── fakeram45_256x32      ← SRAM macro (black-boxed, not a cell count)
        ├── snitch_core                 ← ~8k cells → PRESERVED if threshold ≤ 8000
        ├── i_snitch_icache             ← ~5k cells → PRESERVED if threshold ≤ 5000
        │     └── fakeram45_64x64       ← SRAM macro (black-boxed)
        ├── snitch_lsu / FPU            ← ~2k–4k cells → depends on threshold
        └── tiny_adder / mux glue       ← ~50 cells → FLATTENED (always, too small)
```

### The Actual Code (from `/ORFS/flow/scripts/synth.tcl`, lines 120–145)

```tcl
} else {
  # SYNTH_HIERARCHICAL = 1 path
  # Perform standard coarse-level synthesis, defer flattening
  synth -run :fine

  if { [env_var_exists_and_non_empty SYNTH_MINIMUM_KEEP_SIZE] } {
    set ungroup_threshold $::env(SYNTH_MINIMUM_KEEP_SIZE)
    puts "Keep modules above estimated size of
      $ungroup_threshold gate equivalents"
    convert_liberty_areas
    keep_hierarchy -min_cost $ungroup_threshold    ;# ← explicit threshold
  } else {
    keep_hierarchy                                  ;# ← Yosys auto-heuristic
  }

  # Re-run coarse-level script, this time pass -flatten
  synth -flatten -run coarse:fine {*}$synth_full_args
}
```

### Two Modes of `keep_hierarchy`

| Mode | When | What Yosys does |
|---|---|---|
| `keep_hierarchy -min_cost <N>` | `SYNTH_MINIMUM_KEEP_SIZE` is set | Modules with estimated gate-equivalent cost **< N** are flattened. You pick the cutoff. |
| `keep_hierarchy` (no args) | `SYNTH_MINIMUM_KEEP_SIZE` is **not** set (our case) | Yosys uses its **own internal cost heuristic** — it analyzes each module's contribution to area and connectivity and decides automatically which to keep vs flatten. |

### Our Config

```makefile
# In config.mk & config_hier.mk:
export SYNTH_HIERARCHICAL = 1
#export MAX_UNGROUP_SIZE = 1000      ← COMMENTED OUT
# SYNTH_MINIMUM_KEEP_SIZE           ← NOT SET ANYWHERE
```

**What we're using:** `keep_hierarchy` with **no arguments** — Yosys's automatic heuristic decides.  
**This is NOT a fixed number like 10000.** Yosys internally computes a cost for each module and keeps the ones it deems significant.  

**Why it works for us:** The auto-heuristic preserves the major blocks (`snitch_core`, `i_snitch_icache`, bank wrappers containing SRAMs) while flattening tiny glue modules — which is exactly what we need.

### What if we wanted explicit control?

```makefile
# Option A: Set in config.mk to force a specific threshold
export SYNTH_MINIMUM_KEEP_SIZE = 5000   # Keep modules ≥ 5000 gate-equivalents

# Option B: Uncomment the old variable (may not work in newer ORFS)
export MAX_UNGROUP_SIZE = 1000          # Older variable, same concept
```

### Why does RTLMP need hierarchy?

The RTL Macro Placer works by:
1. Reading the **module tree** from the synthesized netlist.
2. Grouping macros that belong to the **same parent module** (e.g., all 16 `fakeram45_256x32` under `gen_banks_*` are children of `i_tile`).
3. Placing grouped macros **close together** with proper channels between them.

If you flatten everything → RTLMP sees 20 macros floating with no grouping → **scattered, bad placement**.

### Key Takeaway

> **We rely on Yosys's auto-heuristic `keep_hierarchy` (no threshold set).** It correctly preserves all SRAM-containing modules. If we ever needed finer control, we'd set `SYNTH_MINIMUM_KEEP_SIZE` explicitly.

---

<!-- NEW ENTRIES GO BELOW THIS LINE -->
