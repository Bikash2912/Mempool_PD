# KLayout Built-in Python (pya) Macro for 3D / 2.5D Visualization
# Run inside KLayout: Macro Development -> Python tab (NOT d25!) with 6_final.gds open.

import pya

# ---------------------------------------------------------------------------
# 1. Choose your view window (microns):
#    - 100x100 All-22-layer SRAM+Core (fast & smooth):
CLIP_BOX = pya.DBox(200.0, 140.0, 300.0, 240.0)
#    - Full chip (heavy when all 22 layers are enabled):
# CLIP_BOX = pya.DBox(0.0, 0.0, 1000.0, 1000.0)

# Layer stack: (layer, datatype, zstart_um, thickness_um, name, rgb_hex)
STACK = [
    (1,  0, 0.00, 0.12, "Active",       0x2e8b57),
    (9,  0, 0.12, 0.08, "Poly",         0xff4500),
    (10, 0, 0.20, 0.12, "Contact",      0xcccccc),
    (11, 0, 0.32, 0.13, "metal1",       0x3366ff),
    (12, 0, 0.45, 0.12, "via1",         0xaabbff),
    (13, 0, 0.57, 0.14, "metal2",       0xff3333),
    (14, 0, 0.71, 0.13, "via2",         0xff9999),
    (15, 0, 0.84, 0.14, "metal3",       0x33cc33),
    (16, 0, 0.98, 0.15, "via3",         0x99ff99),

    (17, 0, 1.13, 0.28, "metal4",       0xcccc00),
    (18, 0, 1.41, 0.20, "via4",         0xffff88),
    (19, 0, 1.61, 0.28, "metal5",       0xff33aa),
    (20, 0, 1.89, 0.20, "via5",         0xff99dd),
    (21, 0, 2.09, 0.28, "metal6",       0x00cccc),
    (22, 0, 2.37, 0.25, "via6",         0x88ffff),
    (23, 0, 2.62, 0.60, "metal7 (PDN)", 0xff88cc),
    (24, 0, 3.22, 0.40, "via7",         0xffccdd),
    (25, 0, 3.62, 0.60, "metal8",       0x9966ff),
    (26, 0, 4.22, 0.45, "via8",         0xccaaee),
    (27, 0, 4.67, 1.00, "metal9",       0xbbaa44),
    (28, 0, 5.67, 0.60, "via9",         0xeeeeaa),
    (29, 0, 6.27, 1.00, "metal10",      0xff55ff),
]

lv = pya.LayoutView.current()
cv = pya.CellView.active()
if not lv or not cv or not cv.is_valid():
    raise RuntimeError("Please open 6_final.gds in KLayout first.")

cell = cv.cell
layout = cv.layout()
dbu = layout.dbu

d25 = lv.open_d25_view()
if not d25:
    raise RuntimeError("Could not open KLayout 2.5D View.")

d25.clear()
d25.begin("MemPool Tile 3D (pya)")

for layer_num, dt, zstart, thickness, name, color in STACK:
    if layout.find_layer(layer_num, dt) < 0:
        continue
    idx = layout.layer(layer_num, dt)
    reg = pya.Region(cell.begin_shapes_rec_touching(idx, CLIP_BOX))
    if not reg.is_empty():
        d25.open_display(color, color, pya.LayerInfo(layer_num, dt), name)
        d25.entry(reg, dbu, zstart, zstart + thickness)
        d25.close_display()

d25.finish()
print("Done! Loaded layers into 2.5D View.")
