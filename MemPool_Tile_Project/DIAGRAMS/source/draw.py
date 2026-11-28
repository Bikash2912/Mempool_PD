"""Small SVG drawing helper used by make_diagrams.py (standard library + Pillow for text measuring)."""
from html import escape
from PIL import ImageFont

INK, SUB, LINE, HAIR = '#191919', '#555555', '#3d3d3d', '#d9d9d9'
# role -> (fill, stroke).  The same role keeps the same colour in every figure.
ROLE = {
    'core':   ('#e4eefc', '#2370cd'),
    'icache': ('#fdeade', '#c9571a'),
    'net':    ('#ece8fb', '#5a3dcf'),
    'mem':    ('#dbf4ee', '#00806a'),
    'axi':    ('#eeeeee', '#5c5c5c'),
    'reg':    ('#fff3d1', '#9a6b00'),
    'plain':  ('#ffffff', '#5c5c5c'),
    'good':   ('#e2f5e5', '#17802a'),
    'warn':   ('#fff1d6', '#a66a00'),
    'bad':    ('#fde4e4', '#c22f30'),
    'todo':   ('#f6f6f6', '#9a9a9a'),
}
FONT = "'Segoe UI', Arial, Helvetica, sans-serif"
MONO = "Consolas, 'Courier New', monospace"
_fc = {}


def tw(s, size, bold=False, mono=False):
    f = ('consolab.ttf' if bold else 'consola.ttf') if mono else ('segoeuib.ttf' if bold else 'segoeui.ttf')
    k = (f, 100)
    if k not in _fc:
        try:
            _fc[k] = ImageFont.truetype(f, 100)
        except OSError:
            _fc[k] = ImageFont.load_default()
    return _fc[k].getlength(s) * size / 100


class Fig:
    def __init__(self, name, w, h, title, sub, source):
        self.name, self.w, self.h, self.title, self.sub = name, w, h, title, sub
        self.o, self.texts, self.warn, self.colors = [], [], [], set()
        self.text(40, 48, title, 28, True, anchor='start')
        y = 78
        for s in (sub if isinstance(sub, list) else [sub]):
            self.text(40, y, s, 16, fill=SUB, anchor='start')
            y += 23
        self.text(40, h - 20, 'Source: ' + source, 13, fill=SUB, anchor='start')

    # ---- primitives
    def text(self, x, y, s, size=15, bold=False, fill=INK, anchor='middle', mono=False, halo=False, rot=None, check=True):
        w = tw(s, size, bold, mono)
        x0 = x - (w / 2 if anchor == 'middle' else w if anchor == 'end' else 0)
        if rot is None and check:
            self.texts.append((x0, y - size * .78, x0 + w, y + size * .22, s))
        st = f'font-family="{MONO if mono else FONT}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"'
        if bold:
            st += ' font-weight="700"'
        if halo:
            st += ' stroke="#ffffff" stroke-width="6" stroke-linejoin="round" paint-order="stroke"'
        if rot is not None:
            st += f' transform="rotate({rot} {x} {y})"'
        self.o.append(f'<text x="{x:.1f}" y="{y:.1f}" {st}>{escape(s)}</text>')

    def rect(self, x, y, w, h, fill='none', stroke=LINE, sw=1.5, r=6, dash=None, op=None):
        self.o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}" stroke="{stroke}" '
                      f'stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + (f' fill-opacity="{op}"' if op else '') + '/>')

    def line(self, pts, color=LINE, sw=1.5, dash=None):
        d = ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts)
        self.o.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')

    def raw(self, s):
        self.o.append(s)

    # ---- composites
    def box(self, x, y, w, h, role, title, lines=(), size=16, lsize=14, mono=False, dash=None, align='middle', sw=1.8, tmono=False):
        f, s = ROLE[role]
        self.rect(x, y, w, h, f, s, sw, dash=dash)
        lines = list(lines)
        titles = title if isinstance(title, list) else ([title] if title else [])
        th = len(titles) * size * 1.25 + len(lines) * lsize * 1.4
        cy = y + (h - th) / 2
        tx = x + w / 2 if align == 'middle' else x + 14
        for t in titles:
            cy += size * 1.25
            self.text(tx, cy - size * .28, t, size, True, anchor=align, mono=tmono)
            self._fit(t, size, True, tmono, w, x, y)
        for t in lines:
            cy += lsize * 1.4
            self.text(tx, cy - lsize * .38, t, lsize, fill='#333333', anchor=align, mono=mono)
            self._fit(t, lsize, False, mono, w, x, y)
        if th > h:
            self.warn.append(f'box too short ({th:.0f}>{h}): {title}')

    def _fit(self, t, size, b, m, w, x, y):
        if tw(t, size, b, m) > w - 10:
            self.warn.append(f'text wider than box ({tw(t, size, b, m):.0f}>{w - 10}): {t}')

    def group(self, x, y, w, h, role, label, size=16, dash=None, op='0.35', pad=24):
        f, s = ROLE[role]
        self.rect(x, y, w, h, f, s, 1.6, r=10, dash=dash, op=op)
        if label:
            self.text(x + 14, y + pad, label, size, True, fill=s, anchor='start')

    def arrow(self, pts, label=None, at=None, anchor='middle', color=LINE, dash=None, both=False, sw=2, size=14, bold=False):
        self.colors.add(color)
        c = color.lstrip('#')
        d = 'M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts)
        self.o.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" marker-end="url(#a{c})"' +
                      (f' marker-start="url(#a{c})"' if both else '') + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
        if label:
            for i, t in enumerate(label if isinstance(label, list) else [label]):
                self.text(at[0], at[1] + i * size * 1.3, t, size, bold, fill=INK, anchor=anchor, halo=True)

    def legend(self, x, y, items, gap=26, size=14):
        for role, t in items:
            f, s = ROLE[role]
            self.rect(x, y - 13, 20, 16, f, s, 1.6, r=3)
            self.text(x + 30, y, t, size, anchor='start')
            x += 30 + tw(t, size) + gap

    def note(self, x, y, lines, size=15, gap=1.5, bullet=False):
        for t in lines:
            if t.startswith('**'):
                self.text(x, y, t[2:], size + 1, True, anchor='start')
            else:
                self.text(x, y, t, size, anchor='start')
            y += size * gap
        return y

    # ---- output
    def lint(self):
        for i, a in enumerate(self.texts):
            if a[0] < 4 or a[2] > self.w - 4 or a[1] < 2 or a[3] > self.h - 2:
                self.warn.append(f'off canvas: {a[4]}')
            for b in self.texts[i + 1:]:
                if a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1:
                    self.warn.append(f'text overlap: "{a[4]}" / "{b[4]}"')
        return self.warn

    def svg(self):
        m = ''.join(f'<marker id="a{c.lstrip("#")}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="11" markerHeight="11" '
                    f'markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{c}"/></marker>'
                    for c in sorted(self.colors))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" '
                f'aria-label="{escape(self.title)}"><title>{escape(self.title)}</title><defs>{m}</defs>'
                f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>' + '\n'.join(self.o) + '</svg>')
