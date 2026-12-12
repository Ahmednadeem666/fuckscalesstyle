#!/usr/bin/env python3
"""edit.py: cut a documentary from a timeline. Part of doc-explainer · @fuckscales

  python3 edit.py build timeline.json            -> film.mp4 next to the timeline (+ cover.jpg)
  python3 edit.py build timeline.json --preview  -> quick 960x540 version for checking
  python3 edit.py sync timeline.json words.json  -> set shot lengths from narration word timings
  python3 edit.py sheet film.mp4 [--every 2]     -> contact sheet, one frame every N seconds
  python3 edit.py music --seconds 90 --out music.wav [--mood tense|calm|dark]

A timeline is a list of shots. Each shot is a still (png/jpg: gets a slow camera move),
a clip (mp4/mov: AI motion, archive footage) or a code shot rendered by gfx/render.cjs.
Needs: Python 3.9+, numpy, Pillow, opencv-python, ffmpeg + ffprobe.
"""
from __future__ import annotations

import argparse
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
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("edit.py needs numpy, Pillow and OpenCV:  python3 -m pip install numpy pillow opencv-python")

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "gfx", "assets", "fonts")
IMG = (".png", ".jpg", ".jpeg", ".webp")

GRADES = {  # ffmpeg filters per look
    "none": "",
    "doc": "eq=contrast=1.07:saturation=0.86:gamma=0.98,colorbalance=rs=-0.02:gs=0.0:bs=0.03:rh=0.03:gh=0.01:bh=-0.02",
    "warm": "eq=contrast=1.06:saturation=0.9,colorbalance=rs=0.04:bs=-0.03:rh=0.05:bh=-0.04",
    "cold": "eq=contrast=1.08:saturation=0.8,colorbalance=rs=-0.04:bs=0.05:rh=-0.02:bh=0.04",
    "bw": "hue=s=0,eq=contrast=1.12:gamma=0.97",
    "archive": "hue=s=0.35,eq=contrast=1.14:brightness=-0.02:gamma=0.95,noise=alls=14:allf=t",
}


def die(m):
    sys.exit("edit.py: " + m)


def run(cmd, inp=None):
    p = subprocess.run(cmd, input=inp, capture_output=True)
    if p.returncode != 0:
        die("ffmpeg failed:\n  " + " ".join(map(str, cmd))[:600] + "\n" + p.stderr.decode(errors="replace")[-1500:])
    return p.stdout.decode(errors="replace")


def need(tool):
    if not shutil.which(tool):
        die(f"{tool} not found: install ffmpeg (it includes ffprobe)")


def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", path])
    j = json.loads(out)
    v = [s for s in j.get("streams", []) if s.get("codec_type") == "video"]
    return {"dur": float(j["format"].get("duration", 0) or 0), "w": v[0]["width"] if v else 0, "h": v[0]["height"] if v else 0,
            "audio": any(s.get("codec_type") == "audio" for s in j.get("streams", []))}


def font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONTS, name), size)
    except OSError:
        return ImageFont.load_default()


def load_tl(path):
    with open(path) as f:
        tl = json.load(f)
    tl["_dir"] = os.path.dirname(os.path.abspath(path))
    return tl


def rel(tl, p):
    return p if os.path.isabs(p) else os.path.join(tl["_dir"], p)


# ───────────────────────── overlays ─────────────────────────

def picture_box(W, H, letterbox):
    if not letterbox:
        return 0, H
    ph = min(H, int(round(W / float(letterbox))))
    top = (H - ph) // 2
    return top, top + ph


def overlay_png(shot, W, H, letterbox, path):
    """Source note, location/date stamp and subtitle for one shot, as a transparent PNG."""
    if not (shot.get("note") or shot.get("stamp")):
        return None
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = min(W, H) / 1080.0
    top, bot = picture_box(W, H, letterbox)
    if shot.get("note"):  # tiny bracketed source, bottom-left of the picture
        f = font("Type.ttf", int(15 * u))
        d.text((int(20 * u), bot - int(30 * u)), shot["note"], font=f, fill=(205, 205, 205, 190))
    if shot.get("stamp"):  # white box, black condensed text: place and date
        f = font("Tag.ttf", int(40 * u))
        txt = shot["stamp"].upper()
        bb = d.textbbox((0, 0), txt, font=f)
        x, y = int(70 * u), bot - int(150 * u)
        pad = int(16 * u)
        d.rectangle((x, y, x + bb[2] - bb[0] + pad * 2, y + bb[3] - bb[1] + pad * 2), fill=(236, 235, 230, 235))
        d.text((x + pad - bb[0], y + pad - bb[1]), txt, font=f, fill=(16, 16, 16, 255))
    im.save(path)
    return path


def wrap_text(d, text, f, maxw):
    out, cur = [], ""
    for w in str(text).split():
        t = (cur + " " + w).strip()
        if d.textbbox((0, 0), t, font=f)[2] > maxw and cur:
            out.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        out.append(cur)
    return out


def ass_time(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass(path, cues, W, H, letterbox):
    """Subtitles in the bottom letterbox bar when they fit (cinema style), else just above it."""
    u = min(W, H) / 1080.0
    top, bot = picture_box(W, H, letterbox)
    size = int(30 * u)
    bar = H - bot
    margin_v = max(int(10 * u), (bar - int(size * 2.6)) // 2) if bar >= size * 2.6 else bar + int(40 * u)
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
            f"Style: S,Inter Medium,{size},&H00F2F2F2,&H00000000,&H80000000,0,1,{max(1, int(2 * u))},0,2,{int(W * 0.11)},{int(W * 0.11)},{margin_v}\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Text\n")
    with open(path, "w") as f:
        f.write(head)
        for a, b, text in cues:
            f.write(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},S,{text}\n")
    return path


# ───────────────────────── segments ─────────────────────────

def still_segment(shot, src, W, H, fps, out, grade_f, fade_in, fade_out, ovl):
    """Slow camera move on a still (Ken Burns) with sub-pixel smooth motion via OpenCV."""
    img = cv2.imread(src, cv2.IMREAD_COLOR)
    if img is None:
        die("cannot read image " + src)
    ih, iw = img.shape[:2]
    base = max(W / iw, H / ih)
    n = max(1, int(round(float(shot["dur"]) * fps)))
    move = shot.get("move", "push")
    amt = float(shot.get("amount", 0.10))
    fx, fy = shot.get("focus", [0.5, 0.5])

    def ease(u):
        return u * u * (3 - 2 * u)

    vf = []
    if grade_f:
        vf.append(grade_f)
    if fade_in:
        vf.append(f"fade=t=in:st=0:d={fade_in}")
    if fade_out:
        vf.append(f"fade=t=out:st={max(0, n / fps - fade_out):.3f}:d={fade_out}")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if ovl:
        cmd += ["-i", ovl, "-filter_complex", f"[0:v]{','.join(vf) or 'null'}[b];[b][1:v]overlay=0:0[v]", "-map", "[v]"]
    elif vf:
        cmd += ["-vf", ",".join(vf)]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for i in range(n):
        u = ease(i / max(1, n - 1))
        z, px, py = 1.0, 0.0, 0.0
        if move == "push":
            z = 1.0 + amt * u
        elif move == "pull":
            z = 1.0 + amt * (1 - u)
        elif move in ("left", "right", "up", "down"):
            z = 1.0 + amt
            s = (u - 0.5) * amt * (1 if move in ("left", "up") else -1)
            if move in ("left", "right"):
                px = s * W
            else:
                py = s * H
        else:  # "none": barely breathing
            z = 1.02 + 0.01 * math.sin(i / fps * 0.6)
        sc = base * z
        cx = iw * fx * sc
        cy = ih * fy * sc
        tx = W / 2 - cx + px  # keep the focus point centred
        ty = H / 2 - cy + py
        # don't show past the image edge
        tx = min(0, max(W - iw * sc, tx))
        ty = min(0, max(H - ih * sc, ty))
        M = np.float32([[sc, 0, tx], [0, sc, ty]])
        frame = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(frame.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode(errors="replace")
    if p.wait() != 0:
        die("still segment failed: " + err[-800:])


def video_segment(shot, src, W, H, fps, out, grade_f, fade_in, fade_out, ovl):
    info = probe(src)
    dur = float(shot["dur"])
    trim = float(shot.get("trim", 0))
    speed = float(shot.get("speed", 1.0))
    vf = [f"trim=start={trim}", "setpts=PTS-STARTPTS"]
    if speed != 1.0:
        vf.append(f"setpts=PTS/{speed}")
    vf += [f"fps={fps}", f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={W}:{H}", "setsar=1",
           f"tpad=stop_mode=clone:stop_duration={dur + 1}", f"trim=duration={dur}", "setpts=PTS-STARTPTS"]
    if grade_f:
        vf.append(grade_f)
    if fade_in:
        vf.append(f"fade=t=in:st=0:d={fade_in}")
    if fade_out:
        vf.append(f"fade=t=out:st={max(0, dur - fade_out):.3f}:d={fade_out}")
    if (info["dur"] - trim) / speed < dur - 0.05:
        print(f"  note: {os.path.basename(src)} is shorter than {dur}s; its last frame is held")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src]
    if ovl:
        cmd += ["-i", ovl, "-filter_complex", f"[0:v]{','.join(vf)}[b];[b][1:v]overlay=0:0[v]", "-map", "[v]"]
    else:
        cmd += ["-vf", ",".join(vf)]
    cmd += ["-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(fps), out]
    run(cmd)


# ───────────────────────── music ─────────────────────────

def synth_music(out, seconds=90.0, mood="tense", seed=3, sr=44100):
    """Documentary underscore made on the spot: low drone, slow pulse, airy pad. Royalty free by construction."""
    rng = np.random.default_rng(seed)
    n = int(seconds * sr)
    t = np.arange(n) / sr
    root = {"tense": 49.0, "dark": 43.65, "calm": 55.0}.get(mood, 49.0)  # G1 / F1 / A1
    y = np.zeros(n)
    # drone: root + fifth, slowly beating
    for mult, amp in ((1, 0.30), (1.5, 0.12), (2, 0.10), (3, 0.04)):
        y += amp * np.sin(2 * np.pi * root * mult * t + 0.4 * np.sin(2 * np.pi * 0.07 * t * mult))
        y += amp * 0.5 * np.sin(2 * np.pi * (root * mult + 0.35) * t)
    # air: filtered noise swells
    noise = rng.standard_normal(n)
    k = np.ones(400) / 400
    air = np.convolve(noise, k, mode="same")
    air *= 0.5 + 0.5 * np.sin(2 * np.pi * t / 11.0 - 1.2)
    y += air * 0.9
    # pulse: a soft low thump every beat (tense: 70 bpm heartbeat)
    if mood != "calm":
        bpm = 70 if mood == "tense" else 56
        beat = 60.0 / bpm
        L = int(0.35 * sr)
        x = np.arange(L) / sr
        thump = np.sin(2 * np.pi * (45 + 40 * np.exp(-x * 25)) * x) * np.exp(-x * 9) * 0.45
        for b in np.arange(0, seconds, beat):
            for off, g in ((0, 1.0), (0.28, 0.55)):  # lub-dub
                i = int((b + off) * sr)
                j = min(n, i + L)
                if i < n:
                    y[i:j] += thump[: j - i] * g
    # high shimmer that comes and goes
    sh = np.sin(2 * np.pi * root * 8 * t) * 0.012 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 17.0))
    y += sh
    fade = int(min(3, seconds / 4) * sr)
    y[:fade] *= np.linspace(0, 1, fade)
    y[-fade:] *= np.linspace(1, 0, fade)
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.7
    pcm = (np.stack([y, np.roll(y, 220)], axis=1) * 32767).astype(np.int16)
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return out


# ───────────────────────── build ─────────────────────────

def cmd_build(a):
    need("ffmpeg")
    tl = load_tl(a.timeline)
    W, H = tl.get("frame", [1920, 1080])
    fps = int(tl.get("fps", 30))
    if a.preview:
        W, H = W // 2, H // 2
    letterbox = tl.get("letterbox", 2.0)
    work = tempfile.mkdtemp(prefix="docedit_")
    segs, total = [], 0.0
    shots = tl["shots"]
    show_subs = tl.get("subtitles", False)
    for i, s in enumerate(shots, 1):
        src = rel(tl, s["src"])
        if not os.path.exists(src):
            die(f"shot {i}: missing file {src}")
        if not s.get("dur"):
            die(f"shot {i}: no dur (run sync, or set dur)")
        shot = dict(s)
        gf = GRADES.get(s.get("grade", tl.get("grade", "doc")), s.get("grade", ""))
        fi = float(s.get("fade_in", 0))
        fo = float(s.get("fade_out", 0))
        ovl = overlay_png(shot, W, H, letterbox, os.path.join(work, f"o{i:03d}.png"))
        out = os.path.join(work, f"s{i:03d}.mp4")
        kind = "still" if src.lower().endswith(IMG) else "video"
        print(f"[{i}/{len(shots)}] {kind:5} {os.path.basename(src)}  {float(s['dur']):.2f}s")
        (still_segment if kind == "still" else video_segment)(shot, src, W, H, fps, out, gf, fi, fo, ovl)
        segs.append(out)
        total += float(s["dur"])
    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as f:
        for p in segs:
            f.write(f"file '{p}'\n")
    joined = os.path.join(work, "joined.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])

    # finish: grain, vignette, letterbox bars
    vf = []
    g = float(tl.get("grain", 0.5))
    if g > 0:
        vf.append(f"noise=alls={int(2 + 7 * g)}:allf=t")
    v = float(tl.get("vignette", 0.35))
    if v > 0:
        vf.append(f"vignette=angle={0.25 + 0.5 * v:.3f}")
    if letterbox:
        top, bot = picture_box(W, H, letterbox)
        if top > 0:
            vf.append(f"drawbox=x=0:y=0:w={W}:h={top}:color=black:t=fill,drawbox=x=0:y={bot}:w={W}:h={H - bot}:color=black:t=fill")
    cues, t0 = [], 0.0
    for s in shots:
        txt = s.get("subtitle") or (s.get("say") if show_subs else None)
        if txt:
            cues.append((t0 + 0.15, t0 + float(s["dur"]) - 0.15, txt))
        t0 += float(s["dur"])
    if cues:
        ass = write_ass(os.path.join(work, "subs.ass"), cues, W, H, letterbox)
        vf.append(f"subtitles={ass}:fontsdir={FONTS}")
    # audio: narration + music, music ducks under the voice
    inputs = ["-i", joined]
    fc = [f"[0:v]{','.join(vf) or 'null'}[v]"]
    amap = None
    vo = tl.get("vo")
    music = tl.get("music")
    if music == "drone" or (isinstance(music, str) and music.startswith("drone:")):
        mood = music.split(":", 1)[1] if ":" in music else "tense"
        music = synth_music(os.path.join(work, "music.wav"), total + 1, mood)
    elif music:
        music = rel(tl, music)
        if not os.path.exists(music):
            die("music file not found: " + music)
    idx = 1
    if vo:
        vo = rel(tl, vo)
        if not os.path.exists(vo):
            die("voiceover not found: " + vo)
        inputs += ["-i", vo]
        vi = idx
        idx += 1
    if music:
        inputs += ["-stream_loop", "-1", "-i", music]
        mi = idx
        idx += 1
    mv = float(tl.get("music_volume", 0.28 if vo else 0.9))
    fade_tail = f"afade=t=out:st={max(0, total - 2.5):.2f}:d=2.5"
    if vo and music:
        fc.append(f"[{vi}:a]aresample=48000,apad,atrim=0:{total:.3f},asplit=2[vo][key]")
        fc.append(f"[{mi}:a]aresample=48000,atrim=0:{total:.3f},volume={mv}[m]")
        fc.append("[m][key]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=450[md]")
        fc.append(f"[vo][md]amix=inputs=2:duration=first:normalize=0,{fade_tail},loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        amap = "[a]"
    elif vo:
        fc.append(f"[{vi}:a]aresample=48000,apad,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        amap = "[a]"
    elif music:
        fc.append(f"[{mi}:a]aresample=48000,atrim=0:{total:.3f},volume={mv},{fade_tail},loudnorm=I=-16:TP=-1.5:LRA=11[a]")
        amap = "[a]"
    out = os.path.abspath(a.out) if a.out else os.path.join(tl["_dir"], "film_preview.mp4" if a.preview else "film.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[v]"]
    if amap:
        cmd += ["-map", amap, "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(tl.get("crf", 20)), "-tune", "grain", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", "-r", str(fps),
            "-t", f"{total:.3f}", "-movflags", "+faststart", out]
    run(cmd)
    cover = os.path.join(os.path.dirname(out), "cover.jpg")
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(tl.get("cover_at", min(3.0, total / 3))), "-i", out, "-frames:v", "1", "-q:v", "2", cover])
    shutil.rmtree(work, ignore_errors=True)
    print(f"film: {out}  {W}x{H}  {total:.1f}s  {len(shots)} shots{'  + narration' if vo else ''}{'  + music' if music else ''}\ncover: {cover}")


# ───────────────────────── sync ─────────────────────────

def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def cmd_sync(a):
    """Give each shot that has a 'say' line the time its line takes in the narration.
    Shots without 'say' right after it keep their own dur and are taken out of that line's time."""
    tl_path = a.timeline
    with open(tl_path) as f:
        tl = json.load(f)
    words = json.load(open(a.words))
    wl = [(norm(w["w"]), float(w["s"]), float(w["e"])) for w in words if norm(w["w"])]
    starts = []
    pos = 0
    for i, s in enumerate(tl["shots"]):
        if not s.get("say"):
            continue
        first = [norm(x) for x in s["say"].split() if norm(x)][:3]
        found = None
        for j in range(pos, len(wl) - len(first) + 1):
            if [w[0] for w in wl[j:j + len(first)]] == first:
                found = j
                break
        if found is None:
            die(f"shot {i + 1}: couldn't find the words '{' '.join(first)}' in the narration after word {pos}")
        starts.append((i, wl[found][1]))
        pos = found + 1
    end_all = wl[-1][2] + float(tl.get("tail", 1.2))
    for k, (i, st) in enumerate(starts):
        nxt = starts[k + 1][1] if k + 1 < len(starts) else end_all
        if k == 0 and st > 0.05:  # lead-in before the first word goes to the first shot
            st = 0.0
        span = nxt - st
        j = i + 1
        extra = 0.0
        while j < len(tl["shots"]) and not tl["shots"][j].get("say"):
            extra += float(tl["shots"][j].get("dur", 2.0))
            j += 1
        tl["shots"][i]["dur"] = round(max(1.0, span - extra), 3)
    with open(tl_path, "w") as f:
        json.dump(tl, f, indent=2, ensure_ascii=False)
    total = sum(float(s.get("dur", 0)) for s in tl["shots"])
    print(f"synced {len(starts)} narrated shots; film length {total:.1f}s (narration ends {wl[-1][2]:.1f}s)")


# ───────────────────────── sheet / music ─────────────────────────

def cmd_sheet(a):
    need("ffmpeg")
    info = probe(a.video)
    n = max(1, int(info["dur"] // a.every))
    cols = 6
    out = a.out or os.path.splitext(a.video)[0] + "_sheet.jpg"
    run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf",
         f"fps=1/{a.every},scale=320:-2,tile={cols}x{math.ceil(n / cols)}:padding=6:color=0x111111", "-frames:v", "1", "-q:v", "3", out])
    print(out)


def cmd_music(a):
    print(synth_music(a.out, a.seconds, a.mood))


def main():
    p = argparse.ArgumentParser(prog="edit.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("timeline")
    b.add_argument("--out")
    b.add_argument("--preview", action="store_true")
    b.set_defaults(fn=cmd_build)
    s = sub.add_parser("sync")
    s.add_argument("timeline")
    s.add_argument("words")
    s.set_defaults(fn=cmd_sync)
    s = sub.add_parser("sheet")
    s.add_argument("video")
    s.add_argument("--every", type=float, default=2.0)
    s.add_argument("--out")
    s.set_defaults(fn=cmd_sheet)
    s = sub.add_parser("music")
    s.add_argument("--seconds", type=float, default=90)
    s.add_argument("--out", default="music.wav")
    s.add_argument("--mood", choices=["tense", "dark", "calm"], default="tense")
    s.set_defaults(fn=cmd_music)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
