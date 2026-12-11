---
name: map-explainer
description: Makes vertical (9:16) map explainer videos for TikTok, Reels, Shorts and X, drawn entirely by code. A satellite world map fills the frame, the camera whips between places, and glowing zones, flowing streaks, self-drawing routes, lit-up countries, emoji props, big headlines, counting numbers and 2-3 word captions land on the words. Use when someone asks for a map explainer, a geography / climate / trade / history / geopolitics short told on a map, "one of those map videos", or types /map-explainer. Needs a shell with Node 18+, Playwright (Chromium) and ffmpeg. Not for real footage, talking heads, or videos that need cuts to other imagery.
---

# Map explainer

A 25–90 s vertical video told on one map. No stock footage, no video model, no editor: `assets/template/` is a working project.
- `engine.js` draws any frame as a pure function of time. **Don't edit it.**
- `film.js` describes one film. **This is the only file you write.**
- `render.cjs` makes contact sheets, single stills and the MP4.
- `index.html` is a live preview with a scrubber (open it in a browser).

The example film in `film.js` ("This canal runs on rain", 32 s) shows every layer type in use. Read it before writing your first film.

## Workflow

**1. Research.** Gather the places, dates, numbers and the cause → effect chain. Every number on screen needs a source you can name, shown with a `source` layer while the number is up. Can't find a solid number? Leave the number out. Never invent a statistic, date, quote or quantity. Prefer primary sources (the agency, the operator, the paper).

**2. Script.** About 2.2–2.5 spoken words per second (45 s ≈ 100–110 words). One sentence = one shot = one place or one idea. A shape that works:
- **Hook** you can picture in one line ("This canal runs on rain.")
- **How it normally works**
- **What changed**
- **What it caused**, ideally somewhere else on the map
- **One hard number** with its source
- **Why the viewer should care**, then an ending line that echoes the hook

**3. Shot list.** Show it to the user before building, as a table:
`time | sentence | camera (lon, lat, span) | what appears, and on which word`.
Look up real coordinates for every place. West and south are negative.

**4. Build.** Copy `assets/template/` into the working folder. Run `npm i playwright` there if `require('playwright')` fails, and `npx playwright install chromium` if the browser is missing. Write `film.js`.

**5. Look at your own work.** Pick 10–12 times, including the middle of every camera move:
```
node render.cjs --stills 0.5,2.8,4.6,6.8,9.5,12,14.5,18,21,24.5,27,31
```
Open `out/sheet.jpg` and check placement, overlaps, legibility and timing against the captions. **Placement on a map can't be judged from code, so don't skip this.** Fix, then sheet again. For one full-size frame: `node render.cjs --still 12.5`.

**6. Render.** `node render.cjs` writes `out/video.mp4` (1080x1920, 30 fps). Rendering takes about 3–4 s of wall time per second of film. For a quick check of one part: `node render.cjs --from 10 --to 16` writes `out/part.mp4`. Report the real path and length.

## film.js

```js
window.FILM = {
  size: [1080, 1920], fps: 30, duration: 32,
  audio: "voiceover.mp3",          // optional, sits next to film.js
  look: { detailFrom: 26, detailFull: 7, ocean: "#072448", land: "#1f3a27" },   // optional
  camera: [ { t, lon, lat, span, rot, whip, fly } ],
  layers: [ { type, in, out, fade, ... } ],   // drawn in order; text layers always sit on top
  captions: [ [start, end, "Whole sentence."] ],
};
```

### Camera

Keyframes, sorted by `t` (seconds).
- `span`: degrees of longitude across the frame width. 9:16 is tall, so the frame shows about 1.8 × span top to bottom.
  - About 60 = a hemisphere wide shot (don't go above ~65 or the poles show).
  - About 25 = a region. About 10 = a country.
  - 2–4 = a city, strait or canal.
- **Detail mode**: below `span` 26 the engine blends from the satellite image (about 11 px per degree) to crisp vector land and coastlines, fully vector by `span` 7. Close-ups stay sharp. For a sharper satellite look, swap in NASA's 21600 px Blue Marble as `assets/earth.jpg` (any equirectangular image works).
- `rot`: tilt in degrees (−3 to 3). A small tilt stops the frame looking like an atlas page.
- `whip: 1.5`: the move into this key takes only the last 1.5 s before `t`, a fast whip. Without it the camera glides for the whole gap.
- Long moves zoom out a little in the middle (a "fly"). `fly: false` turns that off for one key.
- The engine adds a slow drift, so the camera never fully stops.
- Across the Pacific, keep longitudes continuous: write 200 rather than −160.

### Layers

Every layer has `in` (s), optional `out` (s) and `fade` (s, default 0.35).

| type | what you see | fields |
|---|---|---|
| `glow` | soft glowing blob: heat, cold water, drought, smoke, rain, a lake | `lon lat rx ry` (degrees), `color`, `alpha`, `seed`, `tilt`, `blend` (`"screen"` default, `"source-over"` for a solid look), `to: { at, dur, lon, lat, rx, ry }` to move or spread |
| `fill` | a country fills and glows | `country` (name or array, exact names in `references/countries.txt`), `color`, `alpha`, `line` |
| `flow` | streaks travelling along a path: winds, currents, migration, money, water | `path: [[lon,lat]...]`, `color`, `count`, `spread` (degrees), `speed`, `width`, `tail`, `seed` |
| `route` | a line that draws itself, with an arrowhead or a rider | `path`, `color`, `width`, `draw` (seconds), `dash`, `head: false`, `ride: "🚢"`, `rideSize` |
| `ping` | pulsing rings and/or a marker-pen circle | `lon lat`, `radius`, `color`, `rings: false`, `circle: true`, `circleColor`, `seed` |
| `emoji` | a prop pinned to the map: 🚢 ☀️ 🌧 🏭 🌡 🛢 ✈️ | `char`, `lon lat`, `size`, `seed`, `to: { at, dur, lon, lat }` to travel |
| `place` | dot + place name | `text`, `lon lat`, `side` (`right` / `left` / `center`), `size`, `color`, `dot: false` |
| `headline` | the big word to remember | `text` (`\n` for lines), `x y` (0–1 of frame), `size`, `color`, `glow` |
| `stat` | a number that counts | `to`, `from`, `decimals`, `prefix`, `suffix`, `label`, `x y`, `size`, `glow`, `dur` |
| `mood` | whole-frame colour | `tone`: `night` / `heat` / `cold` / `past` / `danger`, `strength` |
| `source` | small source line at the bottom | `text` |

### Captions

Write whole sentences: `[start, end, "So the canal cut traffic from 36 ships a day to 22."]`. The engine splits each one into 2–3 word chunks (breaking at punctuation) and spreads them across the time, weighted by length. Optional: `captionWords` (max words per chunk), `captionY` (0–1, default 0.75), `captionSize`, `captionColor`.

## Voiceover

Without audio the captions carry the story, and the film works muted. With a voiceover:
1. Put it next to `film.js` and set `audio: "voiceover.mp3"`.
2. Get word timings. If Whisper is installed (`pip install faster-whisper`), transcribe with word timestamps. Otherwise ask the user for sentence start times, or estimate at 2.4 words per second and **say that you estimated**.
3. Retime every caption, set camera keys to arrive about 0.3 s **before** the key word, and set each layer's `in` to the word that names it.
4. Set `duration` to the audio length + 0.5 s. Render; `render.cjs` muxes the audio in.

## What makes these work

- **The map never leaves.** No cutaways; the camera does the storytelling.
- **One sentence, one place.** Arrive just before the word that names it.
- **Something new every 1–2 s,** each on its word. Never three new things at once.
- **Colour means one thing for the whole film:** red/orange = heat or danger, blue = water or cold, yellow = routes or the thing we follow.
- **Captions** always in the same spot, 2–3 words. The eye never hunts.
- **One big number** with its source. That's the frame people screenshot.
- **End on the hook,** reworded, so the loop feels deliberate.

More in `references/recipes.md` (shot patterns) and `references/pitfalls.md` (what goes wrong).

## Honesty

- Every number on screen comes from research and has a `source` layer. Say in your report which sources you used.
- If a map shape is simplified (country outlines are Natural Earth 1:50m), don't present it as a legal border.
- Contested borders and place names: use the neutral, internationally common form and mention the choice.
