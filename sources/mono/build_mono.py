"""Najma 212 Mono: Latin, Tifinagh and signs on one cell; Arabic keeps its own widths.

Reads fonts/variable/Najma212[wght].ttf and the Light and Regular UFOs (anchors, kerning, features),
writes one editable UFO per weight to sources/mono/ and builds fonts/mono/. Run from anywhere:
python sources/mono/build_mono.py
"""
import math, re, shutil, unicodedata
from pathlib import Path
import ufoLib2, ufo2ft
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from shapely import affinity
from shapely.geometry.polygon import orient

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'fonts/variable/Najma212[wght].ttf'
CELL, SIDE, UPM = 680, 62, 1360      # cell = 0.5 em, cap height = 0.735 em
ASC, DESC = 1330, -370
# style: (weight class, upright stroke in font units)
STYLES = {'Light': (300, 86), 'Regular': (400, 108), 'Medium': (500, 123), 'SemiBold': (600, 138), 'Bold': (700, 158)}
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

def thin_sideways(g, d):
    """take d off every upright stroke: the opposite of thicken"""
    x0, y0, x1, y1 = g.bounds
    frame = box(x0 - 2 * d, y0 - 50, x1 + 2 * d, y1 + 50)
    return box(x0 - d, y0, x1 + d, y1).difference(thicken(frame.difference(g), d))

def bar(x0, x1, y0, h):
    """a foot or flag, its ends cut on the star's 72.8 degree line"""
    k = h * .31
    return Polygon([(x0, y0), (x1 - k, y0), (x1, y0 + h), (x0 + k, y0 + h)])

def footed(g, ch, stem):
    """give narrow letters foot strokes so they sit properly in the cell"""
    base = unicodedata.normalize('NFD', ch)[0]
    base = {'ı': 'i', 'ł': 'l', 'ŀ': 'l'}.get(base, base)
    if base not in 'iIl': return g            # r keeps just its own stroke
    # the stem is the ink that crosses mid x-height
    cut = g.intersection(LineString([(-2000, 350), (4000, 350)]))
    if cut.is_empty: return g
    a, _, b, _ = (cut.geoms[0] if hasattr(cut, 'geoms') else cut).bounds
    mid, h = (a + b) / 2, stem * .72
    g = g.difference(box(-2000, -600, 4000, 0))            # the slanted stem end dips below the foot
    if base == 'I':
        x0, y0, x1, y1 = g.intersection(box(a - 1, 0, b + 1, 1010)).bounds
        return unary_union([g, bar(mid - 330, mid + 330, 0, h), bar(mid - 330, mid + 330, 1000 - h, h)])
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

def inset(g, d):
    """thin every stroke by 2d, keeping corners sharp and the baseline and cap line in place"""
    if d <= 0 or g.is_empty: return g
    x0, y0, x1, y1 = g.bounds
    out = g.buffer(-d, join_style=2, mitre_limit=3)
    if out.is_empty: return g
    a, b, c, e = out.bounds
    if e - b > 250:                                       # letters keep their height; dots and dashes do not stretch
        out = affinity.scale(out, 1, (y1 - y0) / (e - b), origin=(0, b))
        out = affinity.translate(out, 0, y0 - b)
    return out

def colour(g):
    """average stroke width of a shape: twice its area over its outline length"""
    return 2 * g.area / g.length if g.length else 0

EVEN = set('{}[]()<>|/\\#$%&@=+-_!?*^~"\'`')

def even_out(g, ref):
    """nudge a glyph's strokes toward the common weight"""
    d = max(-24.0, min(24.0, (ref - colour(g)) / 2))
    if abs(d) < 2: return g
    x0, y0, x1, y1 = g.bounds
    out = g.buffer(d, join_style=2, mitre_limit=3)
    if out.is_empty: return g
    a, b, c, e = out.bounds
    if e - b > 250:                                          # keep height and width where they were
        out = affinity.scale(out, min(1, (x1 - x0) / (c - a)), (y1 - y0) / (e - b), origin=(a, b))
        out = affinity.translate(out, x0 - a if c - a > x1 - x0 else 0, y0 - b)
    return out

# coding signs, two cells wide
C = 1 / math.tan(math.radians(72.8))          # the lean of the star's steep side
MID = 540                                     # the height the = sign sits around

def bar(x0, x1, yc, t):
    """a level stroke, both ends cut on the 72.8 degree lean"""
    y0, y1 = yc - t / 2, yc + t / 2
    return Polygon([(x0, y0), (x1 - C * t, y0), (x1, y1), (x0 + C * t, y1)])

def chevron(tip, back, yc, h, t):
    """a pointed head from (back, yc +- h) to (tip, yc), arm ends cut on the lean"""
    line = LineString([(back, yc + h), (tip, yc), (back, yc - h)]).buffer(t / 2, cap_style=3, join_style=2, mitre_limit=6)
    lo, hi = sorted((tip, back))
    y0, y1 = yc - h - t * .45, yc + h + t * .45
    s = C * (y1 - y0) / 2
    if back > tip: clip = Polygon([(lo - 500, y0), (hi - s, y0), (hi + s, y1), (lo - 500, y1)])
    else:          clip = Polygon([(lo - s, y0), (hi + 500, y0), (hi + 500, y1), (lo + s, y1)])
    return line.intersection(clip)

def under(tip, back, yc, h, t):
    """the stroke below <= and >=: the chevron's lower arm again, moved straight down"""
    m = h / (tip - back)                                      # slope of the lower arm
    k = math.hypot(1, m)
    drop, tv = (t + max(95, t)) * k, t * k                    # clear gap between the two; upright thickness
    y = lambda x: yc - h + m * (x - back) - drop
    lo, hi = sorted((tip, back))
    s = C * tv / 2                                            # both ends cut on the lean
    return Polygon([(lo - s, y(lo) - tv / 2), (hi - s, y(hi) - tv / 2), (hi + s, y(hi) + tv / 2), (lo + s, y(lo) + tv / 2)])

def shapes(t, width):
    mid = width / 2
    le = unary_union([chevron(mid - 440, mid + 440, 590, 260, t), under(mid - 440, mid + 440, 590, 260, t)])
    ge = unary_union([chevron(mid + 440, mid - 440, 590, 260, t), under(mid + 440, mid - 440, 590, 260, t)])
    gap = max(95, t * .95)
    eq = [bar(mid - 460, mid + 460, MID + gap, t), bar(mid - 460, mid + 460, MID - gap, t)]
    lean, top, bot, w = .62, MID + 360, MID - 360, t * 1.08
    slash = Polygon([(mid - lean * 360 - w / 2, bot), (mid - lean * 360 + w / 2, bot), (mid + lean * 360 + w / 2, top), (mid + lean * 360 - w / 2, top)])
    ne = unary_union(eq + [slash])
    arrow = unary_union([bar(mid - 490, mid + 440, MID, t), chevron(mid + 490, mid + 170, MID, 260, t)])
    head = chevron(mid + 500, mid + 130, MID, 340, t)
    double = unary_union([bar(mid - 490, mid + 360, MID + gap, t), bar(mid - 490, mid + 360, MID - gap, t), head])
    return {'less_equal.liga': le, 'greater_equal.liga': ge, 'exclam_equal.liga': ne,
            'hyphen_greater.liga': arrow, 'equal_greater.liga': double}

PAIRS = {'less_equal.liga': '<=', 'greater_equal.liga': '>=', 'exclam_equal.liga': '!=',
         'hyphen_greater.liga': '->', 'equal_greater.liga': '=>'}

def is_arabic(n):
    if n.startswith('lamalef'): return True
    m = re.match(r'uni([0-9A-F]{4})', n)
    return bool(m) and (0x0600 <= int(m[1], 16) <= 0x077F or m[1] in ('FD3E', 'FD3F'))

def joins(n):
    """(joins on its left, joins on its right)"""
    if n == 'uni0640': return True, True
    f = n.rsplit('.', 1)[-1]
    return f in ('init', 'medi'), f in ('medi', 'fina')

def arabic_thin(g, n, adv, d, band):
    """thin an Arabic letter to the Latin weight without opening its joins or changing its width"""
    if d <= 0 or g.is_empty: return g
    left, right = joins(n)
    parts = [g]
    if left: parts.append(box(-200, 0, 5, band))
    if right: parts.append(box(adv - 5, 0, adv + 200, band))
    out = unary_union(parts).buffer(-d, join_style=2, mitre_limit=3)
    out = affinity.translate(out, 0, -d)                  # back onto the Latin baseline
    return out.intersection(box(-10 if left else -999, -2000, adv + 10 if right else 4000, 3000))

def latin(g, n, ch, d_in, stem, master, zero_width):
    """fit one glyph to the cell; returns the shape and the (scale, shift) applied to x"""
    base = unicodedata.normalize('NFD', ch)[0] if ch else ''
    crowded = base in ('M', 'W', 'm', 'w', '\u2030', '\u0152', '\u0153', '\u00c6', '\u00e6', '@', '%', '&')
    x0, y0, x1, y1 = g.bounds
    if y1 - y0 > 500 and ch not in tuple(PUNCT): g = inset(g, d_in)
    if ch: g = footed(g, ch, stem)
    if ch in ('(', ')'): g = paren(g, stem, ch == '(')
    if ch and ch in PUNCT: g = grow_dots(g, master, 1.18)
    if ch == '\u2026':
        r = min(stem * .6, ROOM / 7.4)
        g = unary_union([pentagon(x, r * .95, r) for x in (-2.7 * r, 0, 2.7 * r)])
    if ch in ('|', '\u00a6'):
        x0, y0, x1, y1 = g.bounds
        g = box(x0, y0, x0 + stem * 1.05, y1)
        if ch == '\u00a6': g = g.difference(box(x0 - 9, (y0 + y1) / 2 - 90, x1 + 400, (y0 + y1) / 2 + 90))
    a, _, b, _ = g.bounds
    scale, want = 1, ROOM - 10
    if ch and unicodedata.category(base) == 'Ll' and base not in 'i\u0131j\u0142l' and 500 < b - a < want:
        scale = (want - stem) / (b - a - stem)
        g = thin_sideways(affinity.scale(g, scale, 1, origin=(0, 0)), stem * (scale - 1))
        a, _, b, _ = g.bounds
    if b - a > ROOM:
        own = stem * .8 if crowded else stem
        s = (ROOM - own) / (b - a - own)
        g = thicken(affinity.scale(g, s, 1, origin=(0, 0)), own * (1 - s) * (.9 if crowded else 1))
        a, _, b, _ = g.bounds
        scale *= s
    shift = (-CELL / 2 if zero_width else CELL / 2) - (a + b) / 2
    g = affinity.translate(g, shift)
    if ch == '0' and not n.startswith('zero.slash'):
        x0, y0, x1, y1 = g.bounds
        g = unary_union([g, pentagon((x0 + x1) / 2, (y0 + y1) / 2, max(62, stem * .62))])
    return g, scale, shift

def draw(glyph, g):
    glyph.contours.clear(); glyph.components.clear()
    pen = glyph.getPen()
    for p in polys(g):
        p = orient(p.simplify(.8), sign=1.0)               # UFO direction: outer counter-clockwise
        for ring in [p.exterior, *p.interiors]:
            c = []
            for x, y in ring.coords[:-1]:
                q = (round(x), round(y))
                if not c or c[-1] != q: c.append(q)
            if len(c) < 3: continue
            pen.moveTo(c[0]); [pen.lineTo(q) for q in c[1:]]; pen.closePath()

LIGA = {'less_equal.liga': ('less', 'equal'), 'greater_equal.liga': ('greater', 'equal'),
        'exclam_equal.liga': ('exclam', 'equal'), 'hyphen_greater.liga': ('hyphen', 'greater'),
        'equal_greater.liga': ('equal', 'greater')}

def liga_feature():
    out = ['feature calt {']
    for n, (a, b) in LIGA.items():                        # leave longer runs such as !== or <=> alone
        k = n.split('.')[0]
        out += [f'  lookup {k} {{', f"    ignore sub [less greater equal exclam hyphen] {a}' {b}';",
                f"    ignore sub {a}' {b}' [less greater equal];", f"    sub {a}' {b}' by {n};", f'  }} {k};']
    return '\n'.join(out + ['} calt;'])

def build(style, weight, masters, variable=None):
    target = STYLES[style][1]
    source = 300 if target <= 134 else 300 + (target - 134) * 400 / 114
    f = instancer.instantiateVariableFont(TTFont(SRC), {'wght': source})
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    char = {}
    for cp, n in cm.items(): char.setdefault(n, chr(cp))
    shp = {n: shape(contours(gs, n)) for n in f.getGlyphOrder()}
    raw = {n: contours(gs, n) for n in f.getGlyphOrder()} if variable else {}
    x0, _, x1, _ = shp[cm[ord('I')]].intersection(LineString([(-500, 500), (2000, 500)])).bounds
    master = x1 - x0
    d_in = max(0, (master - target) / 2)
    stem = master - 2 * d_in
    band = shp['uni0640'].bounds[3]
    d_ar = max(0, (band - target) / 2)                    # Arabic is drawn lighter than Latin: thin it less
    light, regular = masters
    t = (source - 300) / 100
    mix = lambda a, b: round(a + (b - a) * t)

    ufo = ufoLib2.Font.open(ROOT / 'sources/Najma212-Light.ufo', lazy=False)
    skip = set(ufo.lib.pop('public.skipExportGlyphs', [])) | {'MOROCCO.logo'}
    for n in skip:
        if n in ufo: del ufo[n]
    ufo.lib['public.glyphOrder'] = [n for n in ufo.lib['public.glyphOrder'] if n not in skip] + list(LIGA)
    ufo.lib['public.openTypeCategories'] = {n: v for n, v in ufo.lib['public.openTypeCategories'].items() if n not in skip}
    ufo.lib.pop('com.github.googlei18n.ufo2ft.filters', None)
    ufo.lib.pop('public.postscriptNames', None)

    geo, latin_names = {}, []
    for glyph in ufo:
        n = glyph.name
        g, adv = shp[n], f['hmtx'][n][0]
        anchors = []
        for a in glyph.anchors:
            r = next(x for x in regular[n].anchors if x.name == a.name)
            anchors.append([a.name, mix(a.x, r.x), mix(a.y, r.y)])
        ch = char.get(n) or char.get(n.split('.')[0])
        if is_arabic(n):
            if adv and not g.is_empty:
                g = variable.arabic(raw[n], n, adv, d_ar) if variable else arabic_thin(g, n, adv, d_ar, band)
                for a in anchors: a[2] -= round(d_ar)
            if variable and (not adv or shp[n].is_empty): g = raw[n]
            width = adv
        else:
            width, scale, shift = (CELL if adv else 0), 1, (CELL - adv) / 2 if adv else 0
            if not g.is_empty:
                g, scale, shift = (variable.latin(raw[n], n, ch, d_in, stem, master, not adv) if variable
                                   else latin(g, n, ch, d_in, stem, master, not adv))
                latin_names.append(n)
            elif variable: g = []
            for a in anchors: a[1] = round(a[1] * scale + shift)
        glyph.width = width
        glyph.anchors = [dict(name=a, x=x, y=y) for a, x, y in anchors]
        geo[n] = (g, ch)

    measure = variable.colour if variable else colour
    ref = sorted(measure(geo[cm[ord(c)]][0]) for c in 'abdehnopqHNEFLTUPDB')[9]
    for n, (g, ch) in geo.items():
        if n in latin_names and ch:
            x0, y0, x1, y1 = variable.bounds(g) if variable else g.bounds
            if (unicodedata.category(ch) in ('Lu', 'Ll', 'Nd') or ch in EVEN) and max(x1 - x0, y1 - y0) > 260:
                g = (variable.even_out if variable else even_out)(g, ref)
        (variable.draw if variable else draw)(ufo[n], g)
    for n, g in (variable.ligatures(stem) if variable else shapes(stem, 2 * CELL)).items():
        q = ufo.newGlyph(n); q.width = 2 * CELL; (variable.draw if variable else draw)(q, g)

    # kerning: Arabic pairs only, the rest is on the grid
    def members(k): return ufo.groups.get(k, [k])
    arab = lambda k: all(is_arabic(n) or n == 'space' for n in members(k))
    keys = {k for k in {*light.kerning, *regular.kerning} if arab(k[0]) and arab(k[1])}
    kern = {k: mix(light.kerning.get(k, 0), regular.kerning.get(k, 0)) for k in keys}
    used = {s for k in kern for s in k}
    for name in [g for g in ufo.groups if g not in used]: del ufo.groups[name]
    ufo.kerning.clear(); ufo.kerning.update(kern)

    fea = ufo.features.text
    fea, k1 = re.subn(r'feature dlig \{.*?\} dlig;\n', '', fea, flags=re.S)
    # upstream widens the 430 space to 540 in Arabic text; here the space is one cell, so narrow it to 540
    fea, k2 = re.subn(r'pos space <0 0 110 0>;', f'pos space <0 0 {540 - CELL} 0>;', fea)
    assert k1 == 1 and k2 == 1, 'upstream features changed'
    ufo.features.text = fea + '\n' + liga_feature() + '\n'

    i = ufo.info
    ribbi = style in ('Regular', 'Bold')
    i.familyName, i.styleName = 'Najma 212 Mono', style
    i.styleMapFamilyName = i.familyName if ribbi else f'{i.familyName} {style}'
    i.styleMapStyleName = 'bold' if style == 'Bold' else 'regular'
    i.postscriptFontName = f'Najma212Mono-{style}'
    i.openTypeOS2WeightClass = weight
    i.openTypeNameDescription = ('A monospaced Latin and Tifinagh companion to Najma 212, with proportional Arabic. '
                                 'Original MOROCCO lettering (M, O, R and C) by Fahim Islam.')
    i.unitsPerEm = UPM
    i.ascender = i.openTypeHheaAscender = i.openTypeOS2TypoAscender = ASC
    i.descender = i.openTypeHheaDescender = i.openTypeOS2TypoDescender = DESC
    i.openTypeOS2TypoLineGap = i.openTypeHheaLineGap = 0
    boxes = [q.getBounds(ufo) for q in ufo if q.contours]
    i.openTypeOS2WinAscent = max(1600, math.ceil(max(b.yMax for b in boxes)))
    i.openTypeOS2WinDescent = max(640, math.ceil(-min(b.yMin for b in boxes)))
    i.postscriptIsFixedPitch = True
    i.openTypeOS2Panose = [2, 0, 0, 9, 0, 0, 0, 0, 0, 0]

    if variable: return ufo

    path = ROOT / f'sources/mono/Najma212Mono-{style}.ufo'
    ufo.save(path, overwrite=True)
    ttf = ufo2ft.compileTTF(ufoLib2.Font.open(path), removeOverlaps=False)
    ttf.save(ROOT / f'fonts/mono/ttf/Najma212Mono-{style}.ttf')
    ttf.flavor = 'woff2'
    ttf.save(ROOT / f'fonts/mono/webfonts/Najma212Mono-{style}.woff2')
    print(style, len(ufo), 'glyphs, stem', round(stem), flush=True)

def build_variable(masters):
    import sys, variable
    ds = DesignSpaceDocument()
    ds.addAxisDescriptor(name='Weight', tag='wght', minimum=300, default=400, maximum=700)
    for style in ('Light', 'Regular', 'Bold'):
        w = STYLES[style][0]
        ufo = build(style, w, masters, variable)
        ufo.save(ROOT / f'sources/mono/variable/Najma212Mono-{style}.ufo', overwrite=True)
        ds.addSourceDescriptor(font=ufo, location={'Weight': w}, familyName='Najma 212 Mono', styleName=style)
    for style, (w, _) in STYLES.items():
        ds.addInstanceDescriptor(location={'Weight': w}, familyName='Najma 212 Mono', styleName=style,
                                 postScriptFontName=f'Najma212Mono-{style}')
    vf = ufo2ft.compileVariableTTF(ds)
    buildStatTable(vf, [dict(tag='wght', name='Weight', values=[
        dict(value=w, name=s, **(dict(flags=2, linkedValue=700) if s == 'Regular' else {})) for s, (w, _) in STYLES.items()])])
    vf.save(ROOT / 'fonts/mono/variable/Najma212Mono[wght].ttf')
    vf.flavor = 'woff2'
    vf.save(ROOT / 'fonts/mono/webfonts/Najma212Mono[wght].woff2')
    print('Variable font built', flush=True)

if __name__ == '__main__':
    for d in ('fonts/mono/ttf', 'fonts/mono/webfonts', 'fonts/mono/variable', 'sources/mono/variable'): (ROOT / d).mkdir(parents=True, exist_ok=True)
    import sys; sys.modules['build_mono'] = sys.modules['__main__']
    masters = [ufoLib2.Font.open(ROOT / f'sources/Najma212-{s}.ufo') for s in ('Light', 'Regular')]
    for style, (w, _) in STYLES.items():
        build(style, w, masters)
    build_variable(masters)
