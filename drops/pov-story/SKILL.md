---
name: pov-story
description: Makes viral 3D "POV story" shorts in Blender, the first-person narrated 9:16 videos with stylised 3D characters, wide-angle chase cams, crisp readable props (labels, phones, dashboards), and one-word pop captions (the format people credit to "GPT Astra x Blender"). Writes the story, plans every shot, builds the sets, vehicles and cameras in Blender through the Scales Blender MCP, renders, adds narration, SFX and music, and cuts the short. Use for "3D story short", "POV story video", "Blender story reel", "make one of those 3D storytime videos", or /pov-story. Not for real footage, talking heads or 2D cartoons.
---

# POV story shorts (Blender)

**The format.** A 60–80 s vertical short. One person tells a dramatic first-person story ("I was riding down the highway when…"), and every 1.5–3 s the picture cuts to a new 3D shot of it happening:
- low wide-angle chase cams on a vehicle
- swooping orbits
- close-ups of a label, a phone map or a speedometer
- faces reacting
- big white captions popping in one or two words at a time

Its looks are a glossy game-cinematic world, stylised characters, a blue sky with puffy clouds, motion blur, and sharp readable props.

**Why Blender.** AI video can't keep a label readable or a character identical for 30 shots. Blender does both, for free, and Claude drives it.

`K` = this skill's folder. Work in a project folder `stories/<slug>/` with `blend/`, `shots/`, `audio/`, `edit.json`.

## 0. Setup check (once)

- **Blender 4.2+** (5.x fine) with the **Scales Blender MCP** add-on running: call `blender_status`. No MCP? Ask the user to install it (free drop: `uvx --from git+https://github.com/Ahmednadeem666/fuckscalesstyle#subdirectory=mcp scales-blender-mcp` + the add-on). Fallback: write scripts and run `blender -b -P` yourself.
- `ffmpeg -version`, `python3 -c "import numpy, scipy"` (`pip install numpy scipy`). Ask before installing.
- Optional: the **Higgsfield MCP** for narration, character models and AI face shots (all paid, always quoted first).

Load the library in Blender once per session (MCP `run_python`):
```python
import sys, importlib; sys.path.insert(0, r"K/blender"); import povkit as pk; pk = importlib.reload(pk)
```
API reference: `references/blender.md`. A complete working scene: `example/build_highway.py`. Read both before the first build.

## 1. Story

Write it first (`references/story.md` has the beat sheet, hooks, and 12 story seeds). It has to be:
- **First person, past tense, plain words.** 160–210 words for 60–80 s.
- **Line 1 is the hook:** an ordinary moment that breaks. "I was driving home when a helicopter came down beside the highway."
- **Stakes with a clock by line 4:** who needs what, by when, and why it's impossible.
- **Three escalating obstacles**, each solved by a choice the narrator makes.
- **Arrival and payoff:** the emotional beat (a thank-you, a reveal, a twist). The last line lands soft and short.
- **Short quoted dialogue** ("She won't make another twenty minutes.") reads great as captions.

Show the script. **Wait for an OK before planning shots.**

## 2. Shot list

One row per caption-sized phrase: **a new shot every 1.5–3 s** (25–40 shots for 70 s). Use the shot grammar in `references/shots.md`:

| Kind | When | povkit |
|---|---|---|
| **front low chase** | hero moving, energy | `chase_cam(offset=(0.5, 3.4, 0.55), look=(0,0,0.95), lens=15)` |
| **behind chase** | following, prop on the back visible | `chase_cam(offset=(0.15, -1.9, 1.2), lens=18)` |
| **swoop orbit** | lane change, a decision, a reveal | `chase_cam(orbit=(40, -10), lag=0.3)` |
| **insert** | a number, a label, a phone: the fact the line names | `insert_cam(obj, lens=40-50, dof=2)` |
| **reaction** | a face hearing news | `fixed_cam(push=0.3, lens=35, dof=2.8)` or an AI face shot (section 5) |
| **wide establish** | a new place | `fixed_cam(lens=20)` high or low, slow push |
| **threat** | police, a truck, a wall of brake lights | `chase_cam` on the threat looking back at it |

Rules: alternate kinds; never two front-chases in a row; put an insert on every number or object the narration names; the hero is in almost every shot; the camera always moves.

Write the plan as a table (shot id, line, kind, set, frames) and show it with a **render-time estimate** (section 6).

## 3. Cast and props

- **Helmets are your friend.** A rider, a firefighter, a pilot or a surgeon in a mask needs no face. `pk.rider()` is ready to go.
- **Vehicles:** `pk.motorbike()`, `pk.car(style=sedan|suv|police|van|ambulance|truck)`, with flashing `pk.beacons()`.
- **Readable props:** text is real geometry, so it never garbles. Use `pk.label()`, `pk.cooler_box()`, `pk.phone()` (navigation screen), `pk.speedo()`, and `pk.text()` for anything else.
- **People with faces**, pick one:
  - **A. Higgsfield 3D (paid):** generate a character image (stylised 3D animated-film look, A-pose, plain background), then `generate_3d` with Meshy `image_to_3d`, `enable_rigging: true`, `pose_mode: "a-pose"`, optionally `enable_animation` with an `animation_action_id` (walk 30, run 16, idle 0; `animation_actions` searches 678 clips). Import with `pk.character(path, height=1.7, action="walk")`. Quote first.
  - **B. The user's own characters:** Mixamo, Sketchfab (CC-BY, credit it), Character Creator, VRoid, or Human Generator. `pk.character()` imports GLB, FBX or OBJ.
  - **C. Placeholders:** `pk.figure()` stylised people for crowds, backgrounds and blocking.
- **Sets:** `pk.highway()`, `pk.city_street()`, `pk.hospital_corridor()` + `pk.hospital_bed()`, `pk.sky()` / `pk.interior_light()`. Anything else: model it with `pk.box/cylinder/sphere/_extrude` or import a model (`import_model`).

Use one .blend per set (`blend/highway.blend`…). Save with `save_blend` after every working step.

## 4. Build and check every shot

For each set:
1. Build the world, the hero, the props and the traffic, then the motion (`pk.drive` for vehicles, keyframes or NLA actions for characters).
2. Make one camera per shot with its frame range. The frames run on continuously across the set's shots, as in the example.
3. **`pk.check_cams()` must return `[]`.** It steps through every shot and lists frames where a camera is inside or brushing an object. A camera flying through a car renders as a smeared mess, and you won't see it in three stills. Fix each hit:
   - move the traffic: `traffic(..., avoid=[hero, threat])` keeps a bubble around them
   - change a speed or timing so vehicles don't meet in that shot
   - keep the camera between the rails with `chase_cam(..., bounds=w["cam_bounds_fwd"])`
   - change the offset
4. `pk.look(engine="EEVEE")`, then **check stills before any full render**: `pk.contact(cam, "/tmp/check/s04.png", n=3, percent=35)`, or MCP `render_still`. Look at each one. Check for:
   - the hero cut off by the frame edge or hidden by traffic
   - a label or screen that isn't readable
   - a horizon that isn't level (unless the shot is meant to tilt)
   - floating wheels
   - a too-empty frame
   Fix the offset, lens or timing and look again. `check_in_frame` catches the hero leaving the frame.
5. **Anything faster than the hero catches up eventually.** Work out where every vehicle is at each shot (speed × time) before you place the cameras.

## 5. Optional AI shots (paid, ask first)

Use AI only where Blender is weak: **emotional face close-ups** (a girl's eyes widening, a doctor's nod), at most 1 in 6 shots.
- Make the still in the same look (prompt: "stylised 3D animated film character, [description], [set], soft cinematic light, 9:16, no text"), passing a frame from your own render as `image_references` so the colours and world match.
- Then do image-to-video: `kling3_0` (≈10 cr / 5 s) or `seedance_2_5` (≈35 cr / 5 s), with the motion described in one line.
- Restyle a whole Blender render to a richer look with `seedance_2_5` mode `video_edit` (≈38 cr per 5 s). It keeps the motion. This is expensive, so use it for a hero shot or two at most.

Quote with `estimate_video_cost` / `estimate_image_cost`, show the total, and wait for a yes. Log every spend.

## 6. Render

- **Draft:** render every shot at `--percent 50 --every 2`, cut a preview, and watch it with the user before the final render.
- **Final:** `blender -b blend/highway.blend -P K/blender/render_shots.py -- --out shots --engine EEVEE --samples 48` → `shots/<camera>.mp4`. Resumable. Or MCP `render_animation` per shot.
- EEVEE on a normal GPU runs about 0.5–2 s a frame at 1080x1920, so a 70 s short at 24 fps takes ≈ 15–60 min. CPU-only machines: `--engine CYCLES --samples 12 --percent 50` and let the editor upscale. Say the estimate up front.

## 7. Voice

- **Higgsfield** `generate_audio`: `elevenlabs_v4_turbo` or `text2speech_v2`. Use a young, natural, slightly breathless storyteller voice, the same voice id for the whole script. Or ElevenLabs direct, or the user's own voice.
- Spell numbers as spoken ("a hundred miles an hour").
- **Word timings** (captions + cut sync): `pip install faster-whisper`, then:
```python
from faster_whisper import WhisperModel; import json
segs, _ = WhisperModel("small", compute_type="int8").transcribe("audio/vo.mp3", word_timestamps=True)
json.dump([{"w": w.word, "s": w.start, "e": w.end} for s in segs for w in s.words], open("audio/words.json", "w"))
```
- No voice yet? `python3 K/cut.py words script.txt --seconds 70 --out audio/words.json` spreads the words evenly for a silent draft.

## 8. Edit

`edit.json`:
```json
{
  "frame": [1080, 1920], "fps": 30,
  "vo": "audio/vo.mp3", "words": "audio/words.json",
  "music": "synth:drive", "music_volume": 0.22,
  "sfx": [ {"src": "synth:engine", "at": 0, "dur": 30, "vol": 0.25},
           {"src": "synth:siren", "at": 21.5, "dur": 8, "vol": 0.35},
           {"src": "synth:hit", "at": 0.0, "dur": 2, "vol": 0.6} ],
  "whoosh_on_cuts": 0.35,
  "captions": {"size": 86, "y": 0.73, "max_words": 2, "highlight": ["heart", "police"], "highlight_color": "#ffd21f"},
  "grade": {"contrast": 1.04, "saturation": 1.12, "sharpen": 0.5, "vignette": 0.2},
  "shots": [
    {"src": "shots/s01_front_low.mp4", "say": "I was riding home", "dur": 2.4},
    {"src": "shots/s02_crash_wide.mp4", "say": "when a helicopter", "trim": 0.2}
  ]
}
```
- `say` = the first words of the line the shot covers. `python3 K/cut.py sync edit.json audio/words.json` then sets every shot's `dur` so cuts land on the words.
- Per shot: `trim` (seconds off the start), `dur`, `speed` (0.5 = slow-mo), `zoom` (slow push), `reverse`; a `src` can also be a frame folder (`"shots/s03/%04d.jpg"`, `"fps": 24`).
- SFX: `synth:engine|siren|whoosh|hit|heartbeat|riser`, or real files. Music: `synth:drive|tense|emotional`, or a licensed track. The music ducks under the voice automatically.
- Captions follow the voice word by word: white, black outline, pop-in, two words max, highlighted keywords.

```
python3 K/cut.py build edit.json --preview && python3 K/cut.py sheet final_preview.mp4 --every 1
python3 K/cut.py build edit.json
```
Watch the sheet before the final: no shot over 3.5 s, no caption covering the hero's face or a label, inserts landing on the words they show.

## 9. Deliver

Report the paths (`final.mp4`, `edit.json`, `blend/*.blend`), the length, and the credits spent (0 if all Blender). Offer:
- a **cover frame**: the best still with the hook text
- a **caption/hook for the post**
- **3 alternative first lines** to A/B test

## Rules

- Stories are fiction told in first person. Don't present them as news, and don't name real people, hospitals, police departments or companies.
- No real brand logos on vehicles, products or screens. Invent names.
- The text on screen must match the narration (numbers, names).
- Keep it kind. Injuries are implied, never shown graphically.
