---
name: cutaway-build
description: Makes viral 3D "How a [simple thing] becomes [amazing thing]" cutaway shorts in Blender, the 20–70 s vertical videos where the ground (or a wall, or a hull) is sliced open so you watch something get built step by step: a jungle hole that becomes a tunnel network, a backyard pit that becomes a bunker, a cave that becomes a home, a trench that becomes a drain system. Surface world on top, clean soil cross-section below, digging that grows in real time, lamps, smoke, water, arrows and labels, one big word of caption at a time. Writes the script, builds and animates it in Blender, renders and cuts it. Use for "cutaway video", "how X becomes Y", "how it's built underground", "You Made It style 3D", or /cutaway-build.
---

# Cutaway "how it's built" shorts (Blender)

**The format.** A 20–70 s vertical short. The ground is cut open like a cake. The top third of the frame shows the surface (jungle, yard, desert, people walking). Below it is a clean slice of soil where the thing gets built, step by step, in time with a calm narrator:
1. a hole
2. a shaft
3. a tunnel running sideways
4. lamps flick on
5. smoke drifts out through air holes (white arrows)
6. a flood pit fills with water
7. rooms open up: kitchen, beds, storage
8. the entrance hides under a leafy hatch
9. a big pull-back shows the whole network, sometimes with a yellow "100+ KM" label

Captions are one big white word at a time, Title Case, centred. Cuts come every 1.5–2.5 s.

**Why Blender.** The cut has to stay in exactly the same place for the whole video while things grow inside it. AI video can't hold that steady. In Blender every "dig" is just a shape that grows, so it's exact, repeatable and free.

`K` = this skill's folder. Work in `builds/<slug>/` with `build.py`, `shots/`, `audio/`, `words.json`, `edit.json`.

## 0. Setup check (once)
1. **Blender 4.2+** (5.x fine) and the **Scales Blender MCP** (`blender_status`). Fallback: write the build script and run `blender -b -P build.py`.
2. **People (optional but they sell the scale):** `python3 K/fetch_avatars.py list`. This is Microsoft Rocketbox, 115 rigged realistic people under MIT licence, including construction workers, soldiers, firefighters and farmers. Then fetch only the ones you need.
3. `ffmpeg -version`, and `python3 -c "import numpy, scipy"`.

Load the libraries in Blender once per session:
```python
import sys, importlib, os; os.environ["ROCKETBOX"] = os.path.expanduser("~/rocketbox")
sys.path.insert(0, r"K/blender"); import scamkit as sk, cutkit as ck; sk = importlib.reload(sk); ck = importlib.reload(ck)
```
- API: `references/blender.md`.
- A complete working build: `example/build_bunker.py` ("How a jungle hole becomes a hidden underground base"). Read it before the first build.

## 1. Script
- Pick a "how [small thing] becomes [big thing]" transformation. `references/script.md` has the formula and 25 topics.
- Check the real facts with a web search: depths, sizes, how it was actually dug, what each room was for.
- Write 50–150 words, present tense, plain words. **Every line names one new thing that appears**, because every line is a shot.
- Show the script. **Wait for an OK.**

## 2. Layout plan
Draw it as a text diagram before building:
- x positions along the cut and floor depths for the entrance, tunnels, rooms, pits and vents
- where people stand on the surface

Keep everything close to the cut face (`y ≈ 0.5`) so the slice shows it. Keep rooms 2–3 m wide so they read in a vertical frame.

## 3. Shot list
- One row per caption phrase: shot, camera recipe, what grows in it, seconds (1.5–2.5).
- Mostly `cut_view` straight on (the signature).
- Break it up with `surface_view` (people on top, the hatch), a slow drift along a tunnel, and `aerial`/pull-back for the ending. See `references/shots.md`.

## 4. Build
Write `build.py` (copy the structure of the example). Use a timeline in seconds: `f = lambda t: int(round(t*24))+1`.

1. **World:**
   - `ck.ground(soil="laterite" | "loam" | "sand" | "clay" | "chalk")`
   - `ck.forest(g, density, keep_clear=[...])` (or no forest for a desert or yard)
   - `ck.mound`, `ck.pile`
2. **Digging:** `ck.dig(g, "shaft" | "tunnel" | "room" | "pit", ..., f0, f1)`. Each void grows between f0 and f1, timed to the word that names it.
3. **Explaining:**
   - `ck.lamp(at, f_on)`
   - `ck.smoke(at, size, f0, f1, f_out, rise)`
   - `ck.water(at, size, f0, f1)`
   - `ck.arrow(a, b, f0, f1)`
   - `ck.label("100+ KM", at, f0)`
4. **Furnishing:**
   - `ck.crates`, `ck.hammock`, `ck.stove`
   - `ck.hatch(at, open_frames, f_in)`
   - `ck.shovel` + `sk.attach`
5. **People:**
   - `sk.person(...)` with `pose`, `look`, `talk`, `move`, `blink`, `breathe`
   - Keep them on the surface or in big rooms.
6. **Cameras:** `sk.shot(name, f0, f1, *ck.cut_view(...), lens, push/drift)`. The camera always moves a little.
7. `sk.check_cams([people])` must print `[]`. Then save the .blend.

## 5. Check
- Render 3 stills per shot at 25% with 8 samples, and look at all of them.
- The usual fixes:
  - **A void not visible:** it's too deep behind the cut, so lower its `y`.
  - **A prop showing too early:** give it `f_in` / `show`.
  - **The bottom edge of the block in a pull-back:** raise `ground(height=...)` or pull back less.
  - **Smoke too solid:** lower `density`, add more `puffs`.
- Show the contact sheet before the full render.

## 6. Render
```
blender -b build.blend -P K/blender/render_shots.py -- --out shots --percent 50 --samples 12
```
- Resumable, one mp4 per shot.
- CPU only: roughly 5–12 s a frame at 50%, so a 30 s short is about 1–2 h. With a GPU, `--engine EEVEE` takes minutes.
- `ck.smoke` uses soft puffs on purpose. Real volumes look similar and render about 5× slower.

## 7. Voice + edit
- **Voice:** calm documentary narrator (any TTS or your own recording) in `audio/vo.wav`. Get word timings with whisper into `words.json`, or use `python3 K/cut.py words script.txt --seconds 30 --out words.json` without a voice yet.
- **Timing:** `python3 K/cut.py sync edit.json words.json` times each shot to its line.
- **Cut:** `python3 K/cut.py build edit.json --out final.mp4`.
- **Captions:** Montserrat ExtraBold, one Title Case word, white with a dark outline, centred. That is the look of the format.
- **Sound:** low tense bed, soft whooshes on cuts, a hit on the reveal.
- Show `python3 K/cut.py sheet final.mp4` and the video.

## Don'ts
- No real brand logos.
- War topics (tunnels, bunkers, trenches) are fine as history and engineering. Keep it explanatory, no gore.
- Don't invent facts about real places. Say "about" when unsure.
