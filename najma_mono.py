"""Najma 212 Mono: every glyph of Najma 212 fitted to one cell width.

Wide glyphs are condensed and then thickened sideways, so stems keep their weight; i l I r get
foot strokes so they fill the cell. Needs Najma212-Variable.ttf; writes Najma212Mono-*.ttf.
usage: python najma_mono.py path/to/Najma212-Variable.ttf
"""
import math, os, sys, unicodedata
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from shapely import affinity
from shapely.geometry.polygon import orient

SRC = sys.argv[1] if len(sys.argv) > 1 else 'Najma212-Variable.ttf'
CELL, SIDE = 1050, 45
ROOM = CELL - 2 * SIDE

def contours(gs, name):
    pen = DecomposingRecordingPen(gs); gs[name].draw(pen); out, cur = [], []
    for op, a in pen.value:
        if op in ('moveTo', 'lineTo'):
            cur.append(a[0])
        elif op == 'qCurveTo':
            pts = [cur[-1], *a]; off = pts[1:-1]
            for i, c in enumerate(off):
                p0 = pts[0] if i == 0 else tuple((off[i - 1][k] + c[k]) / 2 for k in (0, 1))
                p1 = pts[-1] if i == len(off) - 1 else tuple((c[k] + off[i + 1][k]) / 2 for k in (0, 1))
                cur += [tuple((1 - t) ** 2 * p0[k] + 2 * (1 - t) * t * c[k] + t * t * p1[k] for k in (0, 1)) for t in (j / 8 for j in range(1, 9))]
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: out.append(cur)
            cur = []
        else:
            raise ValueError(op)
    return out

def signed(c):
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(c, c[1:] + c[:1])) / 2

def shape(cs):
    """clockwise contours are ink, the others are holes; largest first so islands inside holes survive"""
    g = Polygon()
    for c in sorted(cs, key=lambda c: -abs(signed(c))):
        p = Polygon(c).buffer(0)
        g = g.union(p) if signed(c) < 0 else g.difference(p)
    return g

def polys(g):
    if g.is_empty: return []
    return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 40]

def thicken(g, d):
    """sweep the shape sideways by d"""
    bits = [affinity.translate(g, -d / 2), affinity.translate(g, d / 2)]
    for p in polys(g):
        for ring in [p.exterior, *p.interiors]:
            c = list(ring.coords)
            for (x0, y0), (x1, y1) in zip(c, c[1:]):
                q = Polygon([(x0 - d / 2, y0), (x1 - d / 2, y1), (x1 + d / 2, y1), (x0 + d / 2, y0)])
                if q.area > 1: bits.append(q.buffer(0))
    return unary_union(bits)

def bar(x0, x1, y0, h):
    """a foot or flag, its ends cut on the star's 72.8 degree line"""
    k = h * .31
    return Polygon([(x0, y0), (x1 - k, y0), (x1, y0 + h), (x0 + k, y0 + h)])

def footed(g, ch, stem):
    """give narrow letters foot strokes so they sit properly in the cell"""
    base = unicodedata.normalize('NFD', ch)[0]
    base = {'ı': 'i', 'ł': 'l', 'ŀ': 'l'}.get(base, base)
    if base not in 'iIlr': return g
    # the stem is the ink that crosses mid x-height
    cut = g.intersection(LineString([(-2000, 350), (4000, 350)]))
    if cut.is_empty: return g
    a, _, b, _ = (cut.geoms[0] if hasattr(cut, 'geoms') else cut).bounds
    mid, h = (a + b) / 2, stem * .72
    g = g.difference(box(-2000, -600, 4000, 0))            # the slanted stem end dips below the foot
    if base == 'I':
        x0, y0, x1, y1 = g.intersection(box(a - 1, 0, b + 1, 1010)).bounds
        return unary_union([g, bar(mid - 330, mid + 330, 0, h), bar(mid - 330, mid + 330, 1000 - h, h)])
    if base == 'r':
        return unary_union([g, bar(a - 210, b + 230, 0, h)])
    top = g.intersection(box(a - 1, 0, b + 1, 690 if base == 'i' else 1200)).bounds[3]
    return unary_union([g, bar(mid - 310, mid + 330, 0, h), bar(a - 250, mid, top - h - (30 if base == 'i' else 55), h)])

def pentagon(cx, cy, r):
    """the star's core, point down"""
    return Polygon([(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (-90, -18, 54, 126, 198)])

PUNCT = '.,:;!?¡¿·…'

def grow_dots(g, stem, k=1.28):
    """enlarge the small detached pieces of punctuation about their own centres"""
    out = []
    for p in polys(g):
        x0, y0, x1, y1 = p.bounds
        if max(x1 - x0, y1 - y0) < stem * 2.6:
            p = affinity.scale(p, k, k, origin=((x0 + x1) / 2, y0))
        out.append(p)
    return unary_union(out)

def paren(g, stem, left):
    """a bowed bracket with a straight middle, so ( ) no longer reads like < >"""
    x0, y0, x1, y1 = g.bounds
    t, w, h = stem * .92, 330, y1 - y0
    pts = [(w, y1), (0, y1 - h * .24), (0, y0 + h * .24), (w, y0)]
    p = LineString(pts).buffer(t / 2, cap_style=2, join_style=2, mitre_limit=2.5).intersection(box(-t, y0, w + t, y1))
    return p if left else affinity.scale(p, -1, 1, origin=(0, 0))

def build(style, weight):
    f = instancer.instantiateVariableFont(TTFont(SRC), {'wght': weight})
    gs = f.getGlyphSet(); order = f.getGlyphOrder()
    char = {}
    for cp, n in f.getBestCmap().items(): char.setdefault(n, chr(cp))
    cap = shape(contours(gs, f.getBestCmap()[ord('I')]))
    x0, _, x1, _ = cap.intersection(LineString([(-500, 500), (2000, 500)])).bounds
    stem = x1 - x0
    light = instancer.instantiateVariableFont(TTFont(SRC), {'wght': weight - 70}).getGlyphSet()
    new = {}
    for n in order:
        g = shape(contours(gs, n)); adv = f['hmtx'][n][0]
        ch = char.get(n) or char.get(n.split('.')[0])
        width = 0 if adv == 0 else CELL
        if not g.is_empty:
            base = unicodedata.normalize('NFD', ch)[0] if ch else ''
            crowded = base in ('M', 'W', 'm', 'w')              # four stems in one cell: start lighter
            if crowded: g = shape(contours(light, n))
            if ch: g = footed(g, ch, stem)
            if ch in ('(', ')'): g = paren(g, stem, ch == '(')
            if ch and ch in PUNCT: g = grow_dots(g, stem)
            a, _, b, _ = g.bounds
            if b - a > ROOM:
                own = stem * .76 if crowded else stem
                s = (ROOM - own) / (b - a - own)
                g = thicken(affinity.scale(g, s, 1, origin=(0, 0)), own * (1 - s) * (.85 if crowded else 1))
                a, _, b, _ = g.bounds
            g = affinity.translate(g, (CELL / 2 if width else -CELL / 2) - (a + b) / 2)
            if ch == '0':                                        # dotted zero, so it never reads as O
                x0, y0, x1, y1 = g.bounds
                g = unary_union([g, pentagon((x0 + x1) / 2, (y0 + y1) / 2, stem * .56)])
        pen = TTGlyphPen(None)
        for p in polys(g):
            p = orient(p.simplify(.8), sign=-1.0)
            for ring in [p.exterior, *p.interiors]:
                c = []
                for x, y in ring.coords[:-1]:
                    q = (round(x), round(y))
                    if not c or c[-1] != q: c.append(q)
                if len(c) < 3: continue
                pen.moveTo(c[0]); [pen.lineTo(q) for q in c[1:]]; pen.closePath()
        new[n] = (pen.glyph(), width)
    for n, (glyph, width) in new.items():
        glyph.recalcBounds(f['glyf'])
        f['glyf'][n] = glyph
        f['hmtx'][n] = (width, getattr(glyph, 'xMin', 0))
    for t in ('GPOS', 'HVAR', 'STAT'):                      # kerning and mark offsets assume the old widths
        if t in f: del f[t]
    if 'GSUB' in f:                                         # ligatures would break the grid
        for r in f['GSUB'].table.FeatureList.FeatureRecord:
            if r.FeatureTag in ('dlig', 'liga'): r.Feature.LookupListIndex, r.Feature.LookupCount = [], 0
    f['post'].isFixedPitch = 1
    f['OS/2'].panose.bFamilyType, f['OS/2'].panose.bProportion = 2, 9
    f['OS/2'].xAvgCharWidth = CELL
    f['OS/2'].usWeightClass = weight
    names = {1: 'Najma 212 Mono' + ('' if style == 'Bold' else ' ' + style), 2: 'Bold' if style == 'Bold' else 'Regular',
             3: f'Najma212Mono-{style}', 4: f'Najma 212 Mono {style}', 6: f'Najma212Mono-{style}', 16: 'Najma 212 Mono', 17: style}
    f['name'].names = [r for r in f['name'].names if r.nameID not in (*names, 25)]
    for i, v in names.items(): f['name'].setName(v, i, 3, 1, 0x409)
    # Arabic joins between letters, which one-width cells cannot do: leave it to a fallback font
    for t in f['cmap'].tables:
        if hasattr(t, 'cmap'):
            t.cmap = {c: g for c, g in t.cmap.items() if not (0x600 <= c <= 0x8FF or 0xFB50 <= c <= 0xFDFF or 0xFE70 <= c <= 0xFEFF)}
    bold = style == 'Bold'
    f['OS/2'].fsSelection = (f['OS/2'].fsSelection & ~0x61) | (0x20 if bold else 0x40 if style == 'Regular' else 0)
    f['head'].macStyle = (f['head'].macStyle & ~1) | int(bold)
    os.makedirs('fonts', exist_ok=True)
    f.save(f'fonts/Najma212Mono-{style}.ttf')
    f.flavor = 'woff2'
    f.save(f'fonts/Najma212Mono-{style}.woff2')
    print(style, len(order), 'glyphs, stem', round(stem))

for style, w in (('Regular', 400), ('Medium', 500), ('SemiBold', 600), ('Bold', 700)):
    build(style, w)
