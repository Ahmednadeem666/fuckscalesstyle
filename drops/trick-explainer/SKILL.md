---
name: trick-explainer
description: Makes viral "How a [business trick] is built" shorts, the 9:16 explainers where flat paper-cutout characters (round white heads, dot eyes, stick limbs) act out a sneaky pricing, retail, marketing or money trick inside rendered 3D sets, with close-ups of signs, tags and screens being written on in marker. Writes the script, designs the cast, builds the sets and props in Blender through the Scales Blender MCP, renders, adds narration, captions, SFX and music, and cuts the short. Use for "how X really works" / "the trick behind X" / "fake discount explained" videos, or /trick-explainer. Not for live action, talking heads or pure 2D animation.
---

# Trick explainer shorts (Blender + paper cutouts)

**The format.** 45–70 s, vertical. A calm narrator exposes how an everyday trick is engineered: a fake 50% off, a "limited stock" sign, decoy pricing, shrinkflation, "free" trials, loyalty points. Two recurring characters act it out:
- **the schemer** (a manager, salesman or CEO): smug, pointing, writing
- **the witness** (an intern, new hire or customer): confused, then shocked

Every line has a picture:
- wide shots in a believable 3D place (store aisle, back office, storefront at dawn)
- close-ups of the object being doctored, with real text that gets circled, struck through and rewritten in marker
- reaction shots of the witness
- the payoff with the crowd or the customer
- an ironic last line

**The look.** Flat 2D cutout people (`cast.py` sprites) standing in lit 3D sets: checker floors, shelves of colourful boxes, pendant lamps. Signs use crisp text, marker is yellow or red, the light is warm, and a cut comes every 1.5–3 s. White captions show one or two words at a time.

`K` = this skill's folder. Work in `tricks/<slug>/` with `sprites/`, `blend/`, `shots/`, `audio/`, `edit.json`.

## 0. Setup check (once)

- Blender 4.2+ with the **Scales Blender MCP** running (`blender_status`). Without it, write the build script and run `blender -b -P`.
- `ffmpeg`, `python3 -c "import PIL, numpy, scipy"` (`pip install pillow numpy scipy`). Ask before installing.
- Optional: the Higgsfield MCP for narration (paid, quoted first).

In Blender, once per session (MCP `run_python`):
```python
import sys, importlib; sys.path.insert(0, r"K/blender")
import povkit as pk, paperkit as pp; pk = importlib.reload(pk); pp = importlib.reload(pp)
```
Read `references/blender.md` (API) and `example/build_scarcity.py` (a full 4-shot scene) before the first build.

## 1. The trick and the script

Pick a trick that is **real, common and slightly infuriating**. `references/story.md` has 20 of them. Check the mechanism with a quick web search (how it works, whether it's legal, a real rule if one applies), so every claim in the script is true. Say "in many stores" or "some brands", never name real companies.

Script, 120–170 words, present or past tense, third person:
1. **The weird move (0–5 s):** the schemer does something that makes no sense. "He raised the toaster from forty dollars to eighty and hoped nobody would buy it."
2. **The witness asks (5–10 s):** short quoted dialogue. "'Eighty bucks? For toast?'"
3. **The mechanism (10–25 s):** the schemer explains the psychology or the loophole in one or two lines. Name it ("It's called an anchor.").
4. **Building it (25–40 s):** the trick being made, step by step, on the object: time passing on a calendar, a tag printed, a line struck through, new words written.
5. **The payoff (40–52 s):** the public falls for it: a crowd, a sold-out shelf, a checkout beep.
6. **The twist line (last 3 s):** an ironic reveal that lands the point. "...hugging the same forty-dollar toaster from October."

Show the script. **Wait for an OK.**

## 2. Cast

Write `cast.json` (format in `cast.py`'s header) with the schemer, the witness and 1–3 extras (shopper, kid, crowd types). Give each one a hair style, colour, outfit, glasses and a badge, plus the sprite list the script needs:
- every expression × arm pose you will show
- `walk1`/`walk2` for anyone who walks
- `talk` + `neutral` pairs (same arms) for anyone who speaks

Then:
```
python3 K/cast.py preview cast.json --out lineup.png     # show the user the cast
python3 K/cast.py cast.json --out sprites/               # render the sprites
```
Expressions: `neutral talk smile grin smug angry shock worried sad think wink laugh blank sly`. Arms: `down point point_l hold carry hips shrug think wave cross phone`. Matching uniforms (same jacket colour) make the duo read as coworkers.

## 3. Shot list

One shot per caption phrase, **1.5–3 s each** (20–30 shots for 55 s). The shot types (`references/shots.md` has camera recipes):

| Shot | When |
|---|---|
| **Wide set** | first time in a place; the schemer doing the move |
| **Two-shot** | the witness asks, the schemer answers (both facing camera, talking) |
| **Object close-up** | the tag, sign, calendar, printer, receipt, screen. **Every number in the script gets one** |
| **Write-on** | the doctoring itself: `circle_mark`, `strike`, `write_on`, `sign_markup` |
| **Time passing** | `calendar` with days crossing off, an `led_board` clock flipping |
| **Reaction** | the witness's face: `shock`, `worried`; push in |
| **Payoff** | a crowd (`pp.crowd`), an empty shelf, a shopper hugging the product |
| **Ironic close** | a wide shot holding on the twist |

Rules: the camera always moves (a slow `push`); never two wides in a row; close-ups 1.2–2 s; the schemer is smug in every shot until the end.

Show the plan as a table (id, line, set, shot, sprites, frames) with a render-time estimate.

## 4. Build

One .blend per set is simplest. Or put the sets in one file far apart (store at x=0, office at x=60…), as the example does.
1. **Set:** `pp.store_aisle()`, `pp.back_office()`, `pp.back_room()`, `pp.storefront()`, plus props: `pp.display_table`, `pp.product`, `pp.price_sign`, `pp.calendar`, `pp.led_board`, `pk.text`, `pk.box`…
2. **Actors:** `pp.actor(name, "sprites/<name>", loc, default="smug_point")`. Animate them:
   - `pp.show(actor, frame, "shock")` swaps the sprite
   - `pp.talk(actor, f0, f1)` flaps the mouth
   - `pp.walk(actor, f0, f1, (x, y))`
   - `pp.pop(actor, frame)` adds a little reaction hop
3. **Write-ons:**
   - `pp.sign_markup(sign, f0, "$40", ("BLACK FRIDAY", "50% OFF"))` does the whole fake-discount markup
   - or piece by piece: `pp.circle_mark`, `pp.strike`, `pp.write_on(name, text, size, loc, color, f0, cps, parent=sign)`
4. **Cameras:** `pk.fixed_cam(loc, look_at, frames, lens, push)` for most shots, `pk.insert_cam` / a close `fixed_cam` for objects, `pk.chase_cam` to follow a walker. After making each camera call `pp.shot(cam)`, so every cutout turns to face it.
5. **Check:**
   - `pk.check_cams()` must be `[]`.
   - Look at contact stills of every shot (`pk.contact(cam, path, n=3, percent=35)`).
   - Check the text is readable at phone size, no cutout is seen edge-on, nobody's feet float, the right sprite shows, and the write-on fits on its card.

## 5. Render

```
blender -b blend/store.blend -P K/blender/render_shots.py -- --out shots --engine EEVEE --samples 32
```
Draft with `--percent 50 --every 2` first. EEVEE on a GPU is about 1 s a frame at 1080x1920, so a 55 s short takes about 25 min. Motion blur off (cutouts and text stay crisp).

## 6. Voice, captions, edit

- **Narration:** calm, slightly amused storyteller. Higgsfield `generate_audio` (`elevenlabs_v4_turbo`, one voice id), ElevenLabs, or the user's own voice. Get word timings with faster-whisper (`references/edit.md`).
- **`edit.json`** for `K/cut.py`: shots, `vo`, `words`, music `synth:tense` (sneaky) or a licensed track, SFX (`synth:whoosh` on cuts, `synth:hit` on the twist), and captions. The caption style for this format is `{"size": 70, "y": 0.68, "max_words": 2, "highlight": ["eighty", "forty", "anchor"]}`.
- `python3 K/cut.py sync edit.json audio/words.json` times every cut to its line.
- `python3 K/cut.py build edit.json --preview`, then `cut.py sheet`, look at it, then build the final.

## 7. Deliver

Report the file paths, the length, and the credits spent. Offer a post caption, 3 alternative hooks, and a cover frame (the doctored sign close-up works best).

## Rules

- The trick must be real and explained accurately. If it depends on a law, say "in many places" unless you've checked the exact rule.
- No real company names, logos or real people. Invent store and brand names (HONEST PRICE, SOUNDMAX).
- It explains a trick so viewers can spot it. Never present it as advice to deceive customers.
