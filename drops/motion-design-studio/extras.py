"""Launch-ad extras on top of render.py: your own logo mark, a hand-drawn scribble underline,
twinkling sparkles, drifting accent arcs, a counting "+$49.00" pill, and an embossed 3D coin
that spins toward camera with a burst of small coins. Everything is drawn with skia from time alone,
so stills, partial renders and the full export always agree."""
import math
import re
from functools import lru_cache
from pathlib import Path

import skia as sk

# ───────────────────────── logo mark (SVG path) ─────────────────────────

_TOK = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def _parse_d(d, path):
    toks = _TOK.findall(d)
    i, cmd = 0, None
    cx = cy = sx = sy = 0.0
    lc = None  # last control point for S/T
    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v
    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]):
            cmd = toks[i]; i += 1
            if cmd in "Zz":
                path.close(); cx, cy = sx, sy; lc = None
                continue
        rel = cmd.islower()
        C = cmd.upper()
        ox, oy = (cx, cy) if rel else (0.0, 0.0)
        if C == "M":
            cx, cy = ox + num(), oy + num(); path.moveTo(cx, cy); sx, sy = cx, cy
            cmd = "l" if rel else "L"; lc = None
        elif C == "L":
            cx, cy = ox + num(), oy + num(); path.lineTo(cx, cy); lc = None
        elif C == "H":
            cx = (cx if rel else 0) + num(); path.lineTo(cx, cy); lc = None
        elif C == "V":
            cy = (cy if rel else 0) + num(); path.lineTo(cx, cy); lc = None
        elif C == "C":
            x1, y1, x2, y2, x, y = ox + num(), oy + num(), ox + num(), oy + num(), ox + num(), oy + num()
            path.cubicTo(x1, y1, x2, y2, x, y); lc = ("C", x2, y2); cx, cy = x, y
        elif C == "S":
            x1, y1 = (2 * cx - lc[1], 2 * cy - lc[2]) if lc and lc[0] == "C" else (cx, cy)
            x2, y2, x, y = ox + num(), oy + num(), ox + num(), oy + num()
            path.cubicTo(x1, y1, x2, y2, x, y); lc = ("C", x2, y2); cx, cy = x, y
        elif C == "Q":
            x1, y1, x, y = ox + num(), oy + num(), ox + num(), oy + num()
            path.quadTo(x1, y1, x, y); lc = ("Q", x1, y1); cx, cy = x, y
        elif C == "T":
            x1, y1 = (2 * cx - lc[1], 2 * cy - lc[2]) if lc and lc[0] == "Q" else (cx, cy)
            x, y = ox + num(), oy + num()
            path.quadTo(x1, y1, x, y); lc = ("Q", x1, y1); cx, cy = x, y
        elif C == "A":
            rx, ry, rot, large, sweep = num(), num(), num(), num(), num()
            x, y = ox + num(), oy + num()
            path.arcTo(rx, ry, rot, sk.Path.ArcSize.kLarge_ArcSize if large else sk.Path.ArcSize.kSmall_ArcSize,
                       sk.PathDirection.kCW if sweep else sk.PathDirection.kCCW, x, y)
            cx, cy = x, y; lc = None
        else:
            raise ValueError(f"Unsupported SVG path command {cmd!r}")


@lru_cache(8)
def mark_path(spec, base=""):
    """spec: 'burst' (default), an SVG file path, or a raw path 'd' string. Returns a path fitted to a
    unit box centred on 0 (longest side = 2), or None for the built-in burst."""
    if not spec or spec == "burst":
        return None
    src = spec
    p = Path(base, spec) if base and not Path(spec).is_absolute() else Path(spec)
    if spec.lower().endswith(".svg") and p.exists():
        txt = p.read_text(encoding="utf-8", errors="ignore")
        ds = re.findall(r"<path[^>]*?\sd=\"([^\"]+)\"", txt, re.S)
        if not ds:
            raise ValueError(f"No <path d=...> found in {p}. Export the logo as outlined paths.")
        src = " ".join(ds)
    path = sk.Path()
    path.setFillType(sk.PathFillType.kWinding)
    _parse_d(src, path)
    b = path.getBounds()
    s = 2.0 / max(b.width(), b.height())
    m = sk.Matrix()
    m.setScale(s, s)
    m.preTranslate(-b.centerX(), -b.centerY())
    path.transform(m)
    return path


def draw_mark(c, spec, base, x, y, r, color_paint, angle=0, burst=None):
    """Draw the logo mark of radius r at (x, y). Falls back to the kit's burst."""
    path = mark_path(spec, base)
    if path is None:
        if burst:
            burst(c, x, y, r, color_paint, angle)
        return
    c.save(); c.translate(x, y); c.rotate(angle); c.scale(r, r)
    c.drawPath(path, color_paint)
    c.restore()

# ───────────────────────── small helpers ─────────────────────────

def _p(color, alpha=1.0, stroke=0.0, blur=0.0):
    argb = (round(255 * max(0, min(1, alpha))) << 24) | int(color, 16)
    p = sk.Paint(AntiAlias=True, Color=argb)
    if stroke:
        p.setStyle(sk.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        p.setStrokeCap(sk.Paint.kRound_Cap); p.setStrokeJoin(sk.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle, blur))
    return p


def _clamp(u):
    return max(0.0, min(1.0, u))


def _smooth(t, a, b):
    x = _clamp((t - a) / (b - a))
    return x * x * (3 - 2 * x)


def _out4(t, a, b):
    u = _clamp((t - a) / (b - a))
    return 1 - (1 - u) ** 4


def _hexmix(a, b, k):
    A, B = bytes.fromhex(a), bytes.fromhex(b)
    return "".join(f"{round(x + (y - x) * k):02X}" for x, y in zip(A, B))

# ───────────────────────── scribble underline ─────────────────────────

@lru_cache(64)
def _scribble_path(w, seed):
    """A loose marker swoosh, slightly rising, with an overlapping return stroke."""
    p = sk.Path()
    p.moveTo(0, 6)
    p.cubicTo(w * 0.28, -6 + (seed % 3), w * 0.62, 10, w, -4)
    p.cubicTo(w * 0.7, 9, w * 0.35, 14, w * 0.12, 16)
    return p


def scribble(c, x, y, w, k, color, width=11):
    """Hand-drawn underline drawn on from left to right as k goes 0 -> 1."""
    if k <= 0 or w <= 0:
        return
    path = _scribble_path(round(w), round(w) % 7)
    meas = sk.PathMeasure(path, False)
    L = meas.getLength()
    seg = sk.Path()
    meas.getSegment(0, L * min(1, k), seg, True)
    c.save(); c.translate(x, y)
    c.drawPath(seg, _p(color, 1, width))
    c.restore()

# ───────────────────────── sparkles and arcs ─────────────────────────

@lru_cache(4)
def _star():
    p = sk.Path()
    p.moveTo(0, -1)
    for a, b in (((0.16, -0.16), (1, 0)), ((0.16, 0.16), (0, 1)), ((-0.16, 0.16), (-1, 0)), ((-0.16, -0.16), (0, -1))):
        p.quadTo(a[0], a[1], b[0], b[1])
    p.close()
    return p


def sparkle(c, x, y, r, color, alpha=1.0, angle=0):
    if r <= 0.3:
        return
    c.save(); c.translate(x, y); c.rotate(angle); c.scale(r, r)
    c.drawPath(_star(), _p(color, alpha))
    c.restore()


def sparkles(c, t, points, t0, t1, accent, ink):
    """points: [(x, y, size, phase)] twinkling between t0 and t1 (each pops in, breathes, pops out)."""
    for i, (x, y, s, ph) in enumerate(points):
        a = t0 + ph * 0.35
        b = t1 - (1 - ph) * 0.3
        if not a < t < b:
            continue
        life = _out4(t, a, a + 0.22) * (1 - _smooth(t, b - 0.2, b))
        tw = 0.75 + 0.25 * math.sin(t * 7 + ph * 9)
        sparkle(c, x + 6 * math.sin(t * 1.3 + i), y + 5 * math.cos(t * 1.1 + i), s * life * tw,
                ink if i % 3 else accent, 1, 45 * math.sin(t * 0.8 + ph * 4))


def arcs(c, t, W, H, accent, alpha=0.55, tall=False):
    """Thin accent arcs drifting around the frame edges, like the reference's red linework."""
    specs = ([(0.12, 0.2, 0.95, 40, 95), (0.95, 0.82, 0.8, 200, 80), (0.85, 0.08, 0.55, 120, 70)] if not tall else
             [(0.0, 0.15, 0.9, 20, 90), (1.0, 0.7, 0.85, 190, 85), (0.6, 1.02, 0.6, 250, 70)])
    for i, (fx, fy, fr, start, sweep) in enumerate(specs):
        r = fr * min(W, H)
        rect = sk.Rect.MakeXYWH(fx * W - r, fy * H - r, 2 * r, 2 * r)
        c.drawArc(rect, start + t * (9 + 4 * i) * (-1) ** i, sweep, False, _p(accent, alpha, 2.4))

# ───────────────────────── counter pill ─────────────────────────

def _money(price):
    m = re.search(r"([^\d\-]*)([\d,]*\.?\d+)(.*)", price)
    if not m:
        return "", 0.0, 0, ""
    pre, num, post = m.group(1), m.group(2).replace(",", ""), m.group(3)
    dec = len(num.split(".")[1]) if "." in num else 0
    return pre, float(num), dec, post


def counter(c, t, x, y, price, start, label_fn, green="1FB45A", align=0.0, scale=1.0):
    """White pill with a green check and '+$49.00' counting up from zero starting at `start`."""
    if t < start:
        return
    pre, val, dec, post = _money(price)
    k = _out4(t, start + 0.08, start + 0.75)
    txt = f"+{pre}{val * k:,.{dec}f}{post}"
    full = f"+{pre}{val:,.{dec}f}{post}"
    pop = 1 + 0.12 * math.exp(-((t - start - 0.16) / 0.06) ** 2) - 0.12 * (1 - _out4(t, start, start + 0.18))
    w = 60 + 34 * len(full)
    c.save(); c.translate(x + (w / 2) * (1 - 2 * align) * scale, y); c.scale(scale * pop, scale * pop)
    c.drawRoundRect(sk.Rect.MakeXYWH(-w / 2, -48 + 12, w, 96), 48, 48, _p("161616", 0.12, blur=14))
    c.drawRoundRect(sk.Rect.MakeXYWH(-w / 2, -48, w, 96), 48, 48, _p("FFFFFF"))
    c.drawCircle(-w / 2 + 50, 0, 27, _p(green))
    ck = sk.Path(); ck.moveTo(-w / 2 + 38, 1); ck.lineTo(-w / 2 + 47, 11); ck.lineTo(-w / 2 + 63, -9)
    c.drawPath(ck, _p("FFFFFF", 1, 6))
    label_fn(c, txt, -w / 2 + 92, 20, 56, w - 110, align=0)
    c.restore()

# ───────────────────────── 3D coin ─────────────────────────

def coin(c, x, y, R, spin, tilt, accent, mark_fn, light=1.0):
    """Embossed coin seen at rotation `spin` (radians, about the vertical axis) and `tilt` (degrees).
    A ridged edge, a chrome rim with a highlight that moves with the spin, an accent face with the mark raised."""
    cs = math.cos(spin)
    sx = max(0.04, abs(cs))
    T = R * 0.17
    dx = T * math.sin(spin)
    rim_dark = _hexmix("8E9399", "000000", 0.15)
    c.save(); c.translate(x, y); c.rotate(tilt)
    # soft shadow
    c.drawOval(sk.Rect.MakeXYWH(-R * sx - abs(dx) * 0.5, R * 0.86, 2 * R * sx + abs(dx), R * 0.3), _p("161616", 0.18, blur=R * 0.12))
    # edge: stacked slices with alternating shades read as reeding
    n = 14
    for j in range(n + 1):
        f = j / n
        shade = _hexmix(rim_dark, "D9DCE0", 0.35 + 0.35 * (j % 2)) if 0 < j < n else rim_dark
        c.save(); c.translate(-dx / 2 + dx * f, 0); c.scale(sx, 1)
        c.drawCircle(0, 0, R, _p(shade))
        c.restore()
    # front face
    c.save(); c.translate(dx / 2, 0); c.scale(sx, 1)
    if cs < 0:
        c.scale(-1, 1)
    hl = 0.5 + 0.5 * math.sin(spin * 2 + 0.6)
    pts = [sk.Point(-R, -R), sk.Point(R, R)]
    cols = [0xFFF7F8F9, 0xFF9AA0A6, 0xFFFFFFFF, 0xFF8C9298, 0xFFE9ECEE]
    pos = [0.0, 0.25 + 0.2 * hl, 0.5 + 0.1 * hl, 0.75, 1.0]
    rim = sk.Paint(AntiAlias=True)
    rim.setShader(sk.GradientShader.MakeLinear(pts, cols, pos))
    c.drawCircle(0, 0, R, rim)
    a = int(accent, 16)
    lighter = int(_hexmix(accent, "FFFFFF", 0.28), 16)
    darker = int(_hexmix(accent, "000000", 0.28), 16)
    face = sk.Paint(AntiAlias=True)
    face.setShader(sk.GradientShader.MakeRadial(sk.Point(-R * 0.25, -R * 0.3), R * 1.1,
                                                [0xFF000000 | lighter, 0xFF000000 | a, 0xFF000000 | darker], [0.0, 0.55, 1.0]))
    c.drawCircle(0, 0, R * 0.8, face)
    c.drawCircle(0, 0, R * 0.8, _p("000000", 0.25, R * 0.025))
    c.drawCircle(0, 0, R * 0.74, _p("FFFFFF", 0.35, R * 0.012))
    # raised mark: dark offset, chrome body, thin highlight
    mark_fn(c, R * 0.05, R * 0.06, R * 0.46, _p(_hexmix(accent, "000000", 0.45), 0.85))
    body = sk.Paint(AntiAlias=True)
    body.setShader(sk.GradientShader.MakeLinear([sk.Point(-R * 0.5, -R * 0.5), sk.Point(R * 0.5, R * 0.5)],
                                                [0xFFFFFFFF, 0xFFC9CED3, 0xFFFFFFFF], [0.0, 0.5 + 0.3 * (hl - 0.5), 1.0]))
    mark_fn(c, 0, 0, R * 0.46, body)
    # glint sweeping across the face
    g = sk.Paint(AntiAlias=True)
    gx = -R + 2 * R * hl
    g.setShader(sk.GradientShader.MakeLinear([sk.Point(gx - R * 0.35, -R), sk.Point(gx + R * 0.35, R)],
                                             [0x00FFFFFF, 0x66FFFFFF, 0x00FFFFFF], [0.0, 0.5, 1.0]))
    c.drawCircle(0, 0, R * 0.98, g)
    c.restore()
    c.restore()


def coin_flight(c, t, start, end, frm, to, R0, R1, accent, mark_fn):
    """The hero coin: rises from `frm`, grows toward camera at `to`, spinning down to face front."""
    if not start < t < end + 0.4:
        return
    u = _clamp((t - start) / (end - start))
    e = 1 - (1 - u) ** 3
    x = frm[0] + (to[0] - frm[0]) * e
    y = frm[1] + (to[1] - frm[1]) * e - 160 * math.sin(math.pi * min(1, u * 1.2))
    R = R0 + (R1 - R0) * e
    spin = (1 - e) * 4.2 * math.pi
    fade = 1 - _smooth(t, end, end + 0.35)
    if fade <= 0:
        return
    c.saveLayerAlpha(None, round(255 * fade))
    coin(c, x, y, R, spin, -12 * (1 - e) + 4 * math.sin(t * 2), accent, mark_fn)
    c.restore()


def mini_coins(c, t, start, origin, accent, mark_fn, n=7, seed=3):
    """Small coins thrown out with the confetti (simple ballistic arcs, fast spin)."""
    if t < start:
        return
    import random
    rnd = random.Random(seed)
    for i in range(n):
        dt = t - start - 0.03 * i
        if dt <= 0 or dt > 1.6:
            continue
        side = -1 if i % 2 else 1
        vx = rnd.uniform(240, 640) * side
        vy = -rnd.uniform(700, 1150)
        x = origin[0] + side * 330 + vx * dt  # launch beside the receipt so the amount stays readable
        y = origin[1] + vy * dt + 0.5 * 1500 * dt * dt
        R = rnd.uniform(34, 58) * _out4(dt, 0, 0.12)
        coin(c, x, y, R, dt * rnd.uniform(9, 16) + i, rnd.uniform(-25, 25), accent, mark_fn)
