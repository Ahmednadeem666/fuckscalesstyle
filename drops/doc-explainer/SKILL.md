---
name: doc-explainer
description: Makes "armchair documentary" videos, the long-form YouTube format with 3D mannequin reconstructions of real events, pinned paper maps with red lines, case-file notes, old console screens, archive footage, calm narration and a source note on every claim. 16:9 by default (letterboxed), 9:16 teasers on request. Researches the story, writes a chaptered script, plans every shot, generates reconstruction stills and motion (Higgsfield MCP) or uses Blender, draws maps and documents in code, records narration, and cuts the film with music. Use when someone asks for a documentary, a "fern-style" / "armchair doc" / true-story explainer, a cold-case, heist, scam, disaster or history video, or types /doc-explainer. Not for talking heads, vlogs, short memes, or fiction presented as fact.
---

# Doc explainer

The format: a calm narrator walks through a true story while the screen keeps showing you **where**, **who**, **what it looked like** and **how we know**. Viewers stay because every few seconds the picture answers the question the narration just raised.

The kit has three parts:
- **Reconstructions**: still frames of the scenes, figures as smooth faceless-ish mannequins in real-looking rooms. Made with an image model (Route A) or in Blender (Route B), then moved by the editor or by a video model.
- **Code shots** (`gfx/`): pinned paper maps, case-file notes, CRT console screens, timelines, chapter cards, stat cards. Free, exact, and always readable.
- **The edit** (`edit.py`): turns a `timeline.json` into the film. It handles camera moves on stills, grade, grain, letterbox, source notes, place/date stamps, narration sync, music with ducking, and loudness.

`K` below = this skill's folder. Work in a project folder: `docs/<slug>/` with `stills/`, `clips/`, `gfx/`, `audio/`, `timeline.json`.

**`example/`** holds a finished 72-second film made only from code shots: "The night nothing happened" (1983). Read `example/timeline.json` and `example/shots/*.js` before your first film.

## 0. Setup check (once per machine)

```
ffmpeg -version && ffprobe -version
python3 -c "import numpy, PIL, cv2; print('ok')"        # pip install numpy pillow opencv-python
node --version                                            # 18+
cd K/gfx && npm i playwright && npx playwright install chromium
```
Ask before installing anything. Then check which generation route exists:
- **Higgsfield MCP** (`generate_image`, `generate_video`, `generate_audio`, `estimate_*_cost`) → Route A. Covers stills, motion, narration and music.
- **Scales Blender MCP** (`blender_status`) → Route B for true 3D reconstructions.
- Neither → code shots + archive the user supplies + Ken Burns on stills they provide. Say so plainly; a good film is still possible.

## 1. Pick and research the story

Good topics have a **person making a decision under pressure**, a **hidden mechanism** the viewer can learn, and a **twist or consequence**. Heists, scams, disasters, cover-ups, near-misses, strange inventions, hunts.

Research like a journalist (`references/story.md`):
- Two independent solid sources for every load-bearing fact. Primary first (court records, official reports, the paper of record, the person's own interview), then reputable press, then encyclopedias.
- Build a **source list** `[1] … [n]` as you go. Every factual shot carries its number on screen (`note`), and the list goes in the video description.
- Note what is **disputed** and say so in the script ("accounts differ on…").
- **Never invent** quotes, dialogue, numbers, dates or documents. A reconstruction can show what happened; it can't add facts.

## 2. Script

Write narration first; pictures follow it. Structure (long form 8–40 min; teaser 60–90 s):

1. **Cold open (20–60 s):** drop into the most dramatic moment, then stop. ("Shortly after midnight, a siren goes off…")
2. **The promise:** one line on what this video will reveal. Title card.
3. **Chapters (3–6):** each opens with a chapter card, sets up a question, complicates it, answers part of it, and **ends on an open loop** that pulls into the next chapter.
4. **The mechanism:** the "how it actually worked" section. Maps, documents and screens carry this.
5. **The turn:** what went wrong / who noticed / how it ended.
6. **Aftermath + the last line:** consequences, then one dry closing sentence that recontextualises the cold open.

Voice: calm, precise, dry; short sentences; specific names, numbers and places; humour by understatement, never by jokes. About 150 words per minute. Read it aloud. If a sentence can't be pictured, rewrite it.

Show the user the outline, then the script. **Don't plan shots before they approve the script.**

## 3. Shot plan = timeline.json

Every narration sentence gets one shot, sometimes two. Write the plan straight into `timeline.json` (format in section 8): `src` (file it will be), `say` (the sentence it covers), and what kind of shot it is. Shot vocabulary and pacing rules are in `references/shots.md`. The short version:

| Narration is about… | Shot |
|---|---|
| a place, a route, a border, distance | **map** (code) |
| a person doing something | **reconstruction** still (+ motion if it matters) |
| an object, a weapon, a device, money | **hero object** still: one item on a dark surface |
| a rule, a document, a finding, a quote with a source | **note** (code), highlighter on the key phrase |
| a machine telling someone something | **screen** (code) |
| time passing, a sequence of dates | **timeline** (code) |
| a number that matters | **stat** (code) |
| a new chapter | **title** (code) |
| the real event on film | **archive** clip/photo the user has rights to |
| a city, a building, a landscape | **establishing** still (aerial, dusk, slow push) |

Pacing: a new picture every **3–6 s**, never more than **8 s** without a change, and something moves in every shot. Alternate kinds: never three maps or three reconstructions in a row.

Give the user the plan with a **cost estimate** before any paid generation (section 4).

## 4. Price it, then get a yes

Quote real prices (free): `estimate_image_cost`, `estimate_video_cost`, and for audio the model's price in `models_explore`. Prices on 12 Dec 2026 (re-check):

| Item | Model / settings | Credits |
|---|---|---|
| Reconstruction still, 16:9 | `gpt_image_2_6`, quality high, 2k | 2 |
| Draft still | `gpt_image_2_6`, quality medium, 2k | 1.75 |
| Motion, 5 s, 720p | `seedance_2_0_mini` (start frame = the still) | 5 |
| Harder motion, 5 s | `kling3_0` | 10 |
| Maps, notes, screens, timelines, titles | code | 0 |
| Camera move on a still | `edit.py` | 0 |

Rule of thumb: **every reconstruction gets a free camera move; only 1 in 4 gets paid motion**, on the shots where movement tells the story (a hand pressing a button, a door opening, a crowd surging). A 10-minute film is typically 60–90 stills + 15–20 motion clips ≈ **200–300 credits**. A 90 s teaser is ≈ 12 stills + 3 clips ≈ **40 credits**. Say the number and wait for a yes.

## 5. Reconstructions

### Route A: image model (Higgsfield)

**Lock the look with a style frame first.** Generate one key scene with the style prompt from `references/look.md`, show it, and iterate until the user approves (1–3 tries). That approved image becomes the **style reference** passed with every later still (`medias: [{value: <style frame job id>, role: "image_references"}]`), so 80 shots look like one film.

**Characters:** for each recurring person, generate a mannequin **character sheet** (front, three-quarter, profile; fixed hair, clothes and build), approve it, and pass it as a second reference whenever they appear. Real people are shown as stylised mannequins, never as photoreal look-alikes.

**Each still:** the style prompt + the shot description (`references/look.md` has templates for interiors, hero objects, establishing shots, crowds, x-ray/neon diagrams and thumbnails). 16:9, 2k, quality high. Save as `stills/NN_name.png`. Look at every one before moving on: wrong era, modern objects in a 1983 room, text on screens or papers (the model will garble it), extra fingers, a photoreal face. Fix with a re-roll or an edit, not by hoping.

**Motion (the 1 in 4):** `generate_video` with the still as the start frame (role from the model's `models_explore` entry), 5 s, 720p, 16:9, `generate_audio: false`. The prompt describes **one slow action plus camera**: "the officer slowly leans toward the monitor; the camera pushes in slowly; nothing else moves". Save as `clips/NN_name.mp4`. Bad roll (warping hands, melting faces, sudden cuts) → keep the still with a camera move instead.

Log every paid call with its credits as you go; the final report lists the total.

### Route B: Blender (Scales Blender MCP)

For true 3D reconstructions with real camera moves: build the room in Blender, import a human base mesh the user supplies (`import_model`), give every figure the same matte clay material (`references/look.md`), light with practicals + haze, and render each shot with `render_still` / `render_animation` as in the Blender skill. Slower to set up, but zero credits, and consistent forever.

## 6. Code shots (`gfx/`)

Each code shot is one small file `gfx/shots/NN_name.js` that sets `window.SHOT`. Types and every field are in `references/shots.md`; `example/shots/` has one of each. Then:
```
cd K/gfx
node render.cjs ../../docs/<slug>/gfx/shots/04_map.js --stills 1,4,7    # look first
node render.cjs ../../docs/<slug>/gfx/shots/*.js --out ../../docs/<slug>/gfx   # then render all
```
Open each sheet before rendering. Labels on the map, text fitting the page, the highlighter landing on the right words: check all of it.

Facts in code shots follow the same rule as narration: sourced, and the shot's `source` line says where from. Reconstructed screens and documents say **"Reconstruction"** in their source line.

## 7. Narration and music

- **Narration:** Higgsfield `generate_audio` with `elevenlabs_v4_turbo` (one voice for the whole film), or `text2speech_v2`. Pick a calm, low, unhurried voice; send the script in chapter-sized parts and keep the voice id fixed. ElevenLabs direct, a local TTS, or the user's own recording all work too. Save as `audio/vo.mp3`. Spell out numbers the way they should be spoken.
- **Word timings → shot lengths:** `pip install faster-whisper`, then:
```python
from faster_whisper import WhisperModel; import json
segs, _ = WhisperModel("small", compute_type="int8").transcribe("audio/vo.mp3", word_timestamps=True)
json.dump([{"w": w.word, "s": w.start, "e": w.end} for s in segs for w in s.words], open("audio/words.json", "w"))
```
  `python3 K/edit.py sync timeline.json audio/words.json` sets every narrated shot's `dur` from when its sentence starts to when the next one does. Shots without `say` (cutaways) keep their own `dur` and are taken out of that time.
- **Music:** `"music": "drone:tense"` (or `dark`, `calm`) makes a free underscore on the spot; or `elevenlabs_music_v2_5` with `force_instrumental: true` ("slow tense documentary underscore, low strings and soft pulse, no drums, no melody"); or a licensed track. The editor ducks music under the voice automatically.

## 8. Edit

`timeline.json`:
```json
{
  "frame": [1920, 1080], "fps": 30, "letterbox": 2.2, "grade": "doc", "grain": 0.5, "vignette": 0.35,
  "vo": "audio/vo.mp3", "music": "drone:tense", "music_volume": 0.28, "subtitles": false,
  "shots": [
    { "src": "gfx/01_title.mp4", "say": "Shortly after midnight…", "dur": 5, "fade_in": 0.8 },
    { "src": "stills/02_bunker.png", "say": "…", "move": "push", "focus": [0.45, 0.4], "stamp": "Serpukhov-15 · 1983", "note": "[1]" },
    { "src": "clips/03_officer.mp4", "trim": 0.3, "grade": "doc", "note": "[1] Reconstruction" },
    { "src": "archive/04_crowd.mp4", "grade": "archive", "note": "[4] Archive: <source, licence>" }
  ]
}
```
- `move` (stills): `push` · `pull` · `left` · `right` · `up` · `down` · `none`; `amount` (default 0.10); `focus` [x, y] keeps that point centred.
- `grade`: `doc` (default) · `warm` · `cold` · `bw` · `archive` · `none`.
- `note`: tiny bracketed source, bottom-left. **Every factual shot gets one.**
- `stamp`: place and date in a white box (use it the first time we arrive somewhere).
- `fade_in` / `fade_out`: dips to black for chapter breaks and the ending. Everything else is a hard cut.
- `subtitles: true` shows each `say` line in the bottom letterbox bar (for silent cuts, or for 9:16).

Then:
```
python3 K/edit.py build timeline.json --preview     # 960x540, quick
python3 K/edit.py sheet film_preview.mp4 --every 3  # look at it
python3 K/edit.py build timeline.json               # final 1920x1080
```
**Watch the preview sheet before the final build.** Check: a shot that doesn't match its sentence, two similar shots back to back, a still that sits too long, a note missing on a factual shot, a stamp covering a label, music fighting the voice.

9:16 teaser: `"frame": [1080, 1920], "letterbox": null, "subtitles": true`. Code shots take `frame: [1080, 1920]` too. Recompose instead of cropping: generate vertical stills for the key shots.

## 9. Deliver

Report full paths: `film.mp4`, `cover.jpg`, `timeline.json`, the source list, and the credits spent (from your log). Offer:
- **Description** with the numbered sources and "Reconstructions are illustrative" when there are any.
- **Thumbnail** (`references/look.md`): one bold idea, 1–3 words in a black box, a red outline or x-ray figure, high contrast. Generate 2 options at 2 credits each, only if asked.
- **Chapters** list with timestamps from the timeline.

## Rules that keep it honest

- Reconstructions are **stylised on purpose**: mannequin figures, never photoreal fakes of real people or fake "archive" photos of real events. Real archive only from sources the user has rights to (their own, licensed, or public domain such as the U.S. National Archives, Library of Congress, Wikimedia Commons with a free licence, Prelinger Archives). Note the source on screen.
- Dramatised screens, documents and dialogue are labelled **Reconstruction** in their note.
- Living people and ongoing cases: stick to what courts and reputable outlets have established; say "alleged" where it is alleged.
- No real logos, brand marks or copyrighted footage you don't have rights to.
- Every number you tell the user (credits, length, render time) comes from a quote, the timeline or the actual file.
