# MemPool Tile — config.mk & config_hier.mk — Line-by-Line Explained

> Written as a senior PD engineer explaining to a novice.  
> Every line is explained: **what it does**, **why we chose that value**, and **what happens if you change it**.

---

# PART 1: `config.mk` — The Master Configuration

This is the **primary config file**. It tells ORFS everything about your design — what it's called, what technology we're targeting, what files to use, how big the chip is, where SRAMs are defined, etc.

---

## Line 1: `export DESIGN_NICKNAME = mempool_tile`

```makefile
export DESIGN_NICKNAME = mempool_tile
```

**What:** A short, human-friendly name for your design. ORFS uses this to create folder paths like `results/nangate45/mempool_tile/`.

**Why `mempool_tile`:** Because that's the functional block we're hardening — one tile of the MemPool many-core processor.

**If you change it:** All output folder names change. Nothing breaks functionally, but your directory structure renames.

> 💡 **Interview answer:** "It's just a label for folder organization. ORFS builds the results path as `results/<PLATFORM>/<DESIGN_NICKNAME>/`."

---

## Line 2: `export DESIGN_NAME = mempool_tile_wrap`

```makefile
export DESIGN_NAME = mempool_tile_wrap
```

**What:** The **exact Verilog module name** of the top-level module in your RTL. This is what Yosys looks for as the root of the hierarchy.

**Why `mempool_tile_wrap` and not `mempool_tile`:** The original `mempool_tile` module has SystemVerilog interfaces and parameters that are hard to synthesize directly. So we created a **wrapper** (`mempool_tile_wrap`) that:
- Instantiates `mempool_tile` inside it
- Flattens all the AXI interfaces into plain `input`/`output` wires
- Fixes all the parameters to concrete values

**If you get it wrong:** Yosys will say "ERROR: Module `mempool_tile_wrap` not found!" — synthesis fails immediately.

> 💡 **Interview answer:** "DESIGN_NAME must exactly match the top-level Verilog module name. We use a wrapper because the original module uses SystemVerilog interfaces that need to be resolved before synthesis."

---

## Line 3: `export PLATFORM = nangate45`

```makefile
export PLATFORM    = nangate45
```

**What:** Tells ORFS which **technology library / PDK** to use. This selects the entire set of:
- Standard cells (AND, OR, FF, etc.) — their `.lib` timing and `.lef` physical files
- Tech LEF (metal layers, via rules, design rules)
- RC parasitics models
- Tapcell / endcap / welltie definitions
- All DRC rules

**Why `nangate45`:** NanGate 45nm is a **free, open-source PDK**. It's the industry-standard academic/research PDK. Real foundry PDKs (TSMC, Samsung, Intel) cost millions in licensing and are under strict NDA. NanGate45 lets us do the full PD flow legally and freely.

**Other options in ORFS:**

| Platform | What it is |
|---|---|
| `nangate45` | NanGate 45nm — open, our choice |
| `sky130hd` | SkyWater 130nm — open (Google-sponsored) |
| `sky130hs` | SkyWater 130nm high-speed variant |
| `asap7` | Arizona State 7nm predictive — academic |
| `gf12` | GlobalFoundries 12nm — requires NDA |
| `intel22` | Intel 22nm — requires NDA |

**If you change it:** The entire standard cell library, metal stack, and design rules change. Your constraints, die area, timing — everything needs re-tuning.

> 💡 **Interview answer:** "Platform selects the PDK. We use NanGate45 because it's the standard open-source 45nm PDK. For a real tape-out, this would be something like `tsmc28` or `gf12` under NDA."

---

## Lines 5-6: Hierarchical Synthesis Mode

```makefile
export FLOW_VARIANT = hier
export SYNTH_HIERARCHICAL = 1
```

**What:** These two work together:
- `FLOW_VARIANT = hier` → tells ORFS to use the `config_hier.mk` override file and put results in a `hier/` subfolder
- `SYNTH_HIERARCHICAL = 1` → tells Yosys to **preserve module hierarchy** during synthesis instead of flattening everything

**Why hierarchical:** Our design has **20 SRAM macros** organized inside specific modules (banks, caches). The RTL Macro Placer (RTLMP) needs to see which modules own which macros to place them intelligently. If we flattened → RTLMP sees 20 macros floating with no grouping → terrible placement.

**The alternative — flat synthesis:**
```makefile
export SYNTH_HIERARCHICAL = 0    # Everything becomes one giant module
```
Flat is simpler and gives the optimizer more freedom, but it destroys the structural information RTLMP needs.

> 💡 **Interview answer:** "We use hierarchical synthesis because our design has macros. The RTL macro placer needs the module hierarchy to understand grouping — which SRAMs belong to which functional block — so it can place them together."

---

## Line 7: `#export MAX_UNGROUP_SIZE = 1000`

```makefile
#export MAX_UNGROUP_SIZE = 1000
```

**What:** This is **commented out** (the `#`). If it were active, it would tell Yosys: "Flatten any module smaller than 1000 gates into its parent."

**Why commented out:** We're relying on Yosys's **automatic heuristic** (`keep_hierarchy` with no threshold). Yosys analyzes each module's cost (area, connectivity) and decides on its own which to keep. This works well for our design.

**If you uncommented it:**
- Modules < 1000 gates → flattened (merged into parent)
- Modules ≥ 1000 gates → preserved as separate hierarchy
- Our SRAMs wrappers (~300 gates excluding the macro) might get flattened, but the macros themselves are black-boxes so they'd still survive

> 💡 **Interview answer:** "It's commented out intentionally. We let Yosys auto-decide hierarchy with `keep_hierarchy`. Setting a fixed threshold would work too, but the auto mode did the right thing for our module sizes."

---

## Line 8: `export RTLMP_FLOW = True`

```makefile
export RTLMP_FLOW = True
```

**What:** Enables the **RTL Macro Placer** flow. This is the automatic macro placement engine that:
1. Reads the module hierarchy
2. Groups macros by parent module
3. Partitions the floorplan into regions
4. Places macros inside those regions respecting halos and channels

**Why True:** We have 20 macros. Manual placement works (we did it), but RTLMP is the automated alternative. Even though we placed manually, this flag needs to be on because ORFS skips the entire macro placement stage if it's off.

**If False:** ORFS skips `2_2_floorplan_macro` step entirely. If you have macros and skip this, they'll be unplaced → placement and routing will fail or produce garbage.

> 💡 **Interview answer:** "RTLMP_FLOW enables the macro placement stage. Even if we override with manual placement, the stage must run. Without it, macros remain unplaced."

---

## Line 10: Floorplan DEF (commented out)

```makefile
#export FLOORPLAN_DEF = ./results/$(PLATFORM)/$(DESIGN_NICKNAME)/$(FLOW_VARIANT)/2_2_floorplan_io.def
```

**What:** If active, this would tell ORFS: "Don't create a floorplan from scratch — load this pre-made `.def` file instead." A DEF file contains the die boundary, row definitions, and optionally pre-placed cells/pins.

**Why commented out:** We're letting ORFS create the floorplan from `DIE_AREA` and `CORE_AREA` variables instead. We control it parametrically rather than from a fixed DEF file.

**When you'd uncomment it:** If you had a floorplan from a previous run that you liked and wanted to reuse exactly, or if a lead engineer gave you a golden floorplan DEF.

> 💡 **Interview answer:** "We build the floorplan parametrically from DIE_AREA/CORE_AREA. A pre-made DEF is used when you have a frozen floorplan from a previous iteration."

---

## Line 11: `export ABC_CLOCK_PERIOD_IN_PS = 6800`

```makefile
export ABC_CLOCK_PERIOD_IN_PS = 6800
```

**What:** Tells **ABC** (the technology mapper inside Yosys) what clock period to target, in **picoseconds**. 6800 ps = 6.8 ns = **~147 MHz**.

**How ABC uses it:** ABC maps your generic logic (AND/OR/NOT) to actual standard cells from the NanGate45 library. It tries to find cell combinations that meet this timing target. A tighter period → ABC picks faster (but larger/more power-hungry) cells. A relaxed period → ABC picks smaller, slower cells.

**Why 6800:** This matches our SDC constraint (6.8 ns clock period). Originally we had 4000 ps (4 ns = 250 MHz) which was too aggressive — it caused timing issues downstream. We relaxed to 6.8 ns.

**The relationship:**
```
SDC file:  create_clock -period 6.8  → 6.8 ns → 147 MHz
ABC:       ABC_CLOCK_PERIOD_IN_PS = 6800 → 6.8 ns → matches SDC
```
These **must be consistent**. If ABC targets 4 ns but STA uses 6.8 ns, ABC wastes area on unnecessarily fast cells.

> ⚠️ Note: This line appears **twice** in config.mk (lines 11 and 23). The second one overwrites the first. Not harmful, but messy.

> 💡 **Interview answer:** "ABC_CLOCK_PERIOD_IN_PS tells the technology mapper what timing to target. It must match the SDC constraint. Mismatch means either wasted area (ABC too aggressive) or timing violations (ABC too relaxed)."

---

## Lines 14-17: RTLMP Tuning Parameters

```makefile
export RTLMP_MAX_INST = 10000
export RTLMP_MIN_INST = 1000
export RTLMP_MAX_MACRO = 12
export RTLMP_MIN_MACRO = 4
```

**What:** These control how RTLMP **partitions** the design into groups for macro placement:

| Variable | Meaning | Our Value |
|---|---|---|
| `RTLMP_MAX_INST` | Maximum standard cell instances in one partition group | 10000 |
| `RTLMP_MIN_INST` | Minimum standard cell instances in one partition group | 1000 |
| `RTLMP_MAX_MACRO` | Maximum macros allowed in one partition group | 12 |
| `RTLMP_MIN_MACRO` | Minimum macros needed to form a partition group | 4 |

**How it works:** RTLMP recursively partitions the design hierarchy into clusters. Each cluster must have between `MIN_INST` and `MAX_INST` cells, and between `MIN_MACRO` and `MAX_MACRO` macros. If a cluster is too big → split it. If too small → merge with neighbor.

**Why these values:**
- We have ~95k cells total, 20 macros
- `MAX_MACRO = 12`: No single group should hog more than 12 of our 20 macros — forces distribution
- `MIN_MACRO = 4`: A group with < 4 macros is too sparse, merge it with a neighbor
- `MAX_INST = 10000`: Groups of ~10k cells each → ~9-10 groups
- `MIN_INST = 1000`: Don't create tiny groups

> 💡 **Interview answer:** "These control RTLMP's partitioning granularity. We tuned them so each partition gets roughly 4-12 macros. Too few partitions → macros cluster in one spot. Too many → excessive fragmentation."

---

## Lines 20-22: Design Source Files

```makefile
export VERILOG_FILES = ./designs/$(PLATFORM)/$(DESIGN_NICKNAME)/mempool_tile_wrap.v
export SDC_FILE      = ./designs/$(PLATFORM)/$(DESIGN_NICKNAME)/mempool_tile_wrap.sdc
export ABC_CLOCK_PERIOD_IN_PS = 6800
```

**What:**
- `VERILOG_FILES` → the synthesizable RTL netlist (our flattened wrapper Verilog)
- `SDC_FILE` → Synopsys Design Constraints file (clock definitions, I/O delays, false paths)
- `ABC_CLOCK_PERIOD_IN_PS` → duplicate of line 11 (overwrites, same value, no harm)

**Why only one Verilog file:** Our `mempool_tile_wrap.v` is a **single-file flattened netlist**. All the sub-modules (`snitch_core`, `i_snitch_icache`, SRAMs, etc.) are defined inside this one file. In industry, you might have hundreds of files — ORFS supports space-separated lists.

> 💡 **Interview answer:** "VERILOG_FILES points to the RTL, SDC_FILE defines timing constraints. We have a pre-flattened single Verilog file. The SDC sets the 6.8 ns clock target."

---

## Lines 25-29: SRAM Macro Libraries

```makefile
export ADDITIONAL_LEFS = ./designs/$(PLATFORM)/$(DESIGN_NICKNAME)/fakeram45_256x32.lef \
                         ./designs/$(PLATFORM)/$(DESIGN_NICKNAME)/fakeram45_64x64.lef

export ADDITIONAL_LIBS = ./designs/$(PLATFORM)/$(DESIGN_NICKNAME)/fakeram45_256x32.lib \
                         ./designs/$(PLATFORM)/$(DESIGN_NICKNAME)/fakeram45_64x64.lib
```

**What:** These add the SRAM macro definitions **on top of** the standard NanGate45 cell library:
- **LEF files** = physical layout info (outline, pin positions, metal blockages, obstruction layers). Think of it as the **shape and pin map** of the SRAM box.
- **LIB files** = timing/power info (setup/hold times, delays, power consumption). Think of it as the **datasheet** of the SRAM.

**Why ADDITIONAL:** The base NanGate45 platform already provides standard cells (AND2, OR2, DFF, etc.). But SRAMs are **not** standard cells — they're hard macros designed separately. We must add their LEF/LIB explicitly.

**The two macros:**

| Macro | Config | Usage in design |
|---|---|---|
| `fakeram45_256x32` | 256 words × 32 bits = 1 KB | 16 instances — data banks (`gen_banks_*`) |
| `fakeram45_64x64` | 64 words × 64 bits = 512 B | 4 instances — instruction cache (`i_snitch_icache`) |

**Why "fakeram":** These are **open-source behavioral SRAM models** that mimic real foundry SRAM compilers. In a real tape-out, these would be replaced by actual SRAM macros from the foundry's memory compiler (e.g., ARM Artisan, Synopsys DesignWare). The `fakeram45` prefix means "fake RAM for 45nm technology."

> 💡 **Interview answer:** "ADDITIONAL_LEFS/LIBS add macro definitions that aren't part of the standard cell library. LEF gives physical info (shape, pins), LIB gives timing. We have two SRAM types — 256×32 for data banks and 64×64 for I-cache."

---

## Lines 32-33: Die and Core Areas

```makefile
export DIE_AREA    = 0.0 0.0 1000 1000
export CORE_AREA   = 10.07 9.94 990 990 
```

**What:**
- `DIE_AREA = x1 y1 x2 y2` → the **outer boundary** of the chip/block in microns. `0,0` to `1000,1000` = a 1mm × 1mm die.
- `CORE_AREA = x1 y1 x2 y2` → the **inner boundary** where standard cells can be placed. The gap between DIE and CORE is the **I/O ring / pad ring area**.

**Visual:**
```
┌─────────────────── 1000 µm ───────────────────┐
│  DIE_AREA (outer boundary)                      │
│  ┌─────────────── 980 µm ───────────────────┐  │
│  │  CORE_AREA (cells go here)                │  │
│  │                                           │  │
│  │     [SRAMs]  [std cells]  [SRAMs]        │  │
│  │                                           │  │
│  └───────────────────────────────────────────┘  │
│  ← 10.07 µm margin →                           │
└─────────────────────────────────────────────────┘
```

**Why these numbers:**
- 1000 × 1000 µm = 1 mm² — estimated from synthesis cell count + macro area + routing overhead
- Core margin (~10 µm each side) leaves room for I/O buffers, power rings, and endcap cells
- `10.07` and `9.94` (not round numbers) because they must be **multiples of the placement site** (NanGate45 site = 0.19 µm × 1.4 µm)

**If too small:** Cells won't fit → placement fails with "cannot place, utilization > 100%"  
**If too large:** Wasted silicon area, longer wires, more power, higher cost

> 💡 **Interview answer:** "DIE_AREA is the chip boundary, CORE_AREA is where standard cells go. The gap is for I/O and power rings. The core offsets must be site-aligned. We sized it to ~1mm² based on our cell count and macro area."

---

## Line 34: Pin Placement Constraints

```makefile
export PLACE_PINS_ARGS = -exclude left:0-300 -exclude left:800-1000 -exclude right:* -exclude top:* -exclude bottom:*
```

**What:** Controls where I/O pins are placed on the die boundary:
- `-exclude right:*` → no pins on right edge
- `-exclude top:*` → no pins on top edge  
- `-exclude bottom:*` → no pins on bottom edge
- `-exclude left:0-300` → no pins in the bottom 300µm of the left edge
- `-exclude left:800-1000` → no pins in the top 200µm of the left edge

**Result:** All pins go on the **left edge, between y=300 and y=800** (a 500µm window).

**Why only left edge:** This is a **tile** in a multi-tile array. In MemPool, tiles connect to their neighbors through a crossbar. Putting all I/O on one edge makes tiling easier — you just mirror/abut tiles.

**The exclusion zones (0-300 and 800-1000):** That's where our SRAMs are placed along the left edge. We don't want I/O pins competing for space with macro pins.

> 💡 **Interview answer:** "We constrain all I/O pins to a 500µm window on the left edge. This supports the tiled array architecture — tiles connect through one edge. The exclusion zones avoid pin-macro conflicts."

---

## Lines 36-37: Macro Placement Halo and Channel

```makefile
export MACRO_PLACE_HALO = 10 10
export MACRO_PLACE_CHANNEL = 20 20
```

**What:**
- `MACRO_PLACE_HALO = X Y` → keep-out zone around each macro. No standard cells allowed within 10µm horizontally and 10µm vertically of any macro edge.
- `MACRO_PLACE_CHANNEL = X Y` → minimum spacing between adjacent macros. At least 20µm gap between any two macros.

**Visual:**
```
        ← 20µm channel →
   ┌──────────┐          ┌──────────┐
   │          │          │          │
   │  SRAM 0  │          │  SRAM 1  │
   │          │          │          │
   └──────────┘          └──────────┘
   ← 10µm →                ← 10µm →
     halo                    halo
   (no std cells here)
```

**Why 10/20:**
- Halo = 10µm: Gives room for power straps and routing tracks around the macro. Too small → routing congestion. Too large → wasted area.
- Channel = 20µm: Two adjacent macros each have a 10µm halo → 10+10 = 20µm natural channel. The channel setting ensures at least this much.

> 💡 **Interview answer:** "Halo is a cell-free keep-out zone around each macro for routing and power. Channel is the minimum gap between two macros. 10µm halo and 20µm channel is standard for 45nm — enough for power straps and signal routing."

---

## Line 39: Placement Density Addon

```makefile
export PLACE_DENSITY_LB_ADDON ?= 0.20
```

**What:** Adds `0.20` (`+20%`) on top of the floorplan's lower-bound standard-cell utilization to compute Global Placement's (`RePlAce`) target density. The `?=` means "set only if not already set" (a Makefile default).

**Placement density vs. core utilization:** In a sparse floorplan (for example, our `2000 × 2000 µm` exploratory die has only `5.53%` stdcell utilization), spreading cells uniformly across the entire die would create huge wirelengths. Adding `+0.20` raises the target local clustering density (e.g., `5.53% + 20% = ~25.5%` on the 2×2 mm die, or `40% + 20% = 60%` on a compact 1×1 mm die).

**Why +0.20:**
- **Prevents over-spreading on low-utilization floorplans** — keeps connected logic clustered near the cores and SRAMs instead of scattering across empty whitespace
- **Balances congestion vs. wirelength** — on compact macro-heavy floorplans (`~40%` stdcell util), `+0.20` targets `~60%` local density, leaving breathing room for routing tracks and CTS buffers

**If you increase it too much (e.g., +0.40 on a 40% die $\rightarrow$ 80%):** Cells pack too tightly $\rightarrow$ routing congestion & DRC shorts  
**If you decrease it too much (e.g., 0.0 on a 5% die):** Cells spread across the whole die $\rightarrow$ long wires $\rightarrow$ worse timing

> 💡 **Interview answer:** "PLACE_DENSITY_LB_ADDON adds 20% on top of the floorplan's lower-bound standard-cell utilization to set RePlAce's target density. It prevents cells from over-spreading in sparse floorplans while keeping enough headroom for routing around macros."

---

---

# PART 2: `config_hier.mk` — The Hierarchical Override

This file is loaded **on top of** `config.mk` when `FLOW_VARIANT = hier`. It **overrides** specific values for the hierarchical flow — mainly die size and macro spacing.

---

## Line 1: `include $(dir $(DESIGN_CONFIG))/config.mk`

```makefile
include $(dir $(DESIGN_CONFIG))/config.mk
```

**What:** First, load **all of** `config.mk`. Then this file overrides specific values. This is Makefile inheritance — anything set below **overwrites** the same variable from `config.mk`.

**Why:** You don't duplicate the entire config. You just override what's different for the hierarchical variant.

> 💡 **Interview answer:** "config_hier.mk inherits from config.mk and overrides only what changes for hierarchical synthesis. It's the DRY principle applied to build configs."

---

## Lines 3-6: Hierarchy Settings (same as config.mk)

```makefile
export FLOW_VARIANT = hier
export SYNTH_HIERARCHICAL = 1
#export MAX_UNGROUP_SIZE = 1000
export RTLMP_FLOW = True
```

**What:** Same as `config.mk` — re-asserted here to make it explicit. These are the same values, so no actual change.

---

## Lines 8-11: SDC and ABC (overrides)

```makefile
export SDC_FILE      = ./designs/$(PLATFORM)/$(DESIGN_NICKNAME)/mempool_tile_wrap.sdc
#export FLOORPLAN_DEF = ...
export ABC_CLOCK_PERIOD_IN_PS = 6800
```

**What:** Re-asserts SDC and ABC clock. Same values as config.mk.

---

## Lines 14-17: RTLMP Settings (same)

Same `RTLMP_MAX_INST`, `MIN_INST`, `MAX_MACRO`, `MIN_MACRO` values.

---

## Lines 20-21: **DIFFERENT Die and Core Areas** ⚠️

```makefile
export DIE_AREA    = 0 0 2000 2000
export CORE_AREA   = 10 10 1990 1990
```

**⚠️ THIS IS THE KEY DIFFERENCE!**

| | config.mk | config_hier.mk |
|---|---|---|
| Die | 1000 × 1000 µm (1 mm²) | **2000 × 2000 µm (4 mm²)** |
| Core | ~980 × 980 µm | **~1980 × 1980 µm** |

**Why 4× larger in hier:** The hierarchical flow is more conservative. RTLMP needs more room to partition and arrange macro groups. The extra space:
- Gives RTLMP freedom to explore different macro arrangements
- Reduces congestion risk in early iterations
- Acts as a "safe starting point" — you shrink later after confirming placement works

**In our actual run:** We used `config.mk`'s 1000×1000 (the smaller die). This is because we placed macros manually and confirmed they fit.

> 💡 **Interview answer:** "config_hier.mk doubles the die to 2×2mm for RTLMP's automatic placement — it needs more room to explore arrangements. For manual placement we used the tighter 1×1mm die from config.mk."

---

## Line 22: **DIFFERENT Pin Constraints**

```makefile
export PLACE_PINS_ARGS = -exclude left:0-600 -exclude left:1400-2000 -exclude right:* -exclude top:* -exclude bottom:*
```

| | config.mk | config_hier.mk |
|---|---|---|
| Pin window | left 300–800 µm (500 µm window) | **left 600–1400 µm (800 µm window)** |

**Why wider:** The die is 2× bigger → pin window scales proportionally. Same concept (all pins on left, exclude macro zones), just scaled for the larger die.

---

## Lines 24-25: **DIFFERENT Macro Spacing** ⚠️

```makefile
export MACRO_PLACE_HALO = 5 5
export MACRO_PLACE_CHANNEL = 10 10
```

| | config.mk | config_hier.mk |
|---|---|---|
| Halo | 10 × 10 µm | **5 × 5 µm** |
| Channel | 20 × 20 µm | **10 × 10 µm** |

**Why SMALLER in hier:** This seems counterintuitive. The die is bigger but halos are smaller? The reasoning:
- With a 2× bigger die, there's already plenty of room → tighter halos still leave enough routing space
- RTLMP auto-placement naturally spreads macros → doesn't need large halos to force spacing
- The halo in config.mk (10µm) is larger because in the tight 1mm² die, we need more protection around macros

> 💡 **Interview answer:** "The hier variant has half the halo because the die is 4× larger — there's plenty of routing room already. In the compact die, we need larger keep-out zones to prevent congestion around macros."

---

## Summary: config.mk vs config_hier.mk

| Parameter | config.mk (compact) | config_hier.mk (hier) | Why different |
|---|---|---|---|
| Die size | 1000 × 1000 µm | 2000 × 2000 µm | RTLMP needs room to explore |
| Core margin | ~10 µm | ~10 µm | Same |
| Pin window | 500 µm on left | 800 µm on left | Scales with die |
| Macro halo | 10 µm | 5 µm | Bigger die = less congestion = smaller halo |
| Macro channel | 20 µm | 10 µm | Same reasoning |
| Everything else | — | — | Inherited unchanged from config.mk |

> 🎯 **Bottom line:** `config_hier.mk` is a **relaxed version** of `config.mk` for RTLMP's automatic macro placement. Bigger die, wider pin window, but tighter halos (because the extra space makes them unnecessary). For our final design, we used `config.mk`'s compact 1mm² die with manual placement.

