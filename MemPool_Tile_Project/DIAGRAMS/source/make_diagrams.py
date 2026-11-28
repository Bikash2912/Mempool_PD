"""Draws every figure in DIAGRAMS/.   Usage:  python make_diagrams.py [name-filter]
Writes ../svg/*.svg and, when Chrome or Edge is found, ../png/*.png (2x).  Needs Pillow."""
import collections, os, re, subprocess, sys, tempfile
from draw import Fig, ROLE, INK, SUB, LINE, HAIR, tw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
FIGS = []
BLUE, ORANGE, VIOLET, TEAL, GREY, RED, GREEN = '#2370cd', '#c9571a', '#5a3dcf', '#00806a', '#5c5c5c', '#c22f30', '#17802a'
NET = 'DESIGN_SOURCE/synthesized_netlist/mempool_tile_wrap.v'
M = {}  # numbers re-counted from the netlist by measure()


def fig(fn):
    FIGS.append(fn)
    return fn


def measure():
    """Re-count the netlist so the figure 02 sub-block numbers are never typed by hand."""
    t = open(os.path.join(os.path.dirname(OUT), *NET.split('/'))).read()
    mod = {m[1]: m[2] for m in re.finditer(r'^\s*module\s+(\w+)\s*\((?:.*?)\);(.*?)^\s*endmodule', t, re.M | re.S)}
    memo = {}

    def insts(m):
        return re.finditer(r'\n\s+([A-Za-z_]\w*)\s+(\w+)\s*\(', mod[m])

    def cnt(m):
        if m not in memo:
            c = collections.Counter()
            for a in insts(m):
                if a[1] in mod: c += cnt(a[1])
                elif re.match(r'DL[HL]_', a[1]): c['la'] += 1; c['n'] += 1
                elif re.match(r'S?DFF', a[1]): c['ff'] += 1; c['n'] += 1
                elif re.search(r'_X\d+$', a[1]): c['n'] += 1
            memo[m] = c
        return memo[m]

    def kids(m):
        return [(a[2], cnt(a[1])) for a in insts(m) if a[1] in mod]

    s, p = collections.Counter(), collections.Counter()
    for k in range(4):
        for n, c in kids(f'mempool_cc_00001000_{k}'):
            if n == 'i_snitch': s += c
            if n == 'i_snitch_ipu': p += c
    ic = [m for m in mod if m.startswith('snitch_icache_s0000')][0]
    r = collections.Counter(cnt(ic))
    for n, c in kids(ic):
        if n.endswith('i_snitch_icache_l0') or n == 'i_lookup': r.subtract(c)
    for k, c in (('snitch', s), ('ipu', p), ('icrest', r)):
        M[k] = (c['n'], c['ff'], c['la'])
    tot = cnt('mempool_tile_wrap')
    assert (tot['n'], tot['ff'], tot['la']) == (137327, 12339, 5650), tot


# ------------------------------------------------------------------ 01
@fig
def f01():
    d = Fig('01_tile_architecture', 1860, 1300, 'MemPool Tile - architecture',
            'Four Snitch cores share one instruction cache and reach 16 local SRAM banks, the neighbour links, or the AXI bus. Every block and link is traced from the gate netlist.',
            NET + ' (module mempool_tile_00000000_00001000, instance-to-instance net trace).')
    d.rect(120, 105, 1530, 1120, '#fcfcfc', INK, 2.4, r=14)
    d.text(136, 1210, 'i_tile', 16, True, anchor='start')
    # I-cache
    d.group(470, 125, 800, 235, 'icache', 'Shared L1 instruction cache - 2 KiB, 2-way, 32 lines x 256 bit per way')
    d.box(490, 165, 130, 62, 'plain', 'Refill', ['from AXI'], 15, 13)
    d.box(670, 165, 130, 62, 'plain', 'Miss handler', [], 15)
    d.box(850, 165, 170, 62, 'plain', 'Lookup + tags', ['tags in latches'], 15, 13)
    d.box(1075, 165, 175, 62, 'mem', 'Line data', ['4 x 64x64 SRAM'], 15, 13)
    d.arrow([(670, 196), (620, 196)], both=True); d.arrow([(850, 196), (800, 196)], both=True); d.arrow([(1020, 196), (1075, 196)], both=True)
    X = [490, 685, 880, 1075]
    for i, x in enumerate(X):
        d.box(x, 278, 175, 66, 'icache', f'L0 cache {i}', ['4 lines x 256 bit'], 15, 13)
        d.box(x, 415, 175, 88, 'core', f'Snitch core {i}', ['RV32 core + IPU', '8 outstanding loads'], 16, 13)
        d.arrow([(x + 60, 415), (x + 60, 344)], color=ORANGE)
        d.arrow([(x + 115, 344), (x + 115, 415)], color=ORANGE)
        d.arrow([(x + 60, 503), (x + 60, 578)], color=BLUE)
        d.arrow([(x + 115, 578), (x + 115, 503)], color=BLUE)
    d.text(1284, 384, 'fetch address up,', 13, fill=SUB, anchor='start')
    d.text(1284, 402, '32-bit instruction down', 13, fill=SUB, anchor='start')
    d.line([(577, 262), (1163, 262)], ORANGE, 3)  # shared by all four L0 caches
    for x in X:
        d.line([(x + 87, 262), (x + 87, 278)], ORANGE, 3)
    d.arrow([(935, 262), (935, 227)], 'L0 miss (4 to 1)', (945, 250), 'start', color=ORANGE)
    d.arrow([(735, 227), (735, 262)], '256-bit line', (745, 250), 'start', color=ORANGE)
    # shims
    d.group(470, 545, 800, 115, 'net', None)
    for i, x in enumerate(X):
        d.box(x, 578, 175, 68, 'net', f'TCDM shim {i}', ['+ address scrambler'], 15, 13)
    d.text(905, 688, 'each shim picks: local bank, remote tile or SoC', 14, True, fill=VIOLET)
    # local crossbars
    d.box(470, 770, 440, 84, 'net', 'Local request crossbar  8 x 16', ['round-robin arbiter per bank', '4 cores + 4 remote ports in'], 17, 14)
    d.box(950, 770, 320, 84, 'net', 'Local response crossbar', ['16 x 8'], 17, 14)
    d.arrow([(560, 660), (560, 770)], '4 requests', (572, 700), 'start', BLUE, sw=3)
    d.arrow([(1180, 770), (1180, 660)], '4 responses', (1192, 700), 'start', BLUE, sw=3)
    # banks
    d.group(470, 945, 800, 250, 'mem', None)
    w = 45.5
    for b in range(16):
        x = 484 + b * 48.4
        f, s = ROLE['plain']
        d.rect(x, 978, w, 62, f, s, 1.4, r=4); d.text(x + w / 2, 1014, f'A{b}', 13)
        f, s = ROLE['mem']
        d.rect(x, 1072, w, 86, f, s, 1.6, r=4); d.text(x + w / 2, 1112, f'B{b}', 14, True); d.text(x + w / 2, 1132, '1 KiB', 12, fill='#333333')
        d.arrow([(x + w / 2, 1040), (x + w / 2, 1072)], both=True, sw=1.3)
    d.text(484, 967, 'TCDM scratchpad - 16 KiB in 16 word-interleaved banks', 14, True, fill=TEAL, anchor='start')
    d.text(870, 1181, 'A = tcdm_adapter (atomics, LR/SC)     B = fakeram45_256x32, single port', 13, fill=SUB)
    d.arrow([(690, 854), (690, 945)], '16 bank requests', (702, 908), 'start', TEAL, sw=3)
    d.arrow([(1110, 945), (1110, 854)], '16 bank responses', (1122, 908), 'start', TEAL, sw=3)
    # AXI side
    d.box(290, 165, 140, 62, 'axi', ['Cache AXI', 'adapter'], (), 15)
    d.arrow([(490, 186), (430, 186)], color=GREY); d.arrow([(430, 208), (490, 208)], color=GREY)
    d.box(290, 330, 140, 60, 'axi', 'AXI mux', ['2 to 1'], 15, 13)
    d.arrow([(360, 227), (360, 330)], 'refill', (370, 285), 'start', GREY, both=True)
    d.box(290, 460, 140, 60, 'axi', ['Core AXI', 'adapter'], (), 15)
    d.arrow([(360, 460), (360, 390)], 'SoC data', (370, 431), 'start', GREY, both=True)
    d.box(290, 582, 140, 62, 'axi', 'SoC demux', ['4 cores to 1'], 15, 13)
    d.arrow([(360, 582), (360, 520)], color=GREY, both=True)
    d.arrow([(470, 613), (430, 613)], color=BLUE, both=True)
    d.box(150, 330, 100, 60, 'reg', 'AXI cut', ['registers'], 15, 13)
    d.arrow([(290, 360), (250, 360)], color=GREY, both=True)
    d.arrow([(150, 360), (30, 360)], color=GREY, both=True, sw=3)
    d.text(12, 320, 'AXI master', 15, True, anchor='start'); d.text(12, 341, '128-bit data', 13, fill=SUB, anchor='start')
    d.text(12, 390, 'to L2 / SoC', 13, fill=SUB, anchor='start')
    d.text(140, 735, 'Control pins', 15, True, anchor='start')
    d.note(140, 760, ['clk_i, rst_ni', 'tile_id_i[1:0] to cores, shims,', '   remote request crossbar', 'wake_up_i[3:0], one per core', 'scan_enable / data_i / data_o'], 14)
    # remote master side
    d.box(1320, 555, 150, 60, 'net', ['Remote request', 'crossbar 4 x 4'], (), 15)
    d.box(1320, 640, 150, 60, 'net', ['Remote resp.', 'crossbar 4 x 4'], (), 15)
    d.arrow([(1270, 585), (1320, 585)], color=BLUE, sw=3)
    d.arrow([(1320, 652), (1270, 652)], color=BLUE, sw=3)
    d.box(1510, 555, 115, 60, 'reg', 'spill reg', ['x4'], 14, 13)
    d.box(1510, 640, 115, 60, 'reg', 'fall-through', ['reg x4'], 14, 13)
    d.arrow([(1470, 585), (1510, 585)]); d.arrow([(1510, 670), (1470, 670)])
    d.arrow([(1625, 585), (1700, 585)], color=VIOLET, sw=3); d.arrow([(1700, 670), (1625, 670)], color=VIOLET, sw=3)
    d.text(1708, 560, 'TCDM master', 15, True, anchor='start'); d.text(1708, 590, 'requests out', 13, fill=SUB, anchor='start')
    d.text(1708, 675, 'responses in', 13, fill=SUB, anchor='start')
    d.note(1708, 617, ['North, Northeast,', 'East, Local'], 13, 1.4)
    # remote slave side
    d.box(1510, 725, 115, 60, 'reg', 'fall-through', ['reg x4'], 14, 13)
    d.box(1510, 805, 115, 60, 'reg', 'spill reg', ['x4'], 14, 13)
    # inbound request hops over the response line
    d.raw(f'<path d="M1510 740 L1188 740 A8 8 0 0 0 1172 740 L860 740 L860 769" fill="none" stroke="{VIOLET}" stroke-width="2.4" marker-end="url(#a{VIOLET[1:]})"/>')
    d.colors.add(VIOLET)
    d.text(1000, 732, '4 remote requests', 14, halo=True)
    d.arrow([(1270, 835), (1510, 835)], '4 remote responses', (1390, 860), 'middle', VIOLET, sw=2.4)
    d.arrow([(1700, 755), (1625, 755)], color=VIOLET, sw=3); d.arrow([(1625, 835), (1700, 835)], color=VIOLET, sw=3)
    d.text(1708, 735, 'TCDM slave', 15, True, anchor='start'); d.text(1708, 760, 'requests in', 13, fill=SUB, anchor='start')
    d.text(1708, 840, 'responses out', 13, fill=SUB, anchor='start')
    d.note(1708, 785, ['North, Northeast,', 'East, Local'], 13, 1.4)
    d.legend(440, 1255, [('core', 'core'), ('icache', 'instruction cache'), ('net', 'TCDM interconnect'), ('mem', 'SRAM macro'), ('reg', 'port register'), ('axi', 'AXI / SoC path')])
    return d


# ------------------------------------------------------------------ 02
@fig
def f02():
    rows = [  # depth, instance, module, cells, ff, latch, macros, role
        (0, 'mempool_tile_wrap', 'top level, 1,272 pins', 137327, 12339, 5650, 20, 'plain'),
        (1, 'i_tile', 'mempool_tile_00000000_00001000', 137327, 12339, 5650, 20, 'plain'),
        (2, 'gen_cores_0..3', 'mempool_cc  x4', 55040, 6048, 0, 0, 'core'),
        (3, 'i_snitch', 'RV32 core: register file, LSU', *M['snitch'], 0, 'core'),
        (3, 'i_snitch_ipu', 'integer processing unit', *M['ipu'], 0, 'core'),
        (2, 'gen_caches_0__i_snitch_icache', 'snitch_icache', 27557, 1751, 5650, 4, 'icache'),
        (3, 'gen_prefetcher_0..3 / L0', 'snitch_icache_l0  x4', 17661, 596, 4112, 0, 'icache'),
        (3, 'i_lookup', '2 tag latch memories + 4 x fakeram45_64x64', 4565, 385, 1538, 4, 'icache'),
        (3, 'i_handler, i_refill, arbiters', 'miss handling and AXI refill', *M['icrest'], 0, 'icache'),
        (2, 'i_local_req_interco', 'stream_xbar 8 x 16', 16750, 192, 0, 0, 'net'),
        (2, 'i_local_resp_interco', 'stream_xbar 16 x 8', 10045, 168, 0, 0, 'net'),
        (2, 'gen_banks_0..15 adapter', 'tcdm_adapter  x16', 13306, 1840, 0, 0, 'mem'),
        (2, 'gen_banks_0..15 mem_bank', 'fakeram45_256x32  x16', 0, 0, 0, 16, 'mem'),
        (2, 'gen_core_mux_0..3', 'address scrambler + tcdm_shim  x4', 2484, 136, 0, 0, 'net'),
        (2, 'i_remote_req / resp_interco', 'stream_xbar 4 x 4  x2', 3408, 36, 0, 0, 'net'),
        (2, 'gen_tcdm_registers_0..3', 'port registers  x16', 3060, 1160, 0, 0, 'reg'),
        (2, 'SoC / AXI path', 'demux, 2 adapters, mux, AXI cut', 5655, 1008, 0, 0, 'axi'),
        (2, 'glue', 'loose cells in the tile', 22, 0, 0, 0, 'plain'),
    ]
    d = Fig('02_module_hierarchy', 1700, 1030, 'Module hierarchy and where the cells go',
            'The four cores and the instruction cache hold 60% of the standard cells; all 5,650 latches sit inside the instruction cache.',
            NET + ', hierarchical count. Total agrees with ARCHITECTURE/netlist_summary_raw.json (137,347 leaf cells including 20 macros).')
    y0, rh = 150, 44
    for x, t, a in [(60, 'Instance', 'start'), (560, 'Module', 'start'), (1030, 'Std cells', 'end'), (1135, 'Flip-flops', 'end'), (1230, 'Latches', 'end'), (1320, 'Macros', 'end'), (1360, 'Share of std cells', 'start')]:
        d.text(x, y0 - 14, t, 15, True, fill=SUB, anchor=a)
    d.line([(40, y0), (1660, y0)], INK, 1.5)
    for i, (dep, n, m, c, ff, la, mac, role) in enumerate(rows):
        y = y0 + 8 + i * rh
        x = 60 + dep * 34
        f, s = ROLE[role]
        if dep:
            par = next(j for j in range(i - 1, -1, -1) if rows[j][0] == dep - 1)
            px = 60 + (dep - 1) * 34 + 14
            d.line([(px, y0 + 8 + par * rh + 34), (px, y + 18), (x, y + 18)], '#9a9a9a', 1.4)
        d.rect(x, y + 2, tw(n, 15, True) + 26, 32, f, s, 1.6, r=5)
        d.text(x + 13, y + 23, n, 15, True, anchor='start')
        d.text(560, y + 23, m, 14, anchor='start', fill='#333333')
        for xx, v in [(1030, c), (1135, ff), (1230, la), (1320, mac)]:
            d.text(xx, y + 23, f'{v:,}' if v else '-', 15, anchor='end')
        if c and dep >= 2:
            bw = 220 * c / 55040
            d.rect(1360, y + 10, bw, 16, '#257de0' if dep == 2 else '#9dc8f7', 'none', 0, r=3)
            d.text(1360 + bw + 8, y + 23, f'{100 * c / 137327:.1f}%' if c > 60 else '<0.1%', 14, anchor='start')
    d.text(40, 980, 'Dark bars sum to 100%. Light bars are part of the dark bar above them.', 13, fill=SUB, anchor='start')
    return d


# ------------------------------------------------------------------ 03
@fig
def f03():
    d = Fig('03_core_complex', 1700, 830, 'Inside one core complex (mempool_cc)',
            'The Snitch core offloads integer-processing-unit work over a registered request/response pair; the data port leaves unregistered towards route select.',
            NET + ', module mempool_cc_00001000_0 (net trace; widths are traced wire counts including handshake). Repeated 4 times per tile.')
    d.rect(330, 130, 990, 590, '#fafcff', BLUE, 2.2, r=14)
    d.text(350, 160, 'mempool_cc  -  about 13,760 standard cells, 1,512 flip-flops each', 16, True, fill=BLUE, anchor='start')
    d.group(380, 205, 400, 420, 'core', 'i_snitch  (11.3k cells)')
    d.box(410, 255, 340, 78, 'plain', 'Fetch + decode + ALU', ['RV32 integer core'], 17, 14)
    d.box(410, 375, 340, 90, 'plain', 'Register file', ['2 read / 2 write ports', '992 flip-flops = 31 x 32 bit (x0 is zero)'], 17, 14)
    d.box(410, 507, 340, 90, 'plain', 'Load/store unit', ['up to 8 outstanding loads', 'responses matched by meta_id[2:0]'], 17, 14)
    d.arrow([(580, 333), (580, 375)], both=True); d.arrow([(580, 465), (580, 507)], both=True)
    d.box(860, 235, 150, 66, 'reg', 'spill reg', ['offload request'], 16, 14); d.box(860, 355, 150, 66, 'reg', 'spill reg', ['offload result'], 16, 14)
    d.box(1100, 250, 190, 160, 'core', 'i_snitch_ipu', ['integer processing unit', '1.6k cells', '116 flip-flops'], 17, 14)
    d.arrow([(780, 268), (860, 268)], '87 b', (820, 258)); d.arrow([(1010, 268), (1100, 268)], '87 b', (1055, 258))
    d.arrow([(1100, 388), (1010, 388)], '38 b', (1055, 378)); d.arrow([(860, 388), (780, 388)], '38 b', (820, 378))
    d.box(860, 500, 190, 48, 'plain', 'request: pass-through', (), 15, dash='5 4'); d.box(860, 570, 190, 48, 'plain', 'response: pass-through', (), 15, dash='5 4')
    d.arrow([(780, 524), (860, 524)], '75 b', (820, 514), color=BLUE); d.arrow([(860, 594), (780, 594)], '36 b', (820, 584), color=BLUE)
    d.arrow([(1050, 524), (1400, 524)], '75-bit data request', (1185, 514), color=BLUE); d.arrow([(1400, 594), (1050, 594)], '36-bit data response', (1185, 584), color=BLUE)
    d.box(1400, 495, 250, 125, 'net', ['Address scrambler', '+ TCDM shim'], ['local bank, remote tile or SoC', '(figure 05)'], 16, 14)
    d.box(40, 250, 200, 90, 'icache', 'L0 + L1 I-cache', ['(figure 04)'], 16, 14)
    d.arrow([(380, 275), (240, 275)], color=ORANGE); d.arrow([(240, 315), (380, 315)], color=ORANGE)
    d.text(290, 264, 'fetch PC', 14, halo=True); d.text(290, 338, '32-bit instr.', 14, halo=True)
    d.box(40, 440, 200, 70, 'axi', 'wake_up_i, tile_id_i', ['hart ID from tile ID'], 15, 13)
    d.arrow([(240, 475), (380, 475)])
    d.text(380, 665, 'Pass-through: the spill registers on the data port synthesised to zero flip-flops, so nothing', 15, anchor='start')
    d.text(380, 690, 'in this block registers the path from load/store unit to crossbar to SRAM.', 15, anchor='start')
    return d


# ------------------------------------------------------------------ 04
@fig
def f04():
    d = Fig('04_instruction_cache', 1760, 1010, 'Instruction cache - how a fetch is served',
            'A fetch hits in the private L0, else looks up the shared L1, else refills a 256-bit line over the 128-bit AXI bus in two beats.',
            NET + ', module snitch_icache_s00000004_... (net trace). Two beats = 256-bit line / 128-bit fill width.')
    d.group(290, 120, 1130, 740, 'icache', 'snitch_icache - 27,557 cells, 5,650 latches, 4 SRAM macros')
    for i in range(4):
        y = 180 + i * 108
        d.box(60, y, 140, 72, 'core', f'Core {i}', (), 17)
        d.box(330, y, 190, 72, 'icache', f'L0 cache {i}', ['4 lines x 256 b, latches'], 16, 13)
        d.arrow([(200, y + 24), (330, y + 24)], color=ORANGE); d.arrow([(330, y + 50), (200, y + 50)], color=ORANGE)
        d.arrow([(520, y + 18), (620, y + 18)], color=ORANGE)
    d.text(246, 194, 'PC', 14, halo=True); d.text(246, 250, 'instr.', 14, halo=True)
    d.box(620, 180, 150, 396, 'net', ['Stream', 'arbiter'], ['4 to 1'], 17, 14)
    d.text(592, 190, 'miss', 14, halo=True)
    d.group(850, 180, 540, 260, 'mem', 'i_lookup  (serial: tags first, then data)')
    d.box(880, 230, 220, 90, 'plain', 'Tag store, 2 ways', ['latch memory, 32 x 25 b each', '1,538 latches'], 16, 13)
    d.box(1150, 230, 215, 90, 'mem', 'Data array', ['64 x 256 b', '4 slices of 64 x 64'], 16, 13)
    d.arrow([(1100, 275), (1150, 275)])
    d.text(1125, 263, 'way', 13, halo=True)
    for s in range(4):
        x = 1148 + s * 56
        d.rect(x, 345, 52, 62, ROLE['mem'][0], ROLE['mem'][1], 1.5, r=4)
        d.text(x + 26, 371, f'S{s}', 14, True); d.text(x + 26, 392, f'{[63, 127, 191, 255][s]}:{[0, 64, 128, 192][s]}', 11.5)
    d.arrow([(1257, 345), (1257, 320)])
    d.text(880, 372, '2 ways x 32 lines x 32 B = 2 KiB', 15, True, anchor='start')
    d.text(880, 397, '64 words = 2 ways x 32 lines', 14, anchor='start', fill='#333333')
    d.arrow([(770, 275), (850, 275)], color=ORANGE); d.text(810, 264, '31 b', 14, halo=True)
    d.box(850, 520, 540, 86, 'icache', 'i_handler', ['returns lines to the right L0, tracks pending misses, writes refills'], 17, 13.5)
    d.arrow([(960, 440), (960, 520)], 'hit/miss + line  289 b', (972, 486), 'start'); d.arrow([(1200, 520), (1200, 440)], 'write line  286 b', (1212, 486), 'start')
    d.line([(850, 592), (568, 592), (568, 238)], ORANGE, 2)
    for i in range(4):
        y = 180 + i * 108
        d.arrow([(568, y + 58), (520, y + 58)], color=ORANGE)
    d.text(700, 616, '256-bit line back to the L0s', 14, halo=True)
    d.box(850, 690, 230, 72, 'net', 'Miss arbiter', ['handler + bypass, 2 to 1'], 16, 13)
    d.arrow([(965, 606), (965, 690)], 'miss', (975, 655), 'start')
    d.box(1160, 690, 230, 72, 'icache', 'i_refill', ['assembles the 256-bit line'], 16, 13)
    d.arrow([(1080, 726), (1160, 726)], '32 b', (1120, 716)); d.arrow([(1275, 690), (1275, 606)], 'line  259 b', (1285, 655), 'start')
    d.box(330, 690, 190, 72, 'icache', 'L0-to-bypass', ['uncached fetches'], 16, 13)
    d.arrow([(520, 726), (850, 726)], 'bypass request  27 b', (685, 716))
    d.box(1140, 790, 115, 48, 'reg', 'req spill', (), 14); d.box(1275, 790, 115, 48, 'reg', 'resp spill', (), 14)
    d.arrow([(1200, 762), (1200, 790)]); d.arrow([(1332, 790), (1332, 762)])
    d.box(1520, 776, 200, 76, 'axi', 'Cache AXI adapter', ['to AXI mux, 128-bit R'], 16, 13)
    d.line([(1197, 838), (1197, 886)], GREY, 2); d.arrow([(1197, 886), (1570, 886), (1570, 852)], color=GREY)
    d.text(1320, 878, 'line address', 14, halo=True)
    d.arrow([(1520, 814), (1390, 814)], color=GREY); d.text(1470, 805, '130 b', 14, halo=True)
    d.note(40, 905, ['Latches: L0 storage 4 x 1,028 = 4,112, plus L1 tags 2 x 769 = 1,538. Of the 5,650 total, 82 are clock-gate latches (DLL_X1).',
                     'Prefetch is wired off in this netlist (enable_prefetching_i tied to 0); in the HEAD RTL it is 1.',
                     'The netlist parameters give 2 ways; the project brief quotes 4.'], 15)
    return d


# ------------------------------------------------------------------ 05
@fig
def f05():
    d = Fig('05_three_routes_of_a_load', 1800, 830, 'One load, three possible routes',
            'The TCDM shim compares the scrambled address with the tile ID and picks a route; only the remote and SoC routes cross port registers.',
            NET + ' for blocks and links; address rules from HEAD RTL mempool_tile.sv (mask_map). Cycle latency is not verified in this project.')
    d.box(40, 375, 150, 80, 'core', 'Core LSU', ['address, data, meta_id'], 17, 12.5)
    d.box(240, 375, 150, 80, 'net', ['Address', 'scrambler'], (), 17)
    d.box(440, 355, 150, 120, 'net', 'TCDM shim', ['address check', 'route select'], 17, 14)
    d.arrow([(190, 415), (240, 415)], color=BLUE); d.arrow([(390, 415), (440, 415)], color=BLUE)
    y = 190
    d.text(640, y - 58, '1  LOCAL - address is in this tile', 17, True, fill=TEAL, anchor='start')
    d.arrow([(515, 355), (515, y), (640, y)], color=TEAL, sw=2.6)
    d.box(640, y - 40, 180, 80, 'net', 'Local req xbar', ['8 x 16, round-robin'], 16, 14)
    d.box(870, y - 40, 170, 80, 'plain', 'tcdm_adapter', ['holds core_id, meta_id'], 16, 13.5)
    d.box(1090, y - 40, 190, 80, 'mem', 'fakeram45_256x32', ['clk to rd_out 0.265 ns'], 16, 13.5)
    d.box(1330, y - 40, 180, 80, 'net', 'Local resp xbar', ['16 x 8'], 16, 14)
    for a, b in [(820, 870), (1040, 1090), (1280, 1330)]:
        d.arrow([(a, y), (b, y)], color=TEAL, sw=2.6)
    d.arrow([(1510, y), (1610, y)], color=TEAL, sw=2.6)
    d.box(1610, y - 30, 150, 60, 'core', 'back to core', (), 16)
    d.text(640, y + 68, 'no port register on the way', 14, fill=SUB, anchor='start')
    y = 415
    d.text(640, y - 58, '2  REMOTE - address is in another tile\'s scratchpad', 17, True, fill=VIOLET, anchor='start')
    d.arrow([(590, y), (640, y)], color=VIOLET, sw=2.6)
    d.box(640, y - 40, 180, 80, 'net', 'Remote req xbar', ['4 x 4, 1 output per port'], 16, 13.5)
    d.box(860, y - 40, 110, 80, 'reg', 'spill reg', ['tile exit'], 16, 14)
    d.box(1010, y - 40, 260, 80, 'plain', 'Other tile', ['slave port reg, its local crossbars', 'and bank, spill reg'], 16, 13.5, dash='6 4')
    d.box(1310, y - 40, 120, 80, 'reg', ['fall-through', 'reg'], ['tile entry'], 15, 13.5)
    d.box(1470, y - 40, 110, 80, 'net', ['Remote', 'resp xbar'], ['4 x 4'], 16, 13.5)
    for a, b in [(820, 860), (970, 1010), (1270, 1310), (1430, 1470), (1580, 1610)]:
        d.arrow([(a, y), (b, y)], color=VIOLET, sw=2.6)
    d.box(1610, y - 30, 150, 60, 'core', 'back to core', (), 16)
    y = 640
    d.text(640, y - 58, '3  SOC - anything outside the scratchpad range', 17, True, fill=GREY, anchor='start')
    d.arrow([(515, 475), (515, y), (640, y)], color=GREY, sw=2.6)
    d.box(640, y - 40, 180, 80, 'axi', 'SoC demux', ['4 cores share one port'], 16, 13.5)
    d.box(870, y - 40, 150, 80, 'axi', ['Core AXI', 'adapter'], ['32 b to 128 b'], 16, 13.5)
    d.box(1070, y - 40, 190, 80, 'axi', 'AXI mux', ['shared with I-cache refill'], 16, 13.5)
    d.box(1310, y - 40, 110, 80, 'reg', 'AXI cut', ['tile exit'], 16, 14)
    d.box(1470, y - 40, 110, 80, 'plain', 'L2 / SoC', ['outside tile'], 16, 14, dash='6 4')
    for a, b in [(820, 870), (1020, 1070), (1260, 1310), (1420, 1470)]:
        d.arrow([(a, y), (b, y)], color=GREY, sw=2.6)
    d.text(1600, y + 5, 'returns the same way', 14, anchor='start', fill=SUB)
    d.note(40, 735, ['Same-bank conflicts: requests from cores and remote ports to one bank are serialised by that bank\'s round-robin arbiter; different banks serve in parallel.',
                     'Each request carries meta_id[2:0] (8 outstanding loads) and core_id[1:0] so the response can be matched to the right core and load.'], 15)
    return d


# ------------------------------------------------------------------ 06
@fig
def f06():
    d = Fig('06_address_map', 1700, 900, 'How a scratchpad address picks a tile, bank and row',
            'Low address bits select the bank, so consecutive words land in consecutive banks; the scrambler keeps a 4 KiB region per tile local.',
            'HEAD RTL mempool_tile.sv, address_scrambler.sv; parameters decoded from netlist module names (NumTiles 4, banks 16, SeqMem 0x1000).')

    def bits(y, fields, label):
        d.text(310, y + 37, label, 16, True, anchor='end')
        x = 330
        for hi, lo, name, role in fields:
            w = 62 * (4 if hi == 31 else hi - lo + 1)
            d.box(x, y, w, 60, role, name, [f'[{hi}:{lo}]'], 15, 14)
            x += w
    d.text(40, 150, 'Interleaved view (what the crossbars decode)', 18, True, anchor='start')
    bits(175, [(31, 16, 'must match TCDM base', 'plain'), (15, 8, 'row in bank (256 words)', 'mem'), (7, 6, 'tile (4)', 'net'), (5, 2, 'bank (16)', 'icache'), (1, 0, 'byte', 'plain')], 'TCDM address')
    d.arrow([(826, 235), (826, 290)], 'SRAM addr_in[7:0]', (836, 270), 'start', TEAL)
    d.arrow([(1136, 235), (1136, 290)], 'this tile, or port', (1126, 270), 'end', VIOLET)
    d.arrow([(1322, 235), (1322, 290)], 'crossbar output', (1332, 270), 'start', ORANGE)
    d.text(330, 325, '4 tiles x 16 banks x 256 words x 4 B = 64 KiB shared scratchpad, 16 KiB of it in this tile.', 15, anchor='start')
    d.text(330, 350, 'Crossbar target address = {row[7:0], bank[3:0]} = 12 bits, matching the tgt_addr[11:0] ports.', 15, anchor='start')
    d.text(40, 420, 'What the address scrambler changes (sequential region: the first 4 x 4 KiB = 16 KiB of the address space)', 18, True, anchor='start')
    bits(450, [(31, 14, 'unchanged', 'plain'), (13, 12, 'tile', 'net'), (11, 6, 'row within tile region', 'mem'), (5, 2, 'bank', 'icache'), (1, 0, 'byte', 'plain')], 'From the core')
    bits(580, [(31, 14, 'unchanged', 'plain'), (13, 8, 'row within tile region', 'mem'), (7, 6, 'tile', 'net'), (5, 2, 'bank', 'icache'), (1, 0, 'byte', 'plain')], 'To the crossbars')
    d.arrow([(640, 510), (1012, 580)], color=VIOLET, sw=2.4); d.arrow([(888, 510), (764, 580)], color=TEAL, sw=2.4)
    d.text(1098, 552, 'the two fields swap places', 14, anchor='start')
    d.note(40, 700, ['**Why it matters',
                     'Without the swap, consecutive 64-byte blocks of a core\'s stack would be spread over all four tiles. With it, 4 KiB per tile (1 KiB per core) stays local,',
                     'while the rest of the scratchpad stays interleaved across tiles.',
                     'Inferred: four tiles of four cores follows from tile_id_i[1:0] and NumTiles = 4. Assuming four groups of one tile, the HEAD RTL picks the remote port as',
                     '(target group XOR own group) and port 0 would go unused. Confirm against the 2022 TILOS RTL snapshot before quoting.'], 15)
    return d


# ------------------------------------------------------------------ 07
@fig
def f07():
    d = Fig('07_sram_macros', 1700, 920, 'The two SRAM macros and how they are used',
            'Both macros are single-port, and every signal pin sits on the left edge in R0 - which is why orientation drives the floorplan.',
            'MACROS/*.csv; pin edges from MACROS/lef (signal pins on metal3 at x = 0); tie-offs from the netlist. Both outlines at one scale.')

    def macro(x, y, w, h, name, ad, dw):
        k = 2.6
        f, s = ROLE['mem']
        W, H = w * k, h * k
        d.rect(x, y, W, H, f, s, 2, r=2)
        d.rect(x, y, 8, H, s, s, 0, r=0)
        d.text(x + W / 2 + 4, y + H / 2 - 8, name, 20, True)
        d.text(x + W / 2 + 4, y + H / 2 + 16, f'{w:.2f} x', 14); d.text(x + W / 2 + 4, y + H / 2 + 35, f'{h:.2f} um', 14)
        pins = ['clk', 'ce_in', 'we_in', f'addr_in[{ad - 1}:0]', f'wd_in[{dw - 1}:0]', f'w_mask_in[{dw - 1}:0]', f'rd_out[{dw - 1}:0]']
        for i, n in enumerate(pins):
            py = y + H * (i + .5) / 7
            d.arrow([(x - 70, py), (x, py)] if i < 6 else [(x, py), (x - 70, py)], color=LINE if i < 6 else TEAL)
            d.text(x - 78, py + 5, n, 14, anchor='end', mono=True)
    d.text(60, 150, 'fakeram45_256x32   x16', 19, True, anchor='start')
    macro(300, 180, 60.61, 169.40, '256x32', 8, 32)
    d.note(490, 225, ['**TCDM scratchpad bank', '256 words x 32 b = 1 KiB', '16 banks = 16 KiB', 'clk to rd_out 0.265 ns', 'setup / hold 0.050 ns', '107 signal pins + VDD, VSS', 'area 10,267 um2 each', 'pins metal3, power metal4', 'ce_in gets inverted request', 'w_mask_in tied to 0'], 15)
    d.text(860, 150, 'fakeram45_64x64   x4', 19, True, anchor='start')
    macro(1100, 180, 56.05, 102.20, '64x64', 6, 64)
    d.note(1290, 205, ['**I-cache line slice', '64 words x 64 b = 512 B', '4 slices = one 256-bit line', 'clk to rd_out 0.237 ns', 'setup / hold 0.050 ns', '201 signal pins + VDD, VSS', 'area 5,728 um2 each'], 15)
    d.text(860, 505, 'Four slices side by side make one 64 x 256 array', 16, True, anchor='start')
    for s in range(4):
        d.box(860 + s * 190, 525, 180, 70, 'mem', f'slice {3 - s}', [f'line[{[255, 191, 127, 63][s]}:{[192, 128, 64, 0][s]}]'], 16, 14)
    d.arrow([(860, 625), (1610, 625)], both=True)
    d.text(1235, 650, 'one 256-bit cache line per access', 15)
    d.text(60, 700, 'Pin edge by orientation', 16, True, anchor='start')
    for i, (o, t) in enumerate([('R0  (DEF: N)', 'pins face left'), ('MY  (DEF: FN)', 'pins face right')]):
        x = 60 + i * 330
        d.rect(x, 725, 90, 110, ROLE['mem'][0], ROLE['mem'][1], 2, r=2)
        d.rect(x + 82 * i, 725, 8, 110, ROLE['mem'][1], ROLE['mem'][1], 0, r=0)
        d.text(x + 108, 772, o, 16, True, anchor='start'); d.text(x + 108, 796, t, 15, anchor='start')
    d.note(860, 712, ['**Model limits', 'Academic stand-ins: constant delay tables, zero leakage, 1.1 V / 25 C typical.', 'No Verilog model and no GDS supplied, so read-during-write behaviour is unverified.', 'Write mask and byte enables of all banks are constants in this netlist: use it for', 'physical design, not as proof that byte writes work.'], 15)
    return d


# ------------------------------------------------------------------ 08
@fig
def f08():
    d = Fig('08_tcdm_adapter', 1600, 800, 'TCDM adapter - one per bank, adds atomics in front of a plain SRAM',
            'Loads and stores pass straight through; an atomic holds the bank for one extra cycle to write the result back.',
            'HEAD RTL tcdm_adapter.sv (not matched to the 2022 netlist); widths from the net trace. Module suffix _1_0 read as LrScEnable=1, RegisterAmo=0.')
    d.group(260, 130, 800, 380, 'plain', None, op='0')
    d.text(276, 504, 'tcdm_adapter  -  about 830 cells, 115 flip-flops', 15, True, anchor='start', fill=SUB)
    d.box(40, 175, 150, 70, 'net', ['Local req', 'xbar'], (), 16); d.box(40, 385, 150, 70, 'net', ['Local resp', 'xbar'], (), 16)
    d.box(300, 175, 200, 70, 'plain', 'Request mux', ['core or AMO write-back'], 16, 14)
    d.box(560, 175, 200, 70, 'plain', 'LR/SC reservation', ['1 address + core ID'], 16, 14)
    d.box(800, 175, 225, 70, 'plain', 'AMO unit', ['swap, add, logic, min/max'], 16, 14)
    d.box(300, 385, 200, 70, 'reg', 'Metadata register', ['core_id, meta_id, port'], 16, 14)
    d.box(560, 385, 200, 70, 'reg', 'Read-data FIFO', ['depth 2, fall-through'], 16, 14)
    d.box(1140, 250, 170, 160, 'mem', 'SRAM bank', ['fakeram45', '256x32'], 18, 15)
    d.arrow([(190, 210), (300, 210)], '55 b', (228, 200)); d.arrow([(500, 210), (560, 210)], both=True)
    d.arrow([(370, 245), (370, 385)], 'who asked', (362, 372), 'end')
    d.line([(430, 245), (430, 300)], TEAL, 2); d.arrow([(430, 300), (1140, 300)], '42 b:  ce, we, addr[7:0], wdata[31:0]', (640, 290), color=TEAL)
    d.line([(1140, 345), (660, 345)], TEAL, 2); d.arrow([(660, 345), (660, 385)], color=TEAL); d.text(800, 337, '32 b rd_out', 14, halo=True)
    d.arrow([(940, 345), (940, 245)], 'old value', (950, 278), 'start', color=TEAL)
    d.arrow([(912, 175), (912, 155), (345, 155), (345, 175)], color=RED)
    d.text(640, 150, 'AMO result written back', 14, halo=True)
    d.arrow([(300, 410), (190, 410)], 'metadata', (226, 401))
    d.arrow([(660, 455), (660, 482), (115, 482), (115, 455)], 'read data  (42 b together with metadata)', (420, 473), color=TEAL)
    d.text(40, 570, 'State machine', 18, True, anchor='start')
    d.box(260, 590, 180, 76, 'good', 'Idle', ['loads, stores, LR, SC'], 17, 13.5); d.box(700, 590, 220, 76, 'warn', 'DoAMO', ['ready = 0, write back'], 17, 14)
    d.arrow([(440, 612), (700, 612)], 'accepted AMO: read old value', (570, 602)); d.arrow([(700, 645), (440, 645)], 'next cycle', (570, 667))
    d.note(970, 612, ['During DoAMO the bank accepts nothing else, so an atomic', 'costs other requesters of that bank one cycle.', 'A third state, WriteBackAMO, exists only if RegisterAmo = 1.'], 15)
    d.text(40, 730, 'Byte enables arrive at the tile ports, but the SRAM mask is tied to 0 in this netlist.', 15, anchor='start')
    return d


# ------------------------------------------------------------------ 09
@fig
def f09():
    d = Fig('09_tile_pins', 1600, 800, 'The 1,272 tile pins, by interface',
            'A third of the pins are AXI and two thirds are neighbour links; the configs confine all of them to the left die edge.',
            NET + ' (mempool_tile_wrap port list); ORFS_NANGATE45/config*.mk for the pin edge.')
    d.rect(620, 140, 360, 530, '#fcfcfc', INK, 2.4, r=12)
    d.text(800, 385, 'mempool_tile_wrap', 20, True); d.text(800, 412, '1,272 pins', 17); d.text(800, 438, '570 in, 702 out', 15, fill=SUB)
    d.box(40, 170, 400, 120, 'axi', 'AXI master   429 pins', ['requests out 285:  AW, W 128 b data, AR', 'responses in 144:  R 128 b data, B'], 18, 14)
    d.arrow([(620, 215), (440, 215)], '285', (530, 205), color=GREY, sw=3); d.arrow([(440, 250), (620, 250)], '144', (530, 273), color=GREY, sw=3)
    d.box(40, 400, 400, 150, 'plain', 'Control   11 pins', ['clk_i, rst_ni', 'tile_id_i[1:0]   static strap', 'wake_up_i[3:0]   one per core', 'scan_enable_i, scan_data_i, scan_data_o'], 18, 14)
    d.arrow([(440, 475), (620, 475)], '10 in, 1 out', (530, 463), both=True, sw=2)
    d.text(1370, 165, 'TCDM master   4 x 103 = 412 pins', 17, True)
    d.text(1370, 432, 'TCDM slave   4 x 105 = 420 pins', 17, True)
    for i, n in enumerate(['North', 'Northeast', 'East', 'Local']):
        y = 180 + i * 56
        d.box(1180, y, 380, 46, 'net', f'{n}:  request out 60, response in 43', (), 14)
        d.arrow([(980, y + 14), (1180, y + 14)], color=VIOLET); d.arrow([(1180, y + 34), (980, y + 34)], color=VIOLET)
        y = 447 + i * 56
        d.box(1180, y, 380, 46, 'net', f'{n}:  request in 61, response out 44', (), 14)
        d.arrow([(1180, y + 14), (980, y + 14)], color=VIOLET); d.arrow([(980, y + 34), (1180, y + 34)], color=VIOLET)
    d.note(40, 712, ['Counts per link include the reverse ready wire. Master request = 12 address + 32 data + 4 byte enable + 4 atomic op + 3 meta_id + 2 core_id + write + valid + ready = 60.',
                     'Check: 429 + 412 + 420 + 11 = 1,272.'], 14.5)
    return d


# ------------------------------------------------------------------ 10
@fig
def f10():
    d = Fig('10_pd_flow_status', 1800, 880, 'Physical design flow and status',
            'Synthesis and floorplan initialisation are complete; the 20 macros are placed and the next step is tapcell insertion.',
            'PD_REPORTS_AND_RESULTS/PROGRESS_TRACKER.md, stage logs, 2_2_floorplan_macro.def/.tcl. Status as of 2026-11-29.')
    S = [('1  Synthesis', 'Yosys 0.64 + ABC', 'good', ['1_1  canonicalize', '1_2  synth + ABC map', '1_synth  link to ODB'], ['137,427 std cells', '20 macros, 142,812 nets', '392,938 um2', '0 errors'], 'Done'),
         ('2  Floorplan', 'OpenROAD 26Q2', 'warn', ['2_1  die, rows, tie cells', '2_2  macro placement', '2_3  tapcell', '2_4  power grid'], ['2 x 2 mm die, 10.04% util', 'setup WNS 0.000 ns', '20 macros FIXED in DEF', 'power grid not built yet'], '2 of 4 steps'),
         ('3  Placement', 'RePlAce + OpenDP', 'todo', ['3_2  I/O pin placement', 'global placement', 'detailed placement'], ['target density =', 'std-cell util + 0.20', '(about 25%)'], 'Not started'),
         ('4  CTS', 'TritonCTS', 'todo', ['clock tree for clk_i', 'setup / hold repair'], ['must fix hold:', 'WNS -0.035 ns,', 'TNS -4.00 ns today'], 'Not started'),
         ('5  Routing', 'FastRoute + TritonRoute', 'todo', ['global routing', 'detailed routing', 'DRC clean-up'], ['watch macro pin access', '(201 pins per 64x64)'], 'Not started'),
         ('6  Finish', 'OpenSTA, KLayout', 'todo', ['parasitics, sign-off STA', 'GDSII export'], ['macro GDS missing:', 'boxes will be empty'], 'Not started')]
    w, g = 270, 20
    for i, (t, tool, role, steps, res, st) in enumerate(S):
        x = 40 + i * (w + g)
        f, s = ROLE[role]
        d.rect(x, 130, w, 480, f, s, 2.2, r=10, dash='6 5' if role == 'todo' else None)
        d.text(x + 16, 168, t, 20, True, anchor='start'); d.text(x + 16, 193, tool, 15, fill=SUB, anchor='start')
        d.rect(x + 16, 208, w - 32, 34, '#ffffff', s, 1.5, r=17)
        d.text(x + w / 2, 231, st, 15, True, fill=s if role != 'todo' else SUB)
        d.text(x + 16, 280, 'Steps', 14, True, fill=SUB, anchor='start')
        for j, q in enumerate(steps):
            mark = '[x] ' if i == 0 or (i == 1 and j < 2) else '[ ] ' if i == 1 else ''
            d.text(x + 16, 305 + j * 27, mark + q, 15, anchor='start')
        d.text(x + 16, 445, 'Result' if i < 2 else 'Expect', 14, True, fill=SUB, anchor='start')
        for j, q in enumerate(res):
            d.text(x + 16, 470 + j * 27, q, 15, anchor='start')
        if i < 5:
            d.arrow([(x + w, 390), (x + w + g, 390)], sw=2.4)
    d.text(800, 650, 'Each arrow hands over one .odb database and one .sdc file (figure 11).', 14, fill=SUB, anchor='start')
    d.box(40, 730, 540, 90, 'plain', 'Inputs', ['gate netlist (Synopsys DC, 2022), SDC 6.8 ns,', 'NanGate45 LEF/LIB, 2 fakeram LEF/LIB pairs, config_hier.mk'], 16, 14)
    d.arrow([(540, 730), (540, 690), (175, 690), (175, 610)], color=GREY)
    d.box(630, 730, 540, 90, 'plain', 'Manual step in this project', ['2_2: macros placed by hand in openroad -gui', 'instead of the automatic rtl_macro_placer'], 16, 14)
    d.arrow([(700, 730), (700, 690), (560, 690), (560, 610)], color=GREY)
    d.box(1220, 730, 540, 90, 'plain', 'Final outputs', ['GDSII, sign-off timing, power, area reports'], 16, 14)
    d.arrow([(1625, 610), (1625, 730)], color=GREY)
    return d


# ------------------------------------------------------------------ 11
@fig
def f11():
    d = Fig('11_file_handoff', 1700, 1010, 'Which file feeds which step',
            'The .odb database carries geometry and netlist forward and the .sdc carries timing; libraries and config are re-read along the way.',
            'stage logs 1_1, 1_2, 1_synth, 2_1 (read_* / write_* lines) and LEARNINGS.md Q4. Run time and peak memory from the logs.')
    rows = [('1_1  canonicalize', 'Yosys', '21.2 s, 1,265 MB', 'good', 'parse netlist, resolve hierarchy'),
            ('1_2  synthesis', 'Yosys + ABC', '91.5 s, 773 MB', 'good', 'map at -D 4000, keep 26 modules'),
            ('1_synth  link', 'OpenROAD', '15.0 s, 702 MB', 'good', 'link_design, drop 251 dead cells'),
            ('2_1  floorplan', 'OpenROAD', '40.9 s, 715 MB', 'good', 'die, 1,413 rows, 853 tie cells'),
            ('2_2  macro placement', 'OpenROAD GUI', 'manual', 'good', '20 place_macro commands'),
            ('2_3  tapcell', 'OpenROAD', 'up next', 'todo', 'well taps, end caps')]
    out = [['1_1_yosys_canonicalize.rtlil'], ['1_2_yosys.v', '1_2_yosys.sdc'], ['1_synth.odb', '1_synth.sdc'], ['2_1_floorplan.odb', '2_1_floorplan.sdc'], ['2_2_floorplan_macro.odb', '.tcl  and  .def'], ['2_3_floorplan_tapcell.odb']]
    inp = [['mempool_tile_wrap.v   (20.9 MB)', 'cells_clkgate.v'], ['3 Liberty files, adder/latch maps', 'mempool_tile_wrap.sdc'], ['NanGate45 tech + cell LEF', '2 fakeram LEF, 3 Liberty'], ['config_hier.mk: DIE_AREA, CORE_AREA', 'setRC.tcl, make_tracks.tcl, fastroute.tcl'], ['macro coordinates chosen by hand'], ['platform tapcell settings']]
    link = ['.rtlil', '.v + .sdc', '.odb + .sdc', '.odb + .sdc', '.odb  (+ 2_1 .sdc)']
    d.text(240, 140, 'Read from disk', 16, True, fill=SUB); d.text(800, 140, 'Step', 16, True, fill=SUB); d.text(1400, 140, 'Written', 16, True, fill=SUB)
    for i, (t, tool, rt, role, wh) in enumerate(rows):
        y = 160 + i * 133
        dash = '6 5' if role == 'todo' else None
        d.box(620, y, 360, 94, role, t, [tool + '   |   ' + rt, wh], 18, 14, dash=dash)
        d.box(40, y + 12, 400, 70, 'plain', None, inp[i], lsize=14.5)
        d.arrow([(440, y + 47), (620, y + 47)], color=GREY)
        d.box(1230, y + 12, 340, 70, 'reg', None, out[i], lsize=15, mono=True, dash=dash)
        d.arrow([(980, y + 47), (1230, y + 47)], 'writes', (1105, y + 38), color=ROLE['reg'][1])
        if i < 5:
            d.arrow([(1400, y + 82), (1400, y + 114), (800, y + 114), (800, y + 133)], color=INK, sw=2.2)
            d.text(1105, y + 109, link[i], 14, halo=True)
    return d


# ------------------------------------------------------------------ 12
BANK_X = [450, 590, 690, 830, 930, 1070, 1170, 1310]
ORI = ['MY', 'R0'] * 4
IC = [(160, 820.05), (160, 980.07), (280, 820.05), (280, 980.07)]


def die2000(d, ox, oy, k, labels=True):
    def Y(y):
        return oy + (2000 - y) * k
    d.rect(ox, oy, 2000 * k, 2000 * k, '#ffffff', INK, 2.2, r=0)
    d.rect(ox + 10.07 * k, Y(1989.4), 1979.8 * k, 1978.2 * k, '#fafafa', '#8a8a8a', 1, r=0, dash='6 4')
    d.rect(ox - 8, Y(1400), 8, 800 * k, VIOLET, VIOLET, 0, r=0)

    def mac(x, y, w, h, side, name):
        f, s = ROLE['mem'] if name.startswith('B') else ROLE['icache']
        d.rect(ox + x * k, Y(y + h), w * k, h * k, f, s, 1.4, r=0)
        pw = max(3, 8 * k)
        d.rect(ox + (x * k if side == 'R0' else (x + w) * k - pw), Y(y + h), pw, h * k, s, s, 0, r=0)
        if labels:
            d.text(ox + (x + w / 2) * k + (2 if side == 'R0' else -2), Y(y + h / 2) + 5, name, 12, True)
    for i in range(8):
        mac(BANK_X[i], 50.05, 60.61, 169.4, ORI[i], f'B{i}')
        mac(BANK_X[i], 1780.03, 60.61, 169.4, ORI[i], f'B{i + 8}')
    for i, (x, y) in enumerate(IC):
        mac(x, y, 56.05, 102.2, 'MY', f'I{i}')
    return Y


@fig
def f12():
    d = Fig('12_floorplan_to_scale', 1700, 1260, 'Current floorplan - 2000 x 2000 um, macros placed by hand',
            'Banks sit in two rows of mirrored pairs so pins face each other across 79.4 um channels; the I-cache slices sit by the pin edge.',
            'PD_REPORTS_AND_RESULTS/results/stage2_floorplan/2_2_floorplan_macro.def and .tcl; 2_1_floorplan.json. Drawn to scale, origin bottom-left.')
    k, ox, oy = .52, 90, 125
    Y = die2000(d, ox, oy, k)
    side = 206189 ** .5
    cx, cy = 1000, 1000
    d.rect(ox + (cx - side / 2) * k, Y(cy + side / 2), side * k, side * k, '#eef4fd', BLUE, 1.6, r=0, dash='6 4')
    for dy, t, b in [(-14, 'All 138,258 standard', True), (8, 'cells, packed solid', True), (30, '454 x 454 um', False), (52, '(for scale, not placed yet)', False)]:
        d.text(ox + cx * k, Y(cy) + dy, t, 15 if b else 14, b)
    yb = Y(219.45) - 8
    for xa, xb, t in [(510.61, 590, '79.4'), (650.61, 690, '39.4')]:
        a, b = ox + xa * k, ox + xb * k
        d.line([(a, yb), (a, yb - 14)], LINE, 1); d.line([(b, yb), (b, yb - 14)], LINE, 1); d.line([(a, yb - 7), (b, yb - 7)], LINE, 1.2)
        d.text((a + b) / 2, yb - 22, t, 14, True)
    x = ox + 1560 * k
    for yy in (219.45, 1780.03):
        d.line([(ox + 1370.61 * k + 6, Y(yy)), (x + 12, Y(yy))], '#8a8a8a', 1)
    d.arrow([(x, Y(219.45)), (x, Y(1780.03))], both=True, sw=1.4)
    d.text(x + 12, Y(1250), '1,560.6 um', 15, True, anchor='start'); d.text(x + 12, Y(1250) + 20, 'between rows', 14, anchor='start')
    d.text(ox - 26, Y(1000), 'pin zone for 1,272 pins, y = 600 to 1400', 14, True, fill=VIOLET, rot=-90)
    for v in (0, 500, 1000, 1500, 2000):
        d.text(ox + v * k, oy + 2000 * k + 22, f'{v}' + (' um' if v == 2000 else ''), 13, fill=SUB)
    x, y = 1180, 150
    d.text(x, y, 'Legend', 16, True, anchor='start'); y += 30
    for role, t in [('mem', 'TCDM bank, 256x32 (B0-B15)'), ('icache', 'I-cache slice, 64x64 (I0-I3)')]:
        f, s = ROLE[role]
        d.rect(x, y - 14, 26, 18, f, s, 1.5, r=0); d.rect(x + 20, y - 14, 6, 18, s, s, 0, r=0)
        d.text(x + 38, y, t, 15, anchor='start'); y += 28
    d.text(x + 38, y, 'dark edge = signal pins', 15, anchor='start'); y += 28
    d.rect(x, y - 14, 10, 18, VIOLET, VIOLET, 0, r=0); d.text(x + 38, y, 'allowed I/O pin zone', 15, anchor='start'); y += 28
    d.rect(x, y - 14, 26, 18, '#fafafa', '#8a8a8a', 1, r=0, dash='4 3'); d.text(x + 38, y, 'core area', 15, anchor='start')
    y = d.note(x, y + 60, ['**Numbers', 'Die 4.0 mm2; core 3,916,440 um2', '1,413 rows x 10,420 sites', 'Macros 187,191 um2 (4.8% of core)', 'Std cells 206,189 um2 (5.5% of free core)', 'Total utilisation 10.04%'], 15)
    y = d.note(x, y + 35, ['**Placement', 'B0-B7 at y = 50.05, B8-B15 at y = 1780.03', 'x = 450, 590, 690, 830, 930, 1070, 1170, 1310', 'alternating MY, R0', 'I0-I3 at x = 160 or 280, y = 820.05 or 980.07', 'all four I-cache slices MY', 'All 20 macros are FIXED in the DEF'], 15)
    d.note(x, y + 35, ['**What to watch', 'The two bank rows are 1.56 mm apart, so the', 'local crossbars must reach across most of the die.', 'I0 and I1 pins face the backs of I2 and I3', 'across a 64 um gap (201 pins per slice).'], 15)
    return d


# ------------------------------------------------------------------ 13
REF = {'I0': (101.59, 91.94, 'FN'), 'I1': (106.34, 210.94, 'FN'), 'I2': (18.56, 66.74, 'FN'), 'I3': (18.56, 187.14, 'FN'),
       'B15': (157.26, 359.34, 'FN'), 'B14': (17.42, 700.74, 'S'), 'B13': (93.42, 700.74, 'S'), 'B12': (36.23, 510.54, 'FN'), 'B11': (170.18, 700.74, 'S'),
       'B10': (249.03, 700.74, 'S'), 'B9': (351.56, 699.34, 'FS'), 'B8': (431.36, 699.34, 'FS'), 'B7': (759.49, 514.54, 'FS'), 'B6': (571.77, 513.14, 'FS'),
       'B5': (648.15, 513.14, 'FS'), 'B4': (669.81, 699.34, 'FS'), 'B3': (516.67, 699.34, 'FS'), 'B2': (593.24, 699.34, 'FS'), 'B1': (821.81, 699.34, 'FS'), 'B0': (746.19, 699.34, 'FS')}


@fig
def f13():
    d = Fig('13_floorplan_options', 1800, 1030, 'Three floorplans in the project, at one scale',
            'The same cells and macros fill 49% of the reference die, 39% of the compact die, and 10% of the die in use now.',
            'DESIGN_SOURCE/def/mempool_tile_wrap_fp_placed_macros.def; ORFS_NANGATE45/config.mk, config_hier.mk. Fill = 392,938 um2 / die area.')
    k, base, ox, s = .4, 940, 60, 900.05
    d.rect(ox, base - s * k, s * k, s * k, '#ffffff', INK, 2.2, r=0)
    d.rect(ox - 8, base - 549.85 * k, 8, (549.85 - 350.07) * k, VIOLET, VIOLET, 0, r=0)
    for n, (x, y, o) in REF.items():
        w, h = (56.05, 102.2) if n[0] == 'I' else (60.61, 169.4)
        f, st = ROLE['icache' if n[0] == 'I' else 'mem']
        d.rect(ox + x * k, base - (y + h) * k, w * k, h * k, f, st, 1.2, r=0)
        d.rect(ox + ((x + w) * k - 4 if o in ('FN', 'S') else x * k), base - (y + h) * k, 4, h * k, st, st, 0, r=0)
        d.text(ox + (x + w / 2) * k, base - (y + h / 2) * k + 4, n, 10, True, check=False)
    ox2 = 500
    d.rect(ox2, base - 400, 400, 400, '#ffffff', INK, 2.2, r=0)
    d.rect(ox2 + 10.07 * k, base - 990 * k, 979.93 * k, 980.06 * k, '#fafafa', '#8a8a8a', 1, r=0, dash='5 4')
    d.rect(ox2 - 8, base - 800 * k, 8, 500 * k, VIOLET, VIOLET, 0, r=0)
    d.text(ox2 + 200, base - 205, 'macros not placed', 15, fill=SUB); d.text(ox2 + 200, base - 183, 'in this project', 15, fill=SUB)
    die2000(d, 960, base - 800, k, False)
    for x, y, t, l in [(60, 360, 'TILOS reference DEF', ['900.03 x 900.06 um', '48.5% of die filled', 'pins: left, y = 350-550, metal3', 'macro placement supplied']),
                       (500, 320, 'config.mk  (compact)', ['1000 x 1000 um', '39.3% of die filled', 'pins: left, y = 300-800', 'halo 10 um, channel 20 um'])]:
        d.text(x, y, t, 18, True, anchor='start')
        for i, q in enumerate(l):
            d.text(x, y + 27 + i * 23, q, 15, anchor='start')
    d.text(960, 124, 'config_hier.mk - IN USE.  2000 x 2000 um, 9.8% of die filled, pins y = 600-1400, halo 5, channel 10', 15, True, anchor='start')
    d.text(60, 160, 'The choice for the final layout is still open', 19, True, anchor='start')
    d.note(60, 192, ['Large die: room everywhere, but long wires and unrealistic area. Small die: short wires and', 'realistic density, but tight macro channels. Moving to 1000 x 1000 um needs new macro', 'coordinates; the current ones do not fit.'], 15)
    d.legend(60, 985, [('mem', 'TCDM bank'), ('icache', 'I-cache slice')])
    d.rect(330, 972, 10, 16, VIOLET, VIOLET, 0, r=0)
    d.text(350, 985, 'pin zone (dark macro edge = signal pins)', 14, anchor='start')
    return d


# ------------------------------------------------------------------ 14
@fig
def f14():
    d = Fig('14_clock_and_io_timing', 1700, 1010, 'Clock and I/O timing contract (SDC)',
            'At 6.8 ns the tile gets almost the whole cycle, because the active SDC charges nothing for the neighbours; the original SDC gave them 65-85% of it.',
            'results/stage1_synthesis/1_synth.sdc (active) and DESIGN_SOURCE/constraints/mempool_tile_wrap.sdc (original, same 6.8 ns period).')
    k = 170

    def X(t):
        return 420 + t * k
    d.text(40, 165, 'clk_i   (real clock)', 16, True, anchor='start'); d.text(40, 187, '6.8 ns, 147 MHz', 14, fill=SUB, anchor='start')
    d.text(40, 250, 'vclk_i   (virtual clock)', 16, True, anchor='start'); d.text(40, 272, 'no pin; models outside logic', 14, fill=SUB, anchor='start')
    for t in (0, 3.4, 6.8):
        d.line([(X(t), 132), (X(t), 820)], HAIR, 1.2)
        d.text(X(t), 124, f'{t:g} ns', 14, fill=SUB)
    d.line([(X(-.25), 200), (X(0), 200), (X(0), 145), (X(3.4), 145), (X(3.4), 200), (X(6.8), 200), (X(6.8), 145), (X(7.05), 145)], BLUE, 2.6)
    d.line([(X(-.25), 285), (X(0), 285), (X(0), 235), (X(3.4), 235), (X(3.4), 285), (X(6.8), 285), (X(6.8), 235), (X(7.05), 235)], GREY, 2.2, '7 4')

    def bar(y, label, sub, parts):
        d.text(40, y + 18, label, 15, True, anchor='start'); d.text(40, y + 38, sub, 13.5, fill=SUB, anchor='start')
        for a, b, role, t in parts:
            f, s = ROLE[role]
            d.rect(X(a), y, (b - a) * k, 42, f, s, 1.5, r=3)
            if t:
                d.text((X(a) + X(b)) / 2, y + 27, t, 14.5, True)
    d.text(40, 345, 'Active SDC (used in this run)', 18, True, anchor='start', fill=GREEN)
    bar(365, 'Register to register', 'clk_i to clk_i', [(0, 6.72, 'good', 'tile logic 6.72 ns'), (6.72, 6.8, 'bad', '')])
    bar(435, 'rst_ni', 'input delay 1.2 ns on vclk_i', [(0, 1.2, 'axi', 'outside 1.2 ns'), (1.2, 6.72, 'good', 'tile logic 5.52 ns'), (6.72, 6.8, 'bad', '')])
    bar(505, 'TCDM, AXI, other I/O', 'input and output delay 0', [(0, 6.72, 'good', 'tile logic 6.72 ns'), (6.72, 6.8, 'bad', '')])
    d.text(40, 610, 'Original MemPool SDC', 18, True, anchor='start', fill=RED)
    bar(630, 'TCDM payload in', 'master resp., slave req.: 0.65 T', [(0, 4.42, 'axi', 'outside 4.42 ns'), (4.42, 6.72, 'good', 'tile logic 2.30 ns'), (6.72, 6.8, 'bad', '')])
    bar(700, 'TCDM out', 'all TCDM outputs: 0.85 T', [(0, .94, 'good', 'tile 0.94 ns'), (.94, 1.02, 'bad', ''), (1.02, 6.8, 'axi', 'outside 5.78 ns')])
    bar(770, 'TCDM ready in', 'ready wires: 0.85 T', [(0, 5.78, 'axi', 'outside 5.78 ns'), (5.78, 6.72, 'good', 'tile 0.94 ns'), (6.72, 6.8, 'bad', '')])
    d.legend(40, 865, [('good', 'time for logic inside the tile'), ('axi', 'time spent outside the tile'), ('bad', 'clock uncertainty 0.08 ns')])
    d.note(40, 912, ['Also set: clock latency 0.07 ns (pre-CTS), clock transition max 0.04 ns, max fan-out 16, scan_enable_i = 0, false path from tile_id_i.',
                     'Consequence: the 0.000 ns setup WNS says nothing yet about tile-to-tile timing; restore the 0.65 T / 0.85 T budgets before multi-tile assembly.'], 15)
    return d


# ------------------------------------------------------------------ 15
@fig
def f15():
    d = Fig('15_clock_target_debug', 1700, 840, 'Why the clock moved from 4.0 ns to 6.8 ns',
            'At 4.0 ns the resizer alternated between two states and never finished; at the original 6.8 ns target it had nothing to repair.',
            'HIT_AND_TRIALS_DEBUG_LOG.md entry 11; reports/stage2_floorplan/2_1_floorplan.log and .json.')
    d.group(40, 120, 1010, 600, 'bad', 'Trial 1 - 4.0 ns (250 MHz)', 18, op='0.25', pad=32)
    d.box(80, 180, 270, 100, 'plain', '2_1_floorplan starts', ['5,186 violating endpoints', 'WNS -0.333 ns'], 17, 15)
    d.box(440, 180, 270, 100, 'plain', 'repair_timing', ['sizes up gates, swaps pins'], 17, 15)
    d.arrow([(350, 230), (440, 230)])
    d.box(150, 400, 330, 110, 'warn', '764 gates resized', ['WNS -0.193 ns', 'best state it can reach'], 18, 15)
    d.box(660, 400, 330, 110, 'bad', '812 gates resized', ['WNS -0.201 ns', 'worse than before'], 18, 15)
    d.arrow([(575, 280), (575, 340), (315, 340), (315, 400)])
    d.arrow([(480, 430), (660, 430)], '50 more steps', (570, 420), color=RED); d.arrow([(660, 480), (480, 480)], 'roll back', (570, 503), color=RED)
    d.note(80, 580, ['Passed 1,300 to 2,000+ iterations; each lap only added a pin swap (51, 52, 53 ...).',
                     'Worst path ended at i_snitch.pc_q_reg_18_/D.',
                     'Delay floor = 4.000 + 0.193 = 4.193 ns, so a 4.0 ns clock could not be met.',
                     'Stopped by hand (Ctrl+C).'], 16)
    d.group(1110, 120, 550, 600, 'good', 'Trial 2 - 6.8 ns (147 MHz)', 18, op='0.35', pad=32)
    d.box(1150, 180, 470, 100, 'plain', 'Period relaxed in SDCs and configs on the VM', ['6.8 ns is the original MemPool target', 'Stage 1 outputs kept, no re-synthesis'], 17, 15)
    d.arrow([(1385, 280), (1385, 340)])
    d.box(1150, 340, 470, 100, 'plain', 'repair_timing, 2.40 s', ['"No setup violations found"'], 17, 15)
    d.arrow([(1385, 440), (1385, 500)])
    d.box(1150, 500, 470, 180, 'good', '2_1_floorplan.odb written', ['setup WNS 0.000 ns, TNS 0.000 ns', 'hold WNS -0.035 ns (expected before CTS)', '40.85 s, 715 MB, 0 errors', '138,278 instances, 10.04% utilisation'], 18, 15)
    d.arrow([(1050, 300), (1110, 300)], sw=3, color=GREEN)
    d.note(40, 752, ['Open point: the floorplan report also lists Fmax 320 MHz (3.12 ns), which disagrees with the 4.193 ns floor seen in trial 1.',
                     'Do not quote 320 MHz as achievable until the two sets of paths are compared.'], 15)
    return d


# ------------------------------------------------------------------ 16
@fig
def f16():
    d = Fig('16_tool_environment', 1700, 860, 'Where the tools run and what survives a restart',
            'The flow runs three layers deep; only the ORFS folder and the Windows share persist, so tool links must be rebuilt in every new container.',
            'PROGRESS_TRACKER.md sections 1 and 2; HIT_AND_TRIALS_DEBUG_LOG.md entries 3-5, 7, 12.')
    d.group(40, 115, 1620, 640, 'plain', 'Windows 11 host', 18, op='0', pad=32)
    d.box(80, 215, 360, 130, 'good', 'Project folder', ['MemPool_Tile_Project', 'reports, logs, configs', 'PERSISTS'], 18, 15)
    d.box(80, 480, 360, 110, 'axi', 'GitHub  Mempool_PD', ['git add / commit / push run by hand', 'from PowerShell'], 17, 15)
    d.arrow([(260, 345), (260, 480)], 'git push / pull', (272, 418), 'start', both=True)
    d.group(560, 150, 1070, 580, 'core', 'VirtualBox - Ubuntu VM   (5.1 GB RAM + 8 GB swap = 13.1 GB)', 17, op='0.25', pad=30)
    d.box(600, 215, 300, 130, 'good', '/media/sf_MemPool_...', ['vboxsf share', 'Auto-mount + Make Permanent', 'PERSISTS'], 17, 14)
    d.arrow([(440, 280), (600, 280)], 'shared folder', (500, 268), both=True)
    d.box(600, 480, 300, 130, 'good', '~/ORFS/flow', ['designs, results, logs, objects', 'PERSISTS'], 18, 15)
    d.arrow([(750, 345), (750, 480)], ['cp, run from the', 'Ubuntu host shell'], (762, 408), 'start', both=True)
    d.group(1010, 200, 590, 505, 'net', 'Docker container   openroad/orfs:latest', 17, op='0.3', pad=34)
    d.box(1050, 265, 250, 90, 'net', 'OpenROAD 26Q2', ['/usr/local/bin/openroad'], 17, 14); d.box(1320, 265, 250, 90, 'net', 'Yosys 0.64', ['/usr/local/bin/yosys'], 17, 14)
    d.box(1050, 395, 520, 90, 'bad', '/ORFS/tools/install/*  links', ['RESET in every new container: run  make fix_tools'], 17, 15)
    d.arrow([(1175, 395), (1175, 355)], 'points to', (1185, 380), 'start'); d.arrow([(1445, 395), (1445, 355)], 'points to', (1455, 380), 'start')
    d.box(1050, 520, 250, 90, 'good', '/ORFS', ['volume mount, PERSISTS'], 18, 15)
    d.arrow([(900, 565), (1050, 565)], 'mounted as', (955, 555), both=True)
    d.box(1320, 520, 250, 90, 'plain', 'GUI', ['X11 forward to the VM desktop'], 17, 13.5)
    d.text(1050, 655, 'Inside the container "~" is /root and /media/sf_* does not exist,', 14.5, anchor='start')
    d.text(1050, 678, 'so copy files to Windows from the VM shell, never from Docker.', 14.5, anchor='start')
    d.text(600, 655, 'make gui_container starts the', 14.5, anchor='start'); d.text(600, 678, 'container; make fix_tools repairs it', 14.5, anchor='start')
    d.legend(40, 795, [('good', 'persists'), ('bad', 'lost on restart'), ('net', 'tool inside the image')])
    return d


# ------------------------------------------------------------------ 17/18 charts
def hbars(d, x, y, rows, full, width, fmt, color='#257de0', lab=250, rh=40):
    for i, (n, v) in enumerate(rows):
        yy = y + i * rh
        d.text(x + lab - 12, yy + 20, n, 15, anchor='end')
        w = width * v / full
        b = max(w - 4, 0)
        d.raw(f'<path d="M{x + lab} {yy + 4} h{b:.1f} a4 4 0 0 1 4 4 v14 a4 4 0 0 1 -4 4 h-{b:.1f} z" fill="{color}"/>')
        d.text(x + lab + w + 8, yy + 20, fmt(v), 15, anchor='start')
    d.line([(x + lab, y - 2), (x + lab, y + len(rows) * rh)], '#8a8a8a', 1.2)


@fig
def f17():
    d = Fig('17_area_and_cells', 1700, 760, 'Where the area and the cells go',
            'Twenty SRAM macros take almost half of the silicon; the local request crossbar alone uses more standard cells than the 16 bank adapters.',
            'reports/stage1_synthesis/1_synth.json (area); ' + NET + ' (cell counts before Yosys re-mapping, total 137,327).')
    d.text(60, 150, 'Cell area after synthesis, um2  (total 392,938)', 18, True, anchor='start')
    hbars(d, 40, 175, [('Standard cells', 205747), ('TCDM bank macros (16)', 164277), ('I-cache macros (4)', 22913)], 205747, 400, lambda v: f'{v:,}  ({100 * v / 392938:.1f}%)')
    d.text(60, 350, 'Sequential cells in the netlist  (total 17,989)', 18, True, anchor='start')
    hbars(d, 40, 375, [('Flip-flops: cores', 6048), ('Flip-flops: rest of tile', 12339 - 6048 - 1751), ('Flip-flops: I-cache', 1751), ('Latches: L0 caches', 4112), ('Latches: L1 tags', 1538)], 6048, 400, lambda v: f'{v:,}')
    d.text(60, 615, 'The 18,278 flip-flop benchmark figure is not reproduced by any count here', 14, fill=SUB, anchor='start')
    d.text(60, 637, '(12,339 flip-flops; 17,989 with latches).', 14, fill=SUB, anchor='start')
    d.text(900, 150, 'Standard cells by block', 18, True, anchor='start')
    hbars(d, 900, 175, [('Cores (4)', 55040), ('Instruction cache', 27557), ('Local request xbar', 16750), ('TCDM adapters (16)', 13306), ('Local response xbar', 10045), ('SoC / AXI path', 5655), ('Remote crossbars (2)', 3408), ('Port registers (16)', 3060), ('Shims + scramblers (4)', 2484)], 55040, 400, lambda v: f'{v:,}  ({100 * v / 137327:.1f}%)', lab=200)
    d.text(900, 570, '22 loose glue cells not shown.', 14, fill=SUB, anchor='start')
    return d


@fig
def f18():
    d = Fig('18_run_metrics', 1700, 700, 'Power, timing, run time and memory so far',
            'Internal power dominates the early estimate; every step so far finished in under two minutes and under 1.3 GB.',
            '2_1_floorplan.json (wire-load model, pre-placement); elapsed and peak memory lines of the stage logs.')
    d.text(60, 150, 'Estimated power at 6.8 ns, mW  (total 77.94)', 18, True, anchor='start')
    hbars(d, 40, 175, [('Internal', 49.98), ('Leakage', 14.77), ('Switching', 13.19)], 49.98, 400, lambda v: f'{v:.2f}  ({v / .7794:.0f}%)', lab=150)
    d.text(60, 325, 'Estimate only: no placement, no real wires, macro leakage modelled as zero.', 14, fill=SUB, anchor='start')
    st = ['1_1 canonicalize', '1_2 synthesis', '1_synth link', '2_1 floorplan']
    d.text(900, 150, 'Run time, seconds', 18, True, anchor='start')
    hbars(d, 900, 175, list(zip(st, [21.21, 91.53, 14.97, 40.85])), 91.53, 400, lambda v: f'{v:.1f} s', lab=200)
    d.text(900, 395, 'Peak memory, MB', 18, True, anchor='start')
    hbars(d, 900, 420, list(zip(st, [1265, 773, 702, 715])), 1265, 400, lambda v: f'{v:,} MB', lab=200)
    d.text(900, 610, 'VM has 5.1 GB RAM + 8 GB swap.', 14, fill=SUB, anchor='start')
    d.text(60, 395, 'State after 2_1 floorplan', 18, True, anchor='start')
    for i, (a, b, c, role) in enumerate([('Setup WNS / TNS', '0.000 / 0.000 ns', 'met', 'good'), ('Hold WNS / TNS', '-0.035 / -4.000 ns', 'repair after CTS', 'warn'), ('Errors / warnings', '0 / 2', 'no errors', 'good')]):
        y = 415 + i * 62
        d.box(60, y, 640, 50, role, None, ())
        d.text(80, y + 31, a, 16, True, anchor='start'); d.text(330, y + 31, b, 16, anchor='start'); d.text(680, y + 31, c, 15, anchor='end')
    return d


# ------------------------------------------------------------------ 19
@fig
def f19():
    d = Fig('19_debug_timeline', 1700, 900, 'Problems hit and how each was solved',
            'The first night went on the machine and tools; the design-flow problems all came on 26 November.',
            'PD_REPORTS_AND_RESULTS/HIT_AND_TRIALS_DEBUG_LOG.md (number = log entry).')
    cols = [('22 Nov 2026', 'VM, Docker, synthesis', [(1, 'apt mirror hang, IPv6', 'force IPv4, change mirror and DNS'), (2, 'wrong setup script', 'use make gui_container + fix_tools'), (3, 'only 5.1 GB RAM', 'add 8 GB swap file'), (4, 'nested share path', 'sudo cp from nested path, chown'), (5, 'Yosys not found, error 127', 'symlink to /usr/local/bin'), (6, 'black GUI canvas', 'expected: no die before floorplan'), (7, 'log copy fails in Docker', 'copy from the VM shell instead')]),
            ('23 Nov 2026', 'Repository', [(8, 'git index.lock denied', 'run git by hand in PowerShell')]),
            ('26 Nov 2026', 'Floorplan', [(9, 'no rule for 2_2_floorplan_io', 'ORFS 26Q2 renamed the steps'), (10, 'two floorplan methods set', 'comment out FLOORPLAN_DEF'), (11, 'resizer loops at 4.0 ns', 'relax clock to 6.8 ns'), (12, 'share gone after reboot', 'tick Make Permanent'), (13, 'macro placer overrides manual', 'save 2_2 .odb from the GUI')])]
    for (dt, t, items), x in zip(cols, [40, 600, 1160]):
        d.text(x, 150, dt, 20, True, anchor='start'); d.text(x, 175, t, 15, fill=SUB, anchor='start')
        d.line([(x, 188), (x + 500, 188)], INK, 2)
        for i, (n, p, fx) in enumerate(items):
            y = 205 + i * 90
            d.rect(x, y, 500, 76, '#ffffff', '#8a8a8a', 1.4, r=8)
            c = ROLE['net'] if n in (9, 10, 11, 13) else ROLE['axi']
            d.rect(x + 12, y + 18, 40, 40, c[0], c[1], 1.8, r=20); d.text(x + 32, y + 44, str(n), 16, True)
            d.text(x + 66, y + 31, p, 16, True, anchor='start'); d.text(x + 66, y + 57, fx, 15, anchor='start', fill='#333333')
    d.legend(600, 800, [('net', 'design-flow problem'), ('axi', 'machine, tool or repository problem')])
    return d


# ------------------------------------------------------------------ run
def main():
    flt = sys.argv[1] if len(sys.argv) > 1 else ''
    measure()
    for sub in ('svg', 'png'):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    br = next((p for p in (r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe') if os.path.exists(p)), None)
    for fn in FIGS:
        d = fn()
        if flt not in d.name:
            continue
        with open(os.path.join(OUT, 'svg', d.name + '.svg'), 'w', encoding='utf-8') as f:
            f.write(d.svg())
        for w in d.lint():
            print(d.name, '|', w)
        if br:
            q = os.path.join(OUT, 'png', d.name + '.png')
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
                h = os.path.join(tmp, 'p.html')
                with open(h, 'w', encoding='utf-8') as f:
                    f.write('<!doctype html><meta charset="utf-8"><body style="margin:0;overflow:hidden">' + d.svg())
                subprocess.run([br, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2', f'--user-data-dir={tmp}\\prof',
                                f'--window-size={d.w},{d.h}', f'--screenshot={q}', 'file:///' + h.replace('\\', '/')], capture_output=True, timeout=90)
            if not os.path.exists(q):
                print('no png for', d.name)
    print('done')


if __name__ == '__main__':
    main()
