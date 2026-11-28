# MemPool Tile — SDC File (`mempool_tile_wrap.sdc` / `1_synth.sdc`) Explained Line-by-Line

**Created:** `2026-11-29 00:34 IST`  
**Files Covered:**

- [ORFS_NANGATE45/mempool_tile_wrap.sdc](../../../ORFS_NANGATE45/mempool_tile_wrap.sdc) (`1,290` lines — flattened ORFS bundle input SDC)
- [results/stage1_synthesis/1_synth.sdc](../../results/stage1_synthesis/1_synth.sdc) & [results/stage2_floorplan/2_1_floorplan.sdc](../../results/stage2_floorplan/2_1_floorplan.sdc) (`2,566` lines — active `6.8 ns` OpenROAD SDC)
- [DESIGN_SOURCE/constraints/mempool_tile_wrap.sdc](../../../DESIGN_SOURCE/constraints/mempool_tile_wrap.sdc) (`59` lines — original human-written MemPool SDC)

> Written as a senior PD engineer explaining to a novice: **what each SDC command does**, **why we have that value**, **what happens if you change it**, and **how to explain it in an interview**.

---

## First: What IS an `.sdc` File?

**SDC = Synopsys Design Constraints.**  
It is the **timing contract** for your chip. It tells Yosys/ABC, OpenSTA, Resizer, Placement, CTS, and Routing:

1. **How fast** the clock runs (`create_clock`)
2. **How imperfect** the clock is (`uncertainty`, `latency`, `max_transition`)
3. **When external signals arrive/leave** at chip I/O pins (`set_input_delay`, `set_output_delay`)
4. **Which paths to ignore or tie off** (`set_false_path`, `set_case_analysis`)
5. **Electrical rules** (`set_max_fanout`)

> ⚠️ **Important Rule:** An `.sdc` file contains **ZERO physical geometry** (`DIE_AREA`, `CORE_AREA`, `(X, Y)` coordinates, or metal layers never go in `.sdc`). Those live in `config*.mk`, `.lef`, `.def`, and `.odb`.

---

## 1. File Header & Units

### `set sdc_version 2.1` / `current_design mempool_tile_wrap`

* **What:** Declares the SDC syntax version (`2.1` in `mempool_tile_wrap.sdc`, `2.0` in `DESIGN_SOURCE`) and binds all constraints below to our top-level module `mempool_tile_wrap`.
- **Why:** Ensures every `get_ports` and `[current_design]` lookup targets `mempool_tile_wrap` rather than a sub-module.

### `set_units -time ns -resistance MOhm -capacitance fF -voltage V -current mA`

* **What:** Defines the measurement units used by numbers inside the SDC file (`4` or `6.8` means **nanoseconds**, `0.08` means `80 ps`, etc.).
- **Why check units?** If a tool defaults to `ps` while your SDC assumes `ns`, a `6.8` period would be read as **6.8 picoseconds** (`147 GHz` — instant failure!).
- **Our Log Observation ([1_synth.log](1_synth.log#L16)):** You saw `[WARNING STA-0345] resistance scale 1e+06 does not match library scale 1e+03` because this SDC specifies `MOhm` (`1e6`) while NanGate45 Liberty uses `kOhm` (`1e3`). OpenROAD automatically converts scales (`kohm` printed in `2_1_floorplan.log`), so it is a harmless warning.

---

## 2. Design Rules & Legacy Synthesis Hints

### `set_max_fanout 16 [current_design]`

* **What:** Restricts every output pin of any logic gate or flop to drive **at most 16 input pins**.
- **Why `16`:** If one flip-flop or gate drives 500 inputs directly, the huge wire + gate capacitance creates a slow, ugly rising/falling edge (slew violation) and massive delay. Setting `max_fanout = 16` forces synthesis/Resizer to build a **buffer tree** to split heavy fanout nets.
- **Trade-off:**
  - Too small (e.g., `4`): Too many extra buffers $\rightarrow$ wasted area & power.
  - Too large (e.g., `64`): Slow transitions, timing & noise issues.
  - `16`: Industry-standard value at 45nm.

> 💡 **Interview answer:** "`set_max_fanout 16` prevents any single gate from driving too many downstream loads, forcing the tool to insert buffer trees to keep signal transitions sharp."

### `set_max_area 0`

* **What:** Present in `ORFS_NANGATE45/mempool_tile_wrap.sdc` (line 10), stripped out in `1_synth.sdc`.
- **Why:** A legacy Synopsys Design Compiler command meaning *"once timing passes, squeeze logic area as close to 0 as possible."* OpenROAD P&R ignores it.

---

## 3. Mode & Quasi-Static Pin Constraints

### `set_case_analysis 0 [get_ports scan_enable_i]`

* **What:** Forces the DFT (Design-For-Test) port `scan_enable_i` to a constant logical **`0`** during Static Timing Analysis (STA) and optimization.
- **Why `0`:** Chips have two modes:
  - **Functional Mode (`scan_enable_i = 0`)** — normal CPU execution at `6.8 ns` (`147 MHz`).
  - **Scan/Test Mode (`scan_enable_i = 1`)** — flip-flops daisy-chained for manufacturing testing (usually runs slow, e.g., `10–20 MHz`, verified in a separate test-mode STA signoff run).
- **If removed:** OpenROAD would waste buffers trying to make slow DFT shift-chain logic meet functional `147 MHz` timing, AND muxes controlled by `scan_enable_i` would propagate fake timing arcs.

> 💡 **Interview answer:** "`set_case_analysis 0` pins `scan_enable_i` low so physical design tools optimize normal functional paths instead of wasting area on DFT test-mode paths."

### `set_false_path -from [list [get_ports {tile_id_i_0_}] [get_ports {tile_id_i_1_}]]`

* **What:** Tells STA: *"Do NOT check setup/hold timing starting from the 2-bit `tile_id_i` ports."*
- **Why:** In MemPool's many-core array, each tile's `tile_id_i[1:0]` is **hardwired (strapped) to VDD/GND** at chip integration so the tile knows its ID. These signals **never toggle** during operation!
- **If removed:** STA would assume `tile_id_i` can switch every clock cycle and add unnecessary buffers on static config decoders.

> 💡 **Interview answer:** "`tile_id_i` is a static tie-off configuration input that identifies the tile's coordinate. Marking it as a false path prevents the timing tool from sizing or buffering static logic."

---

## 4. Clocks — Real Clock & Virtual Clock

### `create_clock -name clk_i -period 6.8000 [get_ports {clk_i}]`

- *(In [1_2_yosys.sdc](../../results/stage1_synthesis/1_2_yosys.sdc#L12), this is `create_clock [get_ports clk_i] -period 6.8 -waveform {0 3.4}`; `ORFS_NANGATE45/mempool_tile_wrap.sdc` originally had `-period 4 -waveform {0 2}` = 250 MHz. In `1_synth.sdc` and `2_1_floorplan.sdc`, this is **`6.8000 ns`** = **147 MHz**, matching `DESIGN_SOURCE/constraints/mempool_tile_wrap.sdc`.)*
- **What:** Defines the physical clock entering pin `clk_i` with a `6.8 ns` period (`50%` duty cycle: rising edge at `0 ns`, falling edge at `3.4 ns`).
- **Why `6.8 ns` instead of `4.0 ns`:** As logged in [HIT_AND_TRIALS_DEBUG_LOG.md](../../HIT_AND_TRIALS_DEBUG_LOG.md) Entry #11, `4.0 ns` hit an intrinsic netlist delay floor (`-0.193 ns` WNS), causing OpenROAD Resizer to loop endlessly. At `6.8 ns` (the original MemPool target), Stage 2.1 passed cleanly with **`0.000 ns` WNS/TNS**.

### `create_clock -name vclk_i -period 6.8000`

* *(In `1_2_yosys.sdc` line 16: `create_clock -name vclk_i -period 6.8 -waveform {0 3.4}`.)*
- **What:** Creates a **Virtual Clock** named `vclk_i` — notice there is **NO `[get_ports ...]`** at the end! It does not attach to any wire inside our chip.
- **Why does a virtual clock exist?**
  - Inside our chip, `clk_i` will later get a real Clock Tree (buffers with real insertion delay in Stage 4 CTS).
  - Outside our chip (external reset controller or neighboring tiles), signals originate from flip-flops clocked by an *external* clock that we don't physically route inside this tile.
  - `vclk_i` acts as that external reference clock for `set_input_delay` / `set_output_delay` (used by `rst_ni` in our active SDC, and by all TCDM/refill ports in the original `DESIGN_SOURCE` SDC).

> 💡 **Interview answer:** "`clk_i` is the physical clock port feeding internal flip-flops. `vclk_i` is a virtual clock with no port — it models the launch/capture clock of external neighboring logic for boundary I/O timing constraints without getting altered when CTS inserts buffers on `clk_i`."

---

## 5. Clock Realism Parameters (Before CTS)

### `set_clock_latency 0.0700 [get_clocks {clk_i}]` *(and `vclk_i`)*

* **What:** Tells pre-CTS tools: *"Assume the clock tree (once built in Stage 4) will take `0.07 ns` (`70 ps`) to reach flip-flop clock pins from the `clk_i` port."*
- **Why:** Before Stage 4 CTS (`TritonCTS`), the clock net is still "ideal" (zero delay). Giving a `70 ps` latency estimate keeps I/O timing realistic relative to external logic. Once Stage 4 builds the actual clock buffers, `set_propagated_clock` replaces this ideal estimate with real buffer delays.

### `set_clock_uncertainty 0.0800 clk_i`

* **What:** Subtracts `0.08 ns` (`80 ps`) from every setup clock period (`6.800 - 0.080 = 6.720 ns` effective budget) and adds `80 ps` margin to hold checks.
- **Why `80 ps`:** Real silicon clocks are never mathematically perfect. This `80 ps` reserves margin for:
  1. **PLL / Clock Jitter** (cycle-to-cycle arrival variation)
  2. **Pre-CTS Clock Skew** (one flop getting the clock slightly earlier/later than another)
  3. **OCV / Modeling Margin** (on-chip process variation)

> 💡 **Interview answer:** "`set_clock_uncertainty` models jitter, skew, and OCV margin (`80 ps`), tightening both setup and hold checks so the chip won't fail due to real-world clock non-idealities."

### `set_max_transition -clock_path 0.0400 [get_clocks {clk_i}]` *(and `vclk_i`)*

* **What:** Limits the rise/fall slew time on the **clock network** to **$\le 40\text{ ps}$** (`0.04 ns`).
- **Why stricter than data (`-clock_path`)?** Slow clock edges increase jitter sensitivity, crosstalk susceptibility, and setup/hold uncertainty across thousands of flip-flops. `TritonCTS` uses this `40 ps` cap to choose strong enough clock buffers (`CLKBUF_*`).

---

## 6. Boundary I/O Timing (`set_input_delay` & `set_output_delay`)

These make up **1,271 lines** of `ORFS_NANGATE45/mempool_tile_wrap.sdc` (`569` input delays + `702` output delays = all `1,271` signal ports, leaving only `clk_i` for **`1,272` total I/O pins**), and **`2,542` lines** in `1_synth.sdc` (where OpenROAD splits `-rise -max` and `-fall -max`).

### What They Mean

* **`set_input_delay X -clock C [get_ports P]`**: *"External logic outside this tile already spent `X` ns after the clock edge before signal `P` arrives at our input pin."*
- **`set_output_delay Y -clock C [get_ports Q]`**: *"External logic outside this tile needs `Y` ns before the next clock edge, so our tile must drive output `Q` early enough to leave `Y` ns margin."*

### 🔍 Crucial Engineering Comparison: Bundle SDC vs. Original MemPool SDC

| Port Group | Active `1_synth.sdc` / `ORFS_NANGATE45` SDC | Original `DESIGN_SOURCE/constraints/mempool_tile_wrap.sdc` | Senior PD Insight |
| :--- | :--- | :--- | :--- |
| **`rst_ni`** (Reset) | `set_input_delay 1.2000 -clock vclk_i` | `0.30 * 6.8 = 2.04 ns` (`vclk_i`) | Bundle kept `0.30 * 4.0 = 1.2 ns` (`1.2000 ns` in `1_synth.sdc`), leaving `5.6 ns` inside the tile at `6.8 ns`. |
| **`tcdm_*req_*` / `resp_*`** (TCDM Neighbor Links) | **`0.0000 ns`** (`-clock clk_i -max 0`) | **`0.65 * T`** (`4.42 ns`) or **`0.85 * T`** (`5.78 ns`) on `vclk_i` | **Big difference!** The 2022 ORFS bundle export zeroed (`-max 0`) all TCDM/AXI I/O delays so standalone single-tile ORFS benchmarks don't choke on external I/O paths. |
| **`axi_mst_*` / `wake_up_i` / `scan_data_i`** | **`0.0000 ns`** (`-clock clk_i -max 0`) | Unconstrained (`io_delay = 0` commented out) | Gives our single-tile implementation the full `6.8 ns` internal budget, assuming I/O signals are registered near boundaries at top-level integration. |

> 💡 **Senior PD Takeaway (Great for Viva / Interview):**  
> *"In our active ORFS flow (`1_synth.sdc`), `rst_ni` has a `1.2 ns` input delay against `vclk_i`, while the TCDM/AXI boundary ports have `0.0 ns` external delay (from the 2022 TILOS ORFS bundle export). That's why Stage 2.1 passed with `0.000 ns` WNS easily. In full multi-tile chip-top assembly, you'd restore the fractional TCDM budgets (`0.65T` / `0.85T`) from `DESIGN_SOURCE/constraints/mempool_tile_wrap.sdc` so neighboring tiles share the clock cycle fairly."*

---

## 7. Quick Reference Cheat-Sheet

| SDC Command | Our Value (`1_synth.sdc`) | Meaning in Plain English |
| :--- | :--- | :--- |
| `create_clock clk_i` | `6.8000 ns` (`147 MHz`) | Master physical clock period |
| `create_clock vclk_i` | `6.8000 ns` (virtual) | External reference clock for `rst_ni` |
| `set_clock_latency` | `0.0700 ns` (`70 ps`) | Pre-CTS estimated clock tree delay |
| `set_clock_uncertainty` | `0.0800 ns` (`80 ps`) | Jitter + skew + OCV margin |
| `set_max_transition -clock_path` | `0.0400 ns` (`40 ps`) | Max allowed slew on clock wires |
| `set_max_fanout` | `16` | Max loads any single gate can drive |
| `set_case_analysis 0` | `scan_enable_i = 0` | Analyze functional mode, not DFT scan |
| `set_false_path` | `-from tile_id_i_*` | Ignore static tie-off tile ID pins |
| `set_input_delay` / `set_output_delay` | `1.2 ns` (`rst_ni`), `0.0 ns` (rest) | External timing consumed before/after pins |
