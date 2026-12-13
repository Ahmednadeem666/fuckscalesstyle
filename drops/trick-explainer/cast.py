#!/usr/bin/env python3
"""cast.py: paper-cutout characters for trick explainers.

Flat 2D people (round white heads, dot eyes, simple brows and mouths, flat-colour outfits, black stick
limbs) drawn as transparent PNG sprites. Blender stands them in 3D sets as cutout cards (paperkit.actor).

  python3 cast.py cast.json --out sprites/            render every character x expression x pose listed
  python3 cast.py preview cast.json --out lineup.png  one image with the whole cast (check before Blender)
  python3 cast.py one '{"hair":"bun","hair_color":"#d9772b","glasses":true}' --expr shock --arms hold --out x.png

cast.json:
{
  "manager": {"hair": "cap", "hair_color": "#1d1d22", "outfit": "jacket", "color": "#1f6b45", "tie": "#1d3a6b",
              "brows": "thick", "height": 1.0,
              "sprites": [["smug", "down"], ["neutral", "point"], ["angry", "hips"], ["neutral", "down", "walk1"], ["neutral", "down", "walk2"]]},
  ...
}
Expressions: neutral, talk (open mouth, pair with neutral to lip-flap), smile, grin, smug, angry, shock, worried, sad, think, wink, laugh, blank, sly
Arms: down, point, point_l, hold, hips, shrug, think, wave, cross, phone, carry
Legs: stand, walk1, walk2
Look: center, left, right (eyes shift; add "-flip" in Blender for facing the other way)
Needs: pip install pillow
"""
import argparse, json, math, os, sys
from PIL import Image, ImageDraw

S = 3          # supersample factor
W, H = 520, 1100   # output sprite size (px); the figure stands on the bottom edge
INK = (24, 24, 28, 255)
HEAD_FILL = (250, 250, 246, 255)


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3],)


class Pen:
    def __init__(self):
        self.im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def p(self, x, y):
        return (x * S, y * S)

    def line(self, pts, w=7, c=INK):
        pts = [self.p(*q) for q in pts]
        self.d.line(pts, fill=c, width=int(w * S), joint="curve")
        r = w * S / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=c)

    def ellipse(self, cx, cy, rx, ry, fill=None, outline=INK, w=5):
        self.d.ellipse((self.p(cx - rx, cy - ry) + self.p(cx + rx, cy + ry)), fill=fill, outline=outline, width=int(w * S) if outline else 0)

    def poly(self, pts, fill, outline=INK, w=5):
        pts = [self.p(*q) for q in pts]
        self.d.polygon(pts, fill=fill)
        if outline:
            self.d.line(pts + [pts[0]], fill=outline, width=int(w * S), joint="curve")

    def arc(self, cx, cy, rx, ry, a0, a1, w=5, c=INK):
        self.d.arc((self.p(cx - rx, cy - ry) + self.p(cx + rx, cy + ry)), a0, a1, fill=c, width=int(w * S))

    def rrect(self, x0, y0, x1, y1, r, fill, outline=INK, w=5):
        self.d.rounded_rectangle((self.p(x0, y0) + self.p(x1, y1)), radius=r * S, fill=fill, outline=outline, width=int(w * S) if outline else 0)

    def done(self):
        return self.im.resize((W, H), Image.LANCZOS)


def bezier(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]


# ───────────────────────── face ─────────────────────────

def face(pen, cx, cy, r, expr, look, ch):
    dx = {"left": -0.22, "right": 0.22}.get(look, 0.0) * r
    ex, ey, er = r * 0.34, cy - r * 0.02, r * 0.085
    thick = 7 if ch.get("brows") == "thick" else 5
    # eyes
    for side in (-1, 1):
        x = cx + side * ex + dx
        if expr in ("shock",):
            pen.ellipse(x, ey, er * 2.1, er * 2.3, fill=(255, 255, 255, 255), outline=INK, w=4)
            pen.ellipse(x + dx * 0.15, ey, er * 0.9, er * 0.9, fill=INK, outline=None)
        elif expr in ("laugh",) or (expr == "wink" and side == 1):
            pen.arc(x, ey + er, er * 1.6, er * 1.4, 200, 340, w=5)
        elif expr in ("smug", "sly", "think"):
            pen.line([(x - er * 1.4, ey), (x + er * 1.4, ey)], w=5)
            pen.ellipse(x + er * 0.3, ey + er * 0.6, er * 0.8, er * 0.7, fill=INK, outline=None)
        elif expr == "blank":
            pen.ellipse(x, ey, er * 0.75, er * 0.75, fill=INK, outline=None)
        else:
            pen.ellipse(x, ey, er, er * 1.15, fill=INK, outline=None)
    # brows
    by = ey - r * 0.27
    bw = r * 0.2
    for side in (-1, 1):
        x = cx + side * ex + dx * 0.6
        if expr in ("angry",):
            pen.line([(x - side * bw, by - r * 0.08), (x + side * bw, by + r * 0.06)], w=thick)
        elif expr in ("worried", "sad"):
            pen.line([(x - side * bw, by + r * 0.06), (x + side * bw, by - r * 0.07)], w=thick)
        elif expr in ("shock",):
            pen.arc(x, by - r * 0.08, bw, r * 0.08, 200, 340, w=thick)
        elif expr in ("smug", "sly"):
            yy = by - (r * 0.06 if side == 1 else -r * 0.02)
            pen.line([(x - bw, yy), (x + bw, yy - r * 0.03 * side)], w=thick)
        elif expr == "think":
            yy = by - (r * 0.08 if side == -1 else 0)
            pen.line([(x - bw, yy), (x + bw, yy)], w=thick)
        elif ch.get("brows", "normal") != "none":
            pen.line([(x - bw, by), (x + bw, by - r * 0.02)], w=thick)
    # mouth
    my = cy + r * 0.4
    mx = cx + dx * 0.7
    mw = r * 0.26
    if expr in ("smile", "wink"):
        pen.line(bezier((mx - mw, my - r * 0.03), (mx, my + r * 0.14), (mx + mw, my - r * 0.03)), w=5)
    elif expr in ("grin", "laugh"):
        pts = bezier((mx - mw * 1.25, my - r * 0.06), (mx, my + r * 0.36), (mx + mw * 1.25, my - r * 0.06))
        pen.poly(pts, fill=(40, 22, 26, 255), outline=INK, w=4)
        pen.poly([(mx - mw * 1.05, my - r * 0.03), (mx + mw * 1.05, my - r * 0.03), (mx + mw * 0.9, my + r * 0.05), (mx - mw * 0.9, my + r * 0.05)], fill=(255, 255, 255, 255), outline=None)
    elif expr in ("smug", "sly"):
        pen.line(bezier((mx - mw * 0.9, my + r * 0.02), (mx + mw * 0.2, my + r * 0.04), (mx + mw, my - r * 0.08)), w=5)
    elif expr in ("angry",):
        pen.line(bezier((mx - mw, my + r * 0.06), (mx, my - r * 0.06), (mx + mw, my + r * 0.06)), w=5)
    elif expr in ("sad", "worried"):
        pen.line(bezier((mx - mw * 0.8, my + r * 0.07), (mx, my - r * 0.05), (mx + mw * 0.8, my + r * 0.07)), w=5)
    elif expr == "shock":
        pen.ellipse(mx, my + r * 0.04, r * 0.11, r * 0.15, fill=(40, 22, 26, 255), outline=INK, w=4)
    elif expr == "talk":
        pen.ellipse(mx, my + r * 0.02, r * 0.14, r * 0.09, fill=(40, 22, 26, 255), outline=INK, w=4)
    elif expr == "think":
        pen.line([(mx - mw * 0.5, my + r * 0.03), (mx + mw * 0.6, my - r * 0.01)], w=5)
    else:  # neutral, blank
        pen.line([(mx - mw * 0.6, my), (mx + mw * 0.6, my)], w=5)
    if ch.get("glasses"):
        for side in (-1, 1):
            pen.ellipse(cx + side * ex + dx * 0.8, ey, r * 0.2, r * 0.2, fill=None, outline=INK, w=4)
        pen.line([(cx - ex + r * 0.2 + dx * 0.8, ey), (cx + ex - r * 0.2 + dx * 0.8, ey)], w=4)
    if ch.get("blush"):
        for side in (-1, 1):
            pen.ellipse(cx + side * r * 0.55 + dx * 0.5, cy + r * 0.25, r * 0.12, r * 0.07, fill=(240, 150, 150, 150), outline=None)


def hair(pen, cx, cy, r, style, color, back=False):
    c = hexc(color)
    if style in ("bald", "none"):
        return
    if back:  # parts drawn behind the head
        if style == "long":
            pen.rrect(cx - r * 1.08, cy - r * 0.3, cx + r * 1.08, cy + r * 1.35, r * 0.5, c, w=5)
        if style == "bun":
            pen.ellipse(cx + r * 0.05, cy - r * 1.12, r * 0.42, r * 0.36, fill=c, w=5)
        if style == "bob":
            pen.rrect(cx - r * 1.12, cy - r * 0.6, cx + r * 1.12, cy + r * 0.65, r * 0.45, c, w=5)
        return
    if style == "cap":  # short dark hair cap with a side part
        pts = bezier((cx - r * 1.02, cy - r * 0.05), (cx - r * 0.95, cy - r * 1.35), (cx + r * 0.2, cy - r * 1.06), 20)
        pts += bezier((cx + r * 0.2, cy - r * 1.06), (cx + r * 1.15, cy - r * 0.95), (cx + r * 1.0, cy - r * 0.12), 20)
        pts += bezier((cx + r * 1.0, cy - r * 0.12), (cx + r * 0.55, cy - r * 0.72), (cx - r * 0.15, cy - r * 0.55), 20)
        pts += bezier((cx - r * 0.15, cy - r * 0.55), (cx - r * 0.75, cy - r * 0.5), (cx - r * 1.02, cy - r * 0.05), 20)
        pen.poly(pts, fill=c, w=5)
    elif style in ("bun", "bob", "long"):
        pts = bezier((cx - r * 1.04, cy + r * 0.1), (cx - r * 1.1, cy - r * 1.25), (cx, cy - r * 1.04), 20)
        pts += bezier((cx, cy - r * 1.04), (cx + r * 1.1, cy - r * 1.25), (cx + r * 1.04, cy + r * 0.1), 20)
        pts += bezier((cx + r * 1.04, cy + r * 0.1), (cx + r * 0.8, cy - r * 0.6), (cx + r * 0.05, cy - r * 0.62), 20)
        pts += bezier((cx + r * 0.05, cy - r * 0.62), (cx - r * 0.7, cy - r * 0.5), (cx - r * 1.04, cy + r * 0.1), 20)
        pen.poly(pts, fill=c, w=5)
    elif style == "spiky":
        pts = [(cx - r * 1.0, cy - r * 0.2)]
        for i in range(7):
            a = math.pi * (1 - i / 6)
            pts.append((cx + math.cos(a) * r * 1.25, cy - r * 0.35 - math.sin(a) * r * 0.95))
            if i < 6:
                b = math.pi * (1 - (i + 0.5) / 6)
                pts.append((cx + math.cos(b) * r * 0.9, cy - r * 0.35 - math.sin(b) * r * 0.62))
        pts.append((cx + r * 1.0, cy - r * 0.2))
        pen.poly(pts, fill=c, w=5)
    elif style in ("beanie", "hat"):
        pen.d.chord((pen.p(cx - r * 1.05, cy - r * 1.25) + pen.p(cx + r * 1.05, cy + r * 0.5)), 180, 360, fill=c, outline=INK, width=5 * S)
        pen.rrect(cx - r * 1.12, cy - r * 0.48, cx + r * 1.12, cy - r * 0.26, r * 0.1, shade(c, 0.8), w=5)
        if style == "beanie":
            pen.ellipse(cx, cy - r * 1.2, r * 0.2, r * 0.18, fill=shade(c, 1.15), w=4)
    elif style == "cap_hat":  # baseball cap
        pen.d.chord((pen.p(cx - r * 1.02, cy - r * 1.2) + pen.p(cx + r * 1.02, cy + r * 0.45)), 180, 360, fill=c, outline=INK, width=5 * S)
        pen.poly([(cx - r * 0.2, cy - r * 0.4), (cx + r * 1.5, cy - r * 0.42), (cx + r * 1.4, cy - r * 0.3), (cx - r * 0.2, cy - r * 0.28)], fill=shade(c, 0.85), w=4)


def outfit(pen, cx, top, bot, ch):
    c = hexc(ch.get("color", "#2f6fa8"))
    kind = ch.get("outfit", "shirt")
    sw = ch.get("width", 1.0)
    w0, w1 = 70 * sw, 82 * sw
    if kind == "dress":
        pts = [(cx - w0 * 0.85, top + 8), (cx + w0 * 0.85, top + 8), (cx + w1 * 1.25, bot + 40), (cx - w1 * 1.25, bot + 40)]
        pen.poly(pts, fill=c, w=5)
        return
    if kind == "coat":
        bot += 55
    pts = bezier((cx - w0, top + 30), (cx - w0, top), (cx - w0 * 0.55, top), 8) + bezier((cx + w0 * 0.55, top), (cx + w0, top), (cx + w0, top + 30), 8)
    pts += [(cx + w1, bot), (cx - w1, bot)]
    pen.poly(pts, fill=c, w=5)
    if kind in ("jacket", "coat", "suit"):
        shirt = hexc(ch.get("shirt", "#f4f4f0"))
        pen.poly([(cx - 22, top + 2), (cx + 22, top + 2), (cx, top + 70)], fill=shirt, w=4)
        if ch.get("tie"):
            t = hexc(ch["tie"])
            pen.poly([(cx - 8, top + 10), (cx + 8, top + 10), (cx + 11, top + 95), (cx, top + 110), (cx - 11, top + 95)], fill=t, w=3)
        pen.line([(cx - 22, top + 2), (cx - 4, top + 72)], w=4)
        pen.line([(cx + 22, top + 2), (cx + 4, top + 72)], w=4)
        if ch.get("badge"):
            pen.rrect(cx + 26, top + 40, cx + 58, top + 58, 3, hexc("#f2f2ee"), w=3)
    if kind == "apron":
        pen.rrect(cx - w0 * 0.7, top + 40, cx + w0 * 0.7, bot - 4, 10, hexc(ch.get("apron", "#e8e3d4")), w=4)
    if kind == "hoodie":
        pen.arc(cx, top + 8, 40, 26, 0, 180, w=4)
        pen.rrect(cx - 34, bot - 62, cx + 34, bot - 22, 10, shade(c, 0.88), w=4)
    if ch.get("scarf"):
        s_ = hexc(ch["scarf"])
        pen.rrect(cx - w0 * 0.75, top - 6, cx + w0 * 0.75, top + 22, 10, s_, w=4)
        pen.rrect(cx + 10, top + 10, cx + 36, top + 90, 8, s_, w=4)


ARMS = {
    # (shoulder offsets are added in body()); each arm: list of joint points relative to shoulder, + hand flag
    "down": ([(-8, 110), (-14, 220)], [(8, 110), (14, 220)]),
    "point": ([(-8, 110), (-14, 220)], [(70, 40), (165, 10)]),
    "point_l": ([(-70, 40), (-165, 10)], [(8, 110), (14, 220)]),
    "hold": ([(6, 110), (62, 150)], [(-6, 110), (-62, 150)]),
    "carry": ([(10, 105), (70, 95)], [(-10, 105), (-70, 95)]),
    "hips": ([(-62, 75), (-12, 150)], [(62, 75), (12, 150)]),
    "shrug": ([(-62, 70), (-110, 10)], [(62, 70), (110, 10)]),
    "think": ([(-8, 110), (-14, 220)], [(-30, 95), (-55, -20)]),
    "wave": ([(-8, 110), (-14, 220)], [(70, -10), (90, -110)]),
    "cross": ([(30, 85), (120, 95)], [(-30, 85), (-120, 95)]),
    "phone": ([(-8, 110), (-14, 220)], [(10, 110), (-40, 30)]),
}


def body(pen, ch, expr="neutral", arms="down", legs="stand", look="center"):
    k = ch.get("height", 1.0)
    cx = W / 2
    ground = H - 18
    leg_len = 270 * k
    hip = ground - leg_len
    torso = 240 * k
    top = hip - torso
    r = 118 * ch.get("head", 1.0)
    hcy = top - r * 0.78
    # legs
    lw = 9
    shoe = hexc(ch.get("shoes", "#1c1c20"))
    if legs == "stand":
        L = [(cx - 26, hip), (cx - 30, ground - 10)]; R = [(cx + 26, hip), (cx + 30, ground - 10)]
    elif legs == "walk1":
        L = [(cx - 20, hip), (cx - 70, ground - 10)]; R = [(cx + 20, hip), (cx + 55, ground - 14)]
    else:
        L = [(cx - 20, hip), (cx - 45, ground - 14)]; R = [(cx + 20, hip), (cx + 75, ground - 10)]
    if ch.get("outfit") not in ("dress",) and ch.get("pants"):
        pc = hexc(ch["pants"])
        for a, b in (L, R):
            pen.line([a, b], w=34, c=INK); pen.line([a, b], w=26, c=pc)
    else:
        pen.line(L, w=lw); pen.line(R, w=lw)
    for (a, b), s in ((L, -1), (R, 1)):
        pen.ellipse(b[0] + s * 10, ground - 6, 24, 12, fill=shoe, outline=INK, w=3)
    hair(pen, cx, hcy, r, ch.get("hair", "cap"), ch.get("hair_color", "#1d1d22"), back=True)
    outfit(pen, cx, top, hip + 8, ch)
    # arms (in front of body for hold/cross/hips, behind otherwise looks fine too)
    lsh, rsh = (cx - 62 * ch.get("width", 1.0), top + 26), (cx + 62 * ch.get("width", 1.0), top + 26)
    la, ra = ARMS.get(arms, ARMS["down"])
    for sh, pts in ((lsh, la), (rsh, ra)):
        P = [sh] + [(sh[0] + dx * k, sh[1] + dy * k) for dx, dy in pts]
        pen.line(P, w=8)
        hx, hy = P[-1]
        pen.ellipse(hx, hy, 11, 11, fill=hexc(ch.get("hands", "#f6f2ea")), outline=INK, w=4)
    # neck + head
    pen.line([(cx, top - 4), (cx, top - r * 0.3)], w=10)
    pen.ellipse(cx, hcy, r, r * 1.02, fill=HEAD_FILL, outline=INK, w=6)
    hair(pen, cx, hcy, r, ch.get("hair", "cap"), ch.get("hair_color", "#1d1d22"))
    face(pen, cx, hcy + r * 0.1 if ch.get("hair") in ("cap", "bun", "bob", "long", "spiky") else hcy, r, expr, look, ch)
    return pen


def sprite(ch, expr="neutral", arms="down", legs="stand", look="center"):
    return body(Pen(), ch, expr, arms, legs, look).done()


def name_of(expr, arms="down", legs="stand", look="center"):
    return f"{expr}_{arms}_{legs}_{look}"


def render_cast(cast, out):
    os.makedirs(out, exist_ok=True)
    n = 0
    for who, ch in cast.items():
        d = os.path.join(out, who); os.makedirs(d, exist_ok=True)
        for spec in ch.get("sprites", [["neutral", "down"]]):
            spec = list(spec) + ["stand", "center"][len(spec) - 2:] if len(spec) < 4 else spec
            expr, arms, legs, look = (spec + ["stand", "center"])[:4]
            sprite(ch, expr, arms, legs, look).save(os.path.join(d, name_of(expr, arms, legs, look) + ".png"))
            n += 1
    json.dump(cast, open(os.path.join(out, "cast.json"), "w"), indent=1)
    print(f"{n} sprites -> {out}")


def preview(cast, out, exprs=("neutral", "smug", "shock", "angry", "grin", "worried")):
    tiles = []
    for who, ch in cast.items():
        row = [sprite(ch, e, "down" if i % 2 else "point" if i == 2 else "hold") for i, e in enumerate(exprs)]
        tiles.append(row)
    tw, th = W // 2, H // 2
    sheet = Image.new("RGBA", (tw * len(exprs), th * len(tiles)), (214, 208, 196, 255))
    for y, row in enumerate(tiles):
        for x, im in enumerate(row):
            sheet.alpha_composite(im.resize((tw, th), Image.LANCZOS), (x * tw, y * th))
    sheet.convert("RGB").save(out)
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", help="cast.json path, or 'preview' / 'one'")
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--out", required=True)
    ap.add_argument("--expr", default="neutral"); ap.add_argument("--arms", default="down")
    ap.add_argument("--legs", default="stand"); ap.add_argument("--look", default="center")
    a = ap.parse_args()
    if a.cmd == "preview":
        preview(json.load(open(a.arg)), a.out)
    elif a.cmd == "one":
        sprite(json.loads(a.arg), a.expr, a.arms, a.legs, a.look).save(a.out); print(a.out)
    else:
        render_cast(json.load(open(a.cmd)), a.out)


if __name__ == "__main__":
    main()
