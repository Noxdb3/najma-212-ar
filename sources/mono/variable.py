"""Point-for-point fitting for the variable font: no boolean operations, so every master keeps the same points."""
import math, unicodedata
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.geometry.polygon import orient
import build_mono as m

def offset(cs, gx, gy, keep=lambda x: False):
    """grow (or thin, if negative) strokes by moving each point; ink is on the right of every contour"""
    out = []
    for c in cs:
        pts, n = [], len(c)
        for i, p in enumerate(c):
            normals = []
            for step in (-1, 1):                          # nearest distinct neighbour on each side
                for k in range(1, n):
                    q = c[(i + step * k) % n]
                    if math.dist(p, q) > .5: break
                ex, ey = (p[0] - q[0], p[1] - q[1]) if step < 0 else (q[0] - p[0], q[1] - p[1])
                l = math.hypot(ex, ey) or 1
                nx, ny = -ey / l, ex / l
                normals.append((nx, ny, gx * nx * nx + gy * ny * ny))
            (a, b, e), (d, f, g) = normals
            det = a * f - b * d
            if abs(det) > .2: vx, vy = (e * f - b * g) / det, (a * g - e * d) / det
            else: vx, vy = (a * e + d * g) / 2, (b * e + f * g) / 2
            lim = 2.5 * max(abs(gx), abs(gy))
            l = math.hypot(vx, vy)
            if l > lim: vx, vy = vx * lim / l, vy * lim / l
            pts.append((p[0] + (0 if keep(p[0]) else vx), p[1] + vy))
        out.append(pts)
    return out

def move(cs, sx=1, dx=0, sy=1, dy=0):
    return [[(x * sx + dx, y * sy + dy) for x, y in c] for c in cs]

def bounds(cs):
    xs, ys = [x for c in cs for x, _ in c], [y for c in cs for _, y in c]
    return min(xs), min(ys), max(xs), max(ys)

def rings(g):
    """shapely shape -> contours in the same direction as the source font"""
    out = []
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        p = orient(p, sign=-1.0)
        out += [list(r.coords)[:-1] for r in [p.exterior, *p.interiors]]
    return out

def arabic(cs, n, adv, d):
    left, right = m.joins(n)
    keep = lambda x: (left and x <= -8) or (right and x >= adv + 8)
    return move(offset(cs, -d, -d, keep), dy=-d)

def latin(cs, n, ch, d_in, stem, master, zero_width):
    base = unicodedata.normalize('NFD', ch)[0] if ch else ''
    crowded = base in 'MWmw\u2030\u0152\u0153\u00c6\u00e6@%&' and base != ''
    x0, y0, x1, y1 = bounds(cs)
    if y1 - y0 > 500 and ch not in tuple(m.PUNCT):
        cs = offset(cs, -d_in, -d_in)
        _, b, _, e = bounds(cs)
        if e - b > 250: cs = move(cs, sy=(y1 - y0) / (e - b), dy=y0 - b * (y1 - y0) / (e - b))
    extra = []
    root = {'\u0131': 'i', '\u0142': 'l', '\u0140': 'l'}.get(base, base)
    if root in ('i', 'I', 'l'):
        hits = [p[0] + (q[0] - p[0]) * (350 - p[1]) / (q[1] - p[1]) for c in cs for p, q in zip(c, c[1:] + c[:1]) if (p[1] - 350) * (q[1] - 350) < 0]
        if hits:
            hits.sort(); a, b = hits[0], hits[1]
            mid, h = (a + b) / 2, stem * .72
            cs = [[(x, max(y, 0) if y > -150 else y) for x, y in c] for c in cs]
            top = max(y for c in cs for x, y in c if a - 40 <= x <= b + 40 and y <= (690 if root == 'i' else 1200))
            if root == 'I':
                bars = [m.bar(mid - 330, mid + 330, 0, h), m.bar(mid - 330, mid + 330, 1000 - h, h)]
            else:
                bars = [m.bar(mid - 310, mid + 330, 0, h), m.bar(a - 250, mid, top - h - (30 if root == 'i' else 55), h)]
            extra = [r for g in bars for r in rings(g)]
    if ch in ('(', ')'): cs = rings(m.paren(box(*bounds(cs)), stem, ch == '('))
    if ch and ch in m.PUNCT:
        grown = []
        for c in cs:
            a, b, e, f = bounds([c])
            k = 1.18 if max(e - a, f - b) < master * 2.6 else 1
            grown.append([((x - (a + e) / 2) * k + (a + e) / 2, (y - b) * k + b) for x, y in c])
        cs = grown
    if ch == '\u2026':
        r = min(stem * .6, m.ROOM / 7.4)
        cs = [c for x in (-2.7 * r, 0, 2.7 * r) for c in rings(m.pentagon(x, r * .95, r))]
    if ch in ('|', '\u00a6'):
        a, b, _, f = bounds(cs); w = stem * 1.05; mid = (b + f) / 2
        parts = [box(a, b, a + w, f)] if ch == '|' else [box(a, b, a + w, mid - 90), box(a, mid + 90, a + w, f)]
        cs = [r for p in parts for r in rings(p)]
    cs += extra
    a, _, b, _ = bounds(cs)
    scale, want = 1, m.ROOM - 10
    if ch and unicodedata.category(base) == 'Ll' and base not in 'i\u0131j\u0142l' and 500 < b - a < want:
        scale = (want - stem) / (b - a - stem)
        cs = offset(move(cs, sx=scale), -stem * (scale - 1) / 2, 0)
        a, _, b, _ = bounds(cs)
    if b - a > m.ROOM:
        own = stem * .8 if crowded else stem
        s = (m.ROOM - own) / (b - a - own)
        cs = offset(move(cs, sx=s), own * (1 - s) * (.9 if crowded else 1) / 2, 0)
        a, _, b, _ = bounds(cs)
        scale *= s
    shift = (-m.CELL / 2 if zero_width else m.CELL / 2) - (a + b) / 2
    cs = move(cs, dx=shift)
    if ch == '0' and not n.startswith('zero.slash'):
        a, b, e, f = bounds(cs)
        cs += rings(m.pentagon((a + e) / 2, (b + f) / 2, max(62, stem * .62)))
    return cs, scale, shift

def chevron(tip, back, yc, h, t):
    """the same arrow head as the static fonts, always six points"""
    dx = back - tip
    length = math.hypot(dx, h)
    nx, ny = -h / length, dx / length
    def end(s, up):                                        # where an edge of an arm meets the leaning cut
        u = (dx + up * m.C * s * ny * t / 2 - s * nx * t / 2) / (dx - up * m.C * h)
        return tip + s * nx * t / 2 + u * dx, yc + up * (s * ny * t / 2 + u * h)
    def apex(s):
        u = -s * ny * t / 2 / h
        return tip + s * nx * t / 2 + u * dx, yc
    return Polygon([end(1, 1), apex(1), end(1, -1), end(-1, -1), apex(-1), end(-1, 1)])

def colour(cs):
    return m.colour(m.shape(cs))

def even_out(cs, ref):
    """the static fonts' stroke balancing, done point by point; height stays put"""
    d = max(-24.0, min(24.0, (ref - colour(cs)) / 2))
    if abs(d) < 2: return cs
    _, y0, _, y1 = bounds(cs)
    out = offset(cs, d, d)
    _, b, _, e = bounds(out)
    if e - b > 250: out = move(out, sy=(y1 - y0) / (e - b), dy=y0 - b * (y1 - y0) / (e - b))
    return out

def ligatures(stem):
    """the coding signs as overlapping pieces instead of one merged outline"""
    real, head = m.unary_union, m.chevron
    def keep(parts):
        flat = []
        for p in parts: flat += list(p.geoms) if hasattr(p, 'geoms') else [p]
        return MultiPolygon(flat)
    m.unary_union, m.chevron = keep, chevron
    try: return {n: rings(g) for n, g in m.shapes(stem, 2 * m.CELL).items()}
    finally: m.unary_union, m.chevron = real, head

def draw(glyph, cs):
    glyph.contours.clear(); glyph.components.clear()
    pen = glyph.getPen()
    for c in cs:
        c = [(round(x), round(y)) for x, y in c][::-1]     # UFO direction
        pen.moveTo(c[0]); [pen.lineTo(q) for q in c[1:]]; pen.closePath()
    glyph.lib['public.truetype.overlap'] = True
