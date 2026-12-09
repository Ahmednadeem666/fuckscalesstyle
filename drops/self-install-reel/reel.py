#!/usr/bin/env python3
"""reel.py: the free half of the self-install reel.

Everything here runs on your own computer and costs $0. The paid half
(step photos and clips) is done by Claude with a video/image tool, and every
paid call is logged with `reel.py cost log` so the receipt is real.

  prep     real job photos  -> photos/01.png ... + sheet + starter plan.json
  sheet    contact sheet of photos, or of a video (frames per second)
  crop     close-up cut out of a wide photo (exact, free) + its box
  paste    put an edited close-up back into the wide photo at the same box
  cost     estimate | log | receipt
  check    does each clip start on its start photo, end on its end photo,
           and move without jumps, dead time or a crossfade?
  hook     the 2-line hook box as a transparent PNG
  music    a free music bed made on your computer (no licence needed)
  stitch   clips -> reel.mp4 (1080x1920, 30 fps) + cover.jpg
  compare  side by side: the reel you copied vs yours, with labels

Needs: Python 3.9+, Pillow, numpy, ffmpeg + ffprobe on PATH.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
except ImportError:  # pragma: no cover
    sys.exit("reel.py needs Pillow and numpy:  python3 -m pip install pillow numpy")

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_XB = os.path.join(HERE, "assets", "fonts", "Montserrat-ExtraBold.ttf")
FONT_B = os.path.join(HERE, "assets", "fonts", "Montserrat-Bold.ttf")
W, H, FPS = 1080, 1920, 30
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".tif", ".tiff")


# ───────────────────────── helpers ─────────────────────────

def die(msg):
    sys.exit("reel.py: " + msg)


def need(tool):
    if not shutil.which(tool):
        die(f"{tool} not found. Install ffmpeg (it includes ffprobe) and try again.")


def run(cmd, quiet=True):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        die("command failed:\n  " + " ".join(cmd) + "\n" + (p.stderr or "")[-2000:])
    return p.stdout


def probe(path):
    need("ffprobe")
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
               "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets:format=duration",
               "-of", "json", path])
    j = json.loads(out)
    s = j["streams"][0]
    num, den = (s.get("r_frame_rate") or "30/1").split("/")
    return {"w": int(s["width"]), "h": int(s["height"]), "fps": float(num) / float(den or 1),
            "frames": int(s.get("nb_read_packets") or 0), "dur": float(j["format"].get("duration") or 0)}


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def fit_916(im, focus_x=0.5, focus_y=0.5, size=(W, H)):
    """Cover-crop to 9:16 around a focus point, then resize."""
    tw, th = size
    sw, sh = im.size
    target = tw / th
    if sw / sh > target:          # too wide: crop width
        cw, ch = int(round(sh * target)), sh
    else:                         # too tall: crop height
        cw, ch = sw, int(round(sw / target))
    x = int(round((sw - cw) * min(max(focus_x, 0), 1)))
    y = int(round((sh - ch) * min(max(focus_y, 0), 1)))
    return im.crop((x, y, x + cw, y + ch)).resize(size, Image.LANCZOS)


def load_rgb(path):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    return im.convert("RGB")


def frames_of(video, size=(144, 256), every=1):
    """Decode a video to small grayscale float arrays (fast enough for checks)."""
    need("ffmpeg")
    w, h = size
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf",
                        f"select='not(mod(n\\,{every}))',scale={w}:{h}:force_original_aspect_ratio=increase:flags=area,crop={w}:{h},format=gray",
                        "-vsync", "0", "-f", "rawvideo", "-"], capture_output=True)
    if p.returncode != 0:
        die("could not read " + video + "\n" + p.stderr.decode()[-800:])
    buf = np.frombuffer(p.stdout, dtype=np.uint8)
    n = buf.size // (w * h)
    return buf[: n * w * h].reshape(n, h, w).astype(np.float32) / 255.0


def gray_small(img_path, size=(144, 256)):
    im = fit_916(load_rgb(img_path), size=size).convert("L")
    return np.asarray(im, dtype=np.float32) / 255.0


def diff(a, b):
    return float(np.mean(np.abs(a - b)))


def plan_load(path):
    with open(path) as f:
        p = json.load(f)
    p["_dir"] = os.path.dirname(os.path.abspath(path))
    return p


def rel(plan, p):
    return p if os.path.isabs(p) else os.path.join(plan["_dir"], p)


# ───────────────────────── prep ─────────────────────────

def cmd_prep(a):
    files = [f for f in glob.glob(os.path.join(os.path.expanduser(a.src), "*")) if f.lower().endswith(IMG_EXT)]
    if not files:
        die("no photos found in " + a.src)
    if a.order == "time":
        def taken(f):
            try:
                ex = Image.open(f).getexif()
                t = ex.get(36867) or ex.get(306)
                return _dt.datetime.strptime(t, "%Y:%m:%d %H:%M:%S").timestamp() if t else os.path.getmtime(f)
            except Exception:
                return os.path.getmtime(f)
        files.sort(key=taken)
    else:
        files.sort(key=lambda f: [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", os.path.basename(f))])
    out = os.path.expanduser(a.out)
    os.makedirs(os.path.join(out, "photos"), exist_ok=True)
    steps = []
    for i, f in enumerate(files, 1):
        dst = os.path.join(out, "photos", f"{i:02d}.png")
        fit_916(load_rgb(f), a.focus_x, a.focus_y).save(dst)
        steps.append({"photo": f"photos/{i:02d}.png", "what": f"from {os.path.basename(f)}"})
    clips = [{"from": i, "to": i + 1, "seconds": 5, "prompt": ""} for i in range(len(steps) - 1)]
    plan = {"job": a.job or "", "hook": ["How to install", "A ___"], "hook_seconds": 3.0, "cover_at": 0.5,
            "music": "synth", "steps": steps, "clips": clips, "hold_end": 1.0}
    pp = os.path.join(out, "plan.json")
    if os.path.exists(pp) and not a.force:
        print("plan.json already exists, left it alone (use --force to overwrite)")
    else:
        with open(pp, "w") as f:
            json.dump(plan, f, indent=2)
    make_sheet([os.path.join(out, s["photo"]) for s in steps], os.path.join(out, "photos_sheet.jpg"), 480, 8, True)
    print(f"{len(steps)} photos -> {out}/photos/  sheet: photos_sheet.jpg  plan: plan.json ({len(clips)} clips)")


# ───────────────────────── sheet ─────────────────────────

def make_sheet(paths, out, height=360, cols=8, numbers=True):
    ims = [load_rgb(p) for p in paths]
    ims = [im.resize((max(1, int(im.width * height / im.height)), height), Image.LANCZOS) for im in ims]
    cw = max(im.width for im in ims)
    rows = math.ceil(len(ims) / cols)
    gap = 8
    sheet = Image.new("RGB", (cols * (cw + gap) + gap, rows * (height + gap) + gap), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    f = font(FONT_XB, max(14, height // 12))
    for i, im in enumerate(ims):
        x = gap + (i % cols) * (cw + gap)
        y = gap + (i // cols) * (height + gap)
        sheet.paste(im, (x, y))
        if numbers:
            t = f"{i + 1:02d}"
            bb = d.textbbox((0, 0), t, font=f)
            d.rounded_rectangle((x + 6, y + 6, x + 18 + bb[2], y + 14 + bb[3]), 6, fill=(0, 0, 0))
            d.text((x + 12, y + 8), t, font=f, fill=(255, 255, 255))
    sheet.save(out, quality=90)
    return out


def cmd_sheet(a):
    if len(a.inputs) == 1 and a.inputs[0].lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
        need("ffmpeg")
        tmp = tempfile.mkdtemp()
        run(["ffmpeg", "-v", "error", "-i", a.inputs[0], "-vf", f"fps={a.fps},scale=-2:{a.height}",
             os.path.join(tmp, "f_%04d.png")])
        paths = sorted(glob.glob(os.path.join(tmp, "f_*.png")))
    else:
        paths = []
        for p in a.inputs:
            paths += sorted(glob.glob(os.path.expanduser(p)))
    if not paths:
        die("nothing to put on the sheet")
    print(make_sheet(paths, a.out, a.height, a.cols))


# ───────────────────────── crop / paste ─────────────────────────

def cmd_crop(a):
    im = load_rgb(a.src)
    sw, sh = im.size
    cw = int(round(sw * a.width))
    ch = int(round(cw * 16 / 9))
    if ch > sh:
        ch = sh
        cw = int(round(ch * 9 / 16))
    cx = a.cx * sw
    top = a.top * sh if a.top is not None else (a.cy * sh - ch / 2)
    x0 = int(round(min(max(cx - cw / 2, 0), sw - cw)))
    y0 = int(round(min(max(top, 0), sh - ch)))
    box = [x0, y0, x0 + cw, y0 + ch]
    im.crop(box).resize((sw, sh), Image.LANCZOS).save(a.out)
    side = os.path.splitext(a.out)[0] + ".box.json"
    with open(side, "w") as f:
        json.dump({"from": os.path.abspath(a.src), "box": box, "size": [sw, sh]}, f)
    print(f"close-up {a.out}  (box {box} of {sw}x{sh}, {cw / sw:.0%} of the width)  box saved: {side}")


def cmd_paste(a):
    close = load_rgb(a.closeup)
    wide = load_rgb(a.into)
    box_file = a.box or os.path.splitext(a.closeup)[0] + ".box.json"
    if not os.path.exists(box_file):
        die("no box file. Pass --box, or crop with reel.py crop first (it writes <name>.box.json)")
    with open(box_file) as f:
        b = json.load(f)
    x0, y0, x1, y1 = b["box"]
    sx, sy = wide.width / b["size"][0], wide.height / b["size"][1]
    x0, y0, x1, y1 = int(x0 * sx), int(y0 * sy), int(x1 * sx), int(y1 * sy)
    piece = close.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    feather = max(2, int(min(piece.size) * a.feather))
    mask = Image.new("L", piece.size, 0)
    ImageDraw.Draw(mask).rectangle((feather, feather, piece.width - feather, piece.height - feather), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(feather / 2))
    out = wide.copy()
    out.paste(piece, (x0, y0), mask)
    out.save(a.out)
    print(f"pasted into {a.out} at {[x0, y0, x1, y1]} (soft edge {feather}px)")


# ───────────────────────── cost ─────────────────────────

def ledger_path(a):
    return os.path.expanduser(a.ledger) if a.ledger else "ledger.jsonl"


def cmd_cost(a):
    if a.action == "estimate":
        rows = [
            ("first photo (generated)", a.first_photo, a.first_photo_credits),
            ("step photo edits", a.edits, a.edit_credits),
            ("redone photos", a.photo_redos, a.edit_credits),
            ("previews", a.previews, a.preview_credits),
            ("full clips", a.clips, a.clip_credits),
            ("redone clips", a.clip_redos, a.clip_credits),
        ]
        total = 0.0
        print(f"{'item':26} {'count':>5} {'each':>8} {'credits':>9}")
        for name, n, each in rows:
            if n:
                total += n * each
                print(f"{name:26} {n:>5} {each:>8g} {n * each:>9g}")
        print(f"{'TOTAL':26} {'':>5} {'':>8} {total:>9g} credits", end="")
        if a.usd_per_credit:
            print(f"  ≈ ${total * a.usd_per_credit:.2f}  (at ${a.usd_per_credit}/credit)")
        else:
            print("  (add --usd-per-credit for dollars)")
        return
    if a.action == "log":
        line = {"t": _dt.datetime.now().isoformat(timespec="seconds"), "what": a.what, "credits": a.credits,
                "usd": a.usd, "model": a.model, "job": a.job}
        with open(ledger_path(a), "a") as f:
            f.write(json.dumps({k: v for k, v in line.items() if v is not None}) + "\n")
        print("logged:", line["what"], a.credits if a.credits is not None else "", "credits")
        return
    # receipt
    p = ledger_path(a)
    if not os.path.exists(p):
        die("no ledger at " + p)
    items = [json.loads(l) for l in open(p) if l.strip()]
    cr = sum(float(i.get("credits") or 0) for i in items)
    usd = sum(float(i.get("usd") or 0) for i in items)
    groups = {}
    for i in items:
        k = re.sub(r"\s*\d+$", "", i.get("what", "other"))
        g = groups.setdefault(k, [0, 0.0])
        g[0] += 1
        g[1] += float(i.get("credits") or 0)
    print(f"{'what':26} {'calls':>5} {'credits':>9}")
    for k, (n, c) in groups.items():
        print(f"{k:26} {n:>5} {c:>9g}")
    msg = f"TOTAL {len(items)} paid calls, {cr:g} credits"
    if a.usd_per_credit:
        usd += cr * a.usd_per_credit
    if usd:
        msg += f" ≈ ${usd:.2f}"
    print(msg)
    out = os.path.join(os.path.dirname(os.path.abspath(p)), "cost.json")
    with open(out, "w") as f:
        json.dump({"calls": len(items), "credits": cr, "usd": round(usd, 2) if usd else None, "by": groups}, f, indent=1)
    print("receipt:", out)


# ───────────────────────── check ─────────────────────────

def check_clip(clip, start=None, end=None):
    fr = frames_of(clip)
    if len(fr) < 4:
        return {"clip": clip, "verdict": "FAIL", "notes": ["fewer than 4 frames"]}
    notes, verdict = [], "PASS"
    res = {"clip": os.path.basename(clip), "frames": len(fr)}
    motion = np.array([diff(fr[i], fr[i + 1]) for i in range(len(fr) - 1)])
    med = float(np.median(motion)) if len(motion) else 0.0
    if start:
        s = gray_small(start)
        res["start_off"] = round(diff(fr[0], s), 4)
        if res["start_off"] > 0.08:
            notes.append(f"first frame doesn't match the start photo (off {res['start_off']:.3f})")
            verdict = "FAIL"
        elif res["start_off"] > 0.05:
            notes.append(f"first frame is close but not exact (off {res['start_off']:.3f})")
            verdict = "WARN"
    if end:
        e = gray_small(end)
        res["end_off"] = round(diff(fr[-1], e), 4)
        if res["end_off"] > 0.08:
            notes.append(f"last frame doesn't land on the end photo (off {res['end_off']:.3f})")
            verdict = "FAIL"
        elif res["end_off"] > 0.05:
            notes.append(f"last frame is close but not exact (off {res['end_off']:.3f})")
            verdict = verdict if verdict == "FAIL" else "WARN"
        # crossfade: middle frame looks like a blend of start and end, not like a real in-between
        if start:
            mid = fr[len(fr) // 2]
            blend = 0.5 * (gray_small(start) + e)
            d_blend, d_s, d_e = diff(mid, blend), diff(mid, gray_small(start)), diff(mid, e)
            res["crossfade_score"] = round(min(d_s, d_e) - d_blend, 4)
            if d_blend < 0.6 * min(d_s, d_e) and d_blend < 0.03:
                notes.append("looks like a crossfade (the middle is a see-through mix of both photos), not real motion")
                verdict = "FAIL"
    # jumps: a frame change far above the clip's typical motion
    if len(motion) > 3:
        thr = max(0.06, med * 6)
        jumps = [i + 1 for i, m in enumerate(motion) if m > thr]
        if jumps:
            notes.append(f"sudden jump at frame(s) {jumps[:6]}")
            verdict = "FAIL" if len(jumps) > 1 else (verdict if verdict == "FAIL" else "WARN")
        res["jumps"] = jumps
    # dead time: long runs with almost no change (hold at the end is fine)
    # dead time: compare frames ~0.25 s apart, so slow small moves (a screw turning) still count as motion
    fps = probe(clip)["fps"] or FPS
    k = max(1, int(round(fps * 0.25)))
    changed = np.array([float(np.mean(np.abs(fr[i] - fr[i + k]) > 0.035)) for i in range(len(fr) - k)])
    still = changed < 0.0003
    tail = int(fps * 0.6)                      # a short hold at the very end is fine
    still = still[: max(0, len(still) - tail)]
    run_len, longest, at = 0, 0, 0
    for i, sflag in enumerate(still):
        run_len = run_len + 1 if sflag else 0
        if run_len > longest:
            longest, at = run_len, i - run_len + 1
    longest += k if longest else 0
    res["longest_still_s"] = round(longest / fps, 2)
    if longest > fps * 1.2:
        notes.append(f"nothing moves for {longest / fps:.1f}s from {at / fps:.1f}s (trim it)")
        verdict = verdict if verdict == "FAIL" else "WARN"
    res["verdict"], res["notes"] = verdict, notes or ["ok"]
    return res


def cmd_check(a):
    results = []
    if a.plan:
        plan = plan_load(a.plan)
        for i, c in enumerate(plan["clips"]):
            path = rel(plan, c.get("file") or f"clips/{i + 1:02d}.mp4")
            if not os.path.exists(path):
                results.append({"clip": os.path.basename(path), "verdict": "MISSING", "notes": ["not made yet"]})
                continue
            results.append(check_clip(path, rel(plan, plan["steps"][c["from"]]["photo"]),
                                      rel(plan, plan["steps"][c["to"]]["photo"])))
    else:
        if not a.clip:
            die("give a clip, or --plan plan.json")
        results.append(check_clip(a.clip, a.start, a.end))
    for r in results:
        print(f"{r['verdict']:7} {r['clip']:14} " + "; ".join(r["notes"]))
    if a.json:
        with open(a.json, "w") as f:
            json.dump(results, f, indent=1)
    bad = [r for r in results if r["verdict"] in ("FAIL", "MISSING")]
    print(f"\n{len(results) - len(bad)}/{len(results)} clips usable")


# ───────────────────────── hook ─────────────────────────

def hook_png(lines, out, style="dark", width=W):
    big = font(FONT_XB, 74)
    pad_x, pad_y, gap, radius = 34, 20, 0, 18
    fg, bg = ((255, 255, 255), (0, 0, 0)) if style == "dark" else ((0, 0, 0), (255, 255, 255))
    tmp = Image.new("RGBA", (10, 10))
    d = ImageDraw.Draw(tmp)
    boxes = []
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=big)
        boxes.append((bb[2] - bb[0], bb[3] - bb[1], bb))
    total_h = sum(b[1] + 2 * pad_y for b in boxes) + gap * (len(lines) - 1)
    img = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = int(H * 0.30) - total_h // 2
    rects = []
    for ln, (tw, th, bb) in zip(lines, boxes):
        bw, bh = tw + 2 * pad_x, th + 2 * pad_y
        x = (width - bw) // 2
        rects.append((x, y, x + bw, y + bh, ln, bb))
        y += bh + gap
    for x0, y0, x1, y1, ln, bb in rects:   # boxes first so they merge into one shape
        d.rounded_rectangle((x0, y0, x1, y1), radius, fill=bg + (255,))
    for x0, y0, x1, y1, ln, bb in rects:
        d.text((x0 + pad_x - bb[0], y0 + pad_y - bb[1]), ln, font=big, fill=fg + (255,))
    img.save(out)
    return out


def cmd_hook(a):
    print(hook_png(a.lines, a.out, a.style))


# ───────────────────────── music ─────────────────────────

def synth_music(out, seconds=40.0, bpm=96, seed=7, sr=44100):
    """A simple lo-fi hip-hop bed: kick, snare, hats, a 4-chord pad and a bass. Royalty free by construction."""
    rng = np.random.default_rng(seed)
    n = int(seconds * sr)
    mix = np.zeros(n, dtype=np.float64)
    beat = 60.0 / bpm
    def env(length, attack=0.005, decay=0.25):
        x = np.arange(int(length * sr)) / sr
        e = np.minimum(1, x / attack) * np.exp(-x / decay)
        return e
    def place(sig, at):
        i = int(at * sr)
        if i >= n:
            return
        j = min(n, i + len(sig))
        mix[i:j] += sig[: j - i]
    # drums
    kl = 0.35
    kx = np.arange(int(kl * sr)) / sr
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-kx * 30)) * kx) * np.exp(-kx * 9) * 0.9
    snare = (rng.standard_normal(int(0.25 * sr)) * env(0.25, 0.001, 0.07) * 0.35
             + np.sin(2 * np.pi * 190 * np.arange(int(0.25 * sr)) / sr) * env(0.25, 0.001, 0.05) * 0.25)
    hat_noise = rng.standard_normal(int(0.06 * sr))
    hat = np.diff(hat_noise, prepend=0) * env(0.06, 0.001, 0.015) * 0.12
    bars = int(seconds / (4 * beat)) + 1
    for b in range(bars):
        t0 = b * 4 * beat
        for k in (0, 2.5):
            place(kick, t0 + k * beat)
        if b % 2 == 1:
            place(kick, t0 + 3.25 * beat)
        for s in (1, 3):
            place(snare, t0 + s * beat)
        for h in range(8):
            swing = 0.06 * beat if h % 2 else 0
            place(hat * (0.6 + 0.4 * (h % 2 == 0)), t0 + h * beat / 2 + swing)
    # chords: Am7 - Fmaj7 - Cmaj7 - G (one bar each)
    chords = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 66]]
    roots = [45, 41, 48, 43]
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    for b in range(bars):
        t0, L = b * 4 * beat, 4 * beat
        x = np.arange(int(L * sr)) / sr
        e = np.minimum(1, x / 0.08) * np.minimum(1, (L - x) / 0.2)
        pad = sum(np.sin(2 * np.pi * hz(m) * x + 0.3 * np.sin(2 * np.pi * 0.5 * x)) for m in chords[b % 4])
        place(pad * e * 0.045, t0)
        bx = np.arange(int(beat * 1.5 * sr)) / sr
        bass = np.sin(2 * np.pi * hz(roots[b % 4]) * bx) * np.exp(-bx * 2.5) * 0.35
        place(bass, t0)
        place(bass * 0.7, t0 + 2.5 * beat)
    # gentle low-pass (one-pole) for warmth, fades, normalise
    y = np.convolve(mix, np.ones(6) / 6, mode="same") + mix * 0.25
    fade = int(1.5 * sr)
    y[:int(0.05 * sr)] *= np.linspace(0, 1, int(0.05 * sr))
    y[-fade:] *= np.linspace(1, 0, fade)
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.8
    pcm = (np.stack([y, y], axis=1) * 32767).astype(np.int16)
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return out


def cmd_music(a):
    print(synth_music(a.out, a.seconds, a.bpm, a.seed))


# ───────────────────────── stitch ─────────────────────────

def cmd_stitch(a):
    need("ffmpeg")
    plan = plan_load(a.plan)
    d = plan["_dir"]
    work = os.path.join(d, "_stitch")
    os.makedirs(work, exist_ok=True)
    parts = []
    n = len(plan["clips"])
    for i, c in enumerate(plan["clips"]):
        src = rel(plan, c.get("file") or f"clips/{i + 1:02d}.mp4")
        if not os.path.exists(src):
            die(f"clip {i + 1} missing: {src}")
        info = probe(src)
        t0, t1 = (c.get("trim") or [0, info["dur"]])
        speed = float(c.get("speed") or 1.0)
        vf = [f"trim=start={t0}:end={t1}", "setpts=PTS-STARTPTS"]
        if speed != 1.0:
            vf.append(f"setpts=PTS/{speed}")
        vf += [f"fps={FPS}",
               f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={W}:{H}",
               "unsharp=5:5:0.6:5:5:0.0", "setsar=1"]
        if i > 0:  # the first frame of this clip repeats the last frame of the one before
            vf.append("trim=start_frame=1")
            vf.append("setpts=PTS-STARTPTS")
        hold = float(plan.get("hold_end", 1.0)) if i == n - 1 else 0.0
        if hold:
            vf.append(f"tpad=stop_mode=clone:stop_duration={hold}")
        part = os.path.join(work, f"p{i + 1:02d}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", ",".join(vf),
             "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", part])
        parts.append(part)
    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as f:
        for p in parts:
            f.write(f"file '{p}'\n")
    joined = os.path.join(work, "joined.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    dur = probe(joined)["dur"]

    # hook box
    hook = plan.get("hook") or []
    hook_s = float(plan.get("hook_seconds", 3.0))
    inputs = ["-i", joined]
    fc = []
    vlabel = "[0:v]"
    if hook:
        hp = hook_png(hook, os.path.join(work, "hook.png"), plan.get("hook_style", "dark"))
        inputs += ["-i", hp]
        fc.append(f"[0:v][1:v]overlay=0:0:enable='lt(t,{hook_s})'[v]")
        vlabel = "[v]"
    # music
    music = plan.get("music", "synth")
    if music:
        mpath = synth_music(os.path.join(work, "music.wav"), dur + 1, int(plan.get("bpm", 96))) if music == "synth" else rel(plan, music)
        if not os.path.exists(mpath):
            die("music file not found: " + mpath)
        inputs += ["-stream_loop", "-1", "-i", mpath]
        ai = len([x for x in inputs if x == "-i"]) - 1
        vol = float(plan.get("music_volume", 0.9))
        fc.append(f"[{ai}:a]atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,volume={vol},"
                  f"afade=t=out:st={max(0, dur - 1.5):.3f}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    out = os.path.expanduser(a.out) if a.out else os.path.join(d, "reel.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs
    if fc:
        cmd += ["-filter_complex", ";".join(fc)]
    cmd += ["-map", vlabel if vlabel != "[0:v]" else "0:v"]
    if music:
        cmd += ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
            "-r", str(FPS), "-movflags", "+faststart", "-shortest", out]
    run(cmd)
    cover = os.path.join(os.path.dirname(out), "cover.jpg")
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(float(plan.get("cover_at", 0.5))), "-i", out,
         "-frames:v", "1", "-q:v", "2", cover])
    info = probe(out)
    print(f"reel: {out}  {info['w']}x{info['h']}  {info['dur']:.1f}s  {info['fps']:.0f} fps\ncover: {cover}")
    if not a.keep:
        shutil.rmtree(work, ignore_errors=True)


# ───────────────────────── compare ─────────────────────────

def pill(text, color, fg, out):
    f = font(FONT_XB, 34)
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = d.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + 52, bb[3] - bb[1] + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=color)
    dd.text((26 - bb[0], 15 - bb[1]), text, font=f, fill=fg)
    im.save(out)
    return out, w, h


def cmd_compare(a):
    need("ffmpeg")
    tmp = tempfile.mkdtemp()
    pw, ph = 860, 1530
    left, lw, lh = pill(a.left_label, (255, 255, 255, 255), (0, 0, 0, 255), os.path.join(tmp, "l.png"))
    right, rw, rh = pill(a.right_label, (217, 119, 87, 255), (255, 255, 255, 255), os.path.join(tmp, "r.png"))
    canvas_w, canvas_h = 1920, 1080 if not a.vertical else 1920
    if a.vertical:
        canvas_w = 1080
    if not a.vertical:
        ph = 930
        pw = int(ph * 9 / 16)
        gx = (canvas_w - 2 * pw - 40) // 2
        x1, x2, y = gx, gx + pw + 40, 110
    else:
        pw = 500
        ph = int(pw * 16 / 9)
        x1, x2, y = 30, 550, 300
    lx = x1 + (pw - lw) // 2
    rx = x2 + (pw - rw) // 2
    py = y - lh - 18
    fc = (f"color=c=black:s={canvas_w}x{canvas_h}:r={FPS}[bg];"
          f"[0:v]fps={FPS},scale={pw}:{ph}:force_original_aspect_ratio=increase,crop={pw}:{ph},setsar=1[a];"
          f"[1:v]fps={FPS},scale={pw}:{ph}:force_original_aspect_ratio=increase,crop={pw}:{ph},setsar=1[b];"
          f"[bg][a]overlay={x1}:{y}:shortest=1[t1];[t1][b]overlay={x2}:{y}:shortest=1[t2];"
          f"[t2][2:v]overlay={lx}:{py}[t3];[t3][3:v]overlay={rx}:{py}[v]")
    out = a.out
    run(["ffmpeg", "-v", "error", "-y", "-i", a.original, "-i", a.mine, "-i", left, "-i", right,
         "-filter_complex", fc, "-map", "[v]", "-map", f"{0 if a.audio == 'original' else 1}:a?",
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
         "-movflags", "+faststart", out])
    print(out)


# ───────────────────────── cli ─────────────────────────

def main(argv=None):
    p = argparse.ArgumentParser(prog="reel.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("prep", help="real job photos -> photos/NN.png + sheet + plan.json")
    s.add_argument("src")
    s.add_argument("--out", required=True)
    s.add_argument("--order", choices=["name", "time"], default="name")
    s.add_argument("--focus-x", type=float, default=0.5)
    s.add_argument("--focus-y", type=float, default=0.5)
    s.add_argument("--job")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_prep)

    s = sub.add_parser("sheet", help="contact sheet of photos or a video")
    s.add_argument("inputs", nargs="+")
    s.add_argument("--out", required=True)
    s.add_argument("--height", type=int, default=360)
    s.add_argument("--cols", type=int, default=8)
    s.add_argument("--fps", type=float, default=2)
    s.set_defaults(fn=cmd_sheet)

    s = sub.add_parser("crop", help="close-up cut out of a wide photo")
    s.add_argument("src")
    s.add_argument("--out", required=True)
    s.add_argument("--cx", type=float, default=0.5, help="centre x, 0-1")
    s.add_argument("--cy", type=float, default=0.5, help="centre y, 0-1 (or use --top)")
    s.add_argument("--top", type=float, help="top edge, 0-1")
    s.add_argument("--width", type=float, default=0.5, help="close-up width as a fraction of the photo width")
    s.set_defaults(fn=cmd_crop)

    s = sub.add_parser("paste", help="put an edited close-up back into the wide photo")
    s.add_argument("closeup")
    s.add_argument("--into", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--box", help="box json from crop (default: <closeup>.box.json)")
    s.add_argument("--feather", type=float, default=0.04)
    s.set_defaults(fn=cmd_paste)

    s = sub.add_parser("cost", help="estimate | log | receipt")
    s.add_argument("action", choices=["estimate", "log", "receipt"])
    s.add_argument("--ledger", help="ledger.jsonl path (default ./ledger.jsonl)")
    s.add_argument("--usd-per-credit", type=float)
    s.add_argument("--first-photo", type=int, default=0)
    s.add_argument("--first-photo-credits", type=float, default=1.0)
    s.add_argument("--edits", type=int, default=0)
    s.add_argument("--edit-credits", type=float, default=1.5)
    s.add_argument("--photo-redos", type=int, default=0)
    s.add_argument("--previews", type=int, default=0)
    s.add_argument("--preview-credits", type=float, default=2.0)
    s.add_argument("--clips", type=int, default=0)
    s.add_argument("--clip-credits", type=float, default=2.5)
    s.add_argument("--clip-redos", type=int, default=0)
    s.add_argument("--what")
    s.add_argument("--credits", type=float)
    s.add_argument("--usd", type=float)
    s.add_argument("--model")
    s.add_argument("--job")
    s.set_defaults(fn=cmd_cost)

    s = sub.add_parser("check", help="check clips frame by frame")
    s.add_argument("clip", nargs="?")
    s.add_argument("--start")
    s.add_argument("--end")
    s.add_argument("--plan")
    s.add_argument("--json", help="also write results to this file")
    s.set_defaults(fn=cmd_check)

    s = sub.add_parser("hook", help="hook box PNG")
    s.add_argument("lines", nargs="+")
    s.add_argument("--out", default="hook.png")
    s.add_argument("--style", choices=["dark", "light"], default="dark")
    s.set_defaults(fn=cmd_hook)

    s = sub.add_parser("music", help="free music bed (wav)")
    s.add_argument("--out", default="music.wav")
    s.add_argument("--seconds", type=float, default=40)
    s.add_argument("--bpm", type=int, default=96)
    s.add_argument("--seed", type=int, default=7)
    s.set_defaults(fn=cmd_music)

    s = sub.add_parser("stitch", help="clips -> reel.mp4 + cover.jpg")
    s.add_argument("--plan", required=True)
    s.add_argument("--out")
    s.add_argument("--keep", action="store_true", help="keep the _stitch work folder")
    s.set_defaults(fn=cmd_stitch)

    s = sub.add_parser("compare", help="side by side: original vs yours")
    s.add_argument("original")
    s.add_argument("mine")
    s.add_argument("--out", default="side_by_side.mp4")
    s.add_argument("--left-label", default="Original")
    s.add_argument("--right-label", default="Made with Claude")
    s.add_argument("--audio", choices=["original", "mine"], default="mine")
    s.add_argument("--vertical", action="store_true", help="1080x1920 canvas instead of 1920x1080")
    s.set_defaults(fn=cmd_compare)

    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
