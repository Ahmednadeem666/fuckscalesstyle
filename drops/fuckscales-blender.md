---
name: fuckscales-blender
description: Builds 4K Blender shots (cutaways, x-rays, labelled hero objects, maps, charts, UI widgets, title cards) and full faceless story Shorts (block-town, voxel, 2.5D cartoon, stickman, documentary explainers) with Claude driving Blender through the Scales Blender MCP. Use when the user types /fuckscales-blender or asks for a 3D shot, Blender animation, cutaway, x-ray, motion-graphic widget, or a Blender-made story Short. Not for editing existing footage, writing a script on its own, one-off image generation, or ordinary chat.
---

# fuckscales × Blender MCP

One file, nothing to unzip. Drop it in as `SKILL.md` in a skill folder (or attach it), then call `/fuckscales-blender`.

How this file is laid out: read **§ R** every time; it sends you to the other sections by code. Each section starts with a `## <code>` heading, so search for it.

## Contents

| Code | Section | Read it when |
|---|---|---|
| R | Router, method, house rules | Always first |
| T | Tool map + Blender playbook | Before the first Blender call |
| V | Version traps (Blender 4.2 → 5.x) | Any bpy error, or before animation/compositor work |
| L1 | Recipes: objects and forensics | Hero object, x-ray, exploded view, globe, turntable |
| L2 | Recipes: archive and history | Old photos, front pages, period TV, war table, terrain |
| L3 | Recipes: case files | Dossier, evidence board, light table, HUD character, title card |
| L4 | Recipes: maps and data | Route, bars, line graph, timeline, people-as-numbers |
| L5 | Recipes: brand and type | Logo, kinetic quote, lower third, phone screen, versus |
| L6 | Recipes: 3-second UI widgets | Scan, radar, code entry, lock, counter |
| L7 | Recipes: worlds and metaphors | City at night, network, DNA, dominoes, money |
| L8 | Recipes: figures and story beats | Astronaut adrift, card flip, puppet strings, diorama, tiny figures |
| F1–F6 | Story-Short formats | A full narrated Short, not a single shot |
| X | Rescue guide | A still looks wrong and you're not sure why |

---

## R — Router and method

Turn a short idea (plus, ideally, a reference image) into a finished shot that looks expensive. The method in one line:

**Agree on a picture → build to that picture → prove it with one still → render.**

Fixing a still costs seconds. Finding out the look is wrong after a two-hour render costs the evening. Every step below exists to move mistakes earlier.

### What the user gives you

- A short prompt ("a 5-second shot of …").
- Usually a reference image or screenshots. Start, middle and end frames are best: they show motion as well as look.
- Sometimes their own models (.blend .fbx .glb), footage, photos or text.

If the shot can't be built without something (exact on-screen text, a model for a hero character), ask for it **once**, together with the reference frame. Otherwise choose sensibly and say what you chose.

### Step 1 — See what's connected (silently)

| Connected | Route |
|---|---|
| Scales Blender MCP **and** an image generator | Full route: reference still → approval → Blender build. Best results. |
| Scales Blender MCP only | Skip the generated still. Work from the prompt and screenshots; lean harder on the test still (Step 5). |
| Image generator only | Generate and approve the still, then follow "Without Blender" below. |
| Neither | Write the shot brief (Step 3) and say which connection gets them the rest. |

"Blender connected" = the `blender_status` tool answers. If it errors with "Can't reach Blender", tell the user exactly: *open Blender → press N → Scales MCP tab → Start.*
"Image generator" = a tool that actually creates images (Higgsfield, or any other). A connector that only browses past generations doesn't count.

### Step 2 — Reference first

The approved still is the contract for the whole build.

1. Study what they attached: layout, palette, type, light direction, how much is in focus.
2. Pick the nearest recipe (table in Step 3) and expand their prompt into a full frame prompt using that recipe's **Frame prompt** line. Describe **one moment**: the frame where the most elements are visible and the idea reads at a glance. Quote every word of on-screen text. Name the lighting, depth of field and finish.
3. Generate it: highest-quality general image model available, 4K if offered, 16:9 (9:16 if they asked for vertical). Pass their reference image in as an image reference. **One image per generation**: each one spends their credits, so only offer variations if asked.
4. Show it: "Here's the reference frame. Say yes to build it, or tell me what to change." Regenerate until they confirm.

No image generator: say there's no generated reference this time, describe the planned frame in 3–5 lines, and get a yes on that.

Image generation also helps **inside** a shot: printed artwork, photos, labels, card faces, magazine covers, backdrop plates. Generate those and use them as textures.

### Step 3 — Write the shot brief

Write it before touching Blender. It keeps the build honest and is the last cheap place to change course.

```
Shot: <name>, <seconds> s (<frames> frames), 3840x2160, 30 fps, Cycles
Design: what is in frame and where; all on-screen text in quotes
Animation: one bullet per move, with frame numbers
Lighting: key, rim, fill, practicals, haze
Finish: grade, bloom, vignette, grain
Assets: which supplied models/images are used, and for what
Output: Downloads/<shot-name>/ — MP4 + frames + .blend
```

Pick the recipe section:

| The user wants | Read |
|---|---|
| A hero object with callout labels, a see-through/x-ray body, an exploded product, a globe or region highlight, a turntable | § L1 |
| An old photo with depth, a front page, footage on a period TV, a strategy table, a flight over terrain | § L2 |
| A desk with a file opening, an evidence board with string, a light-table collage, a character with floating screens, a shattering title | § L3 |
| A route on a map, bars, a line graph, a timeline, a number shown as people | § L4 |
| A logo reveal, a moving quote, a lower third for footage, a phone screen, a side-by-side "vs" | § L5 |
| A 3-second UI widget (scan, radar, code, lock, counter), or a pack of them | § L6 |
| A city at night, glowing network, DNA/science, dominoes, stacks of money | § L7 |
| A figure drifting in space, a card flipping, hands on puppet strings, a miniature room, tiny figures in a huge set | § L8 |
| A **whole narrated Short** (block-town, voxel, 2.5D cartoon, stickman, documentary, map story) | § F1–F6 |

Nothing matches: borrow the closest recipe's structure and answer the seven questions in § X before writing the brief. The recipes show the method; they aren't a fixed menu.

### Step 4 — Build in Blender

Read § T before the first Blender call (and § V the moment anything errors).

Order: **project → settings → assets and layout → materials → lights → camera move → element animation → finish.** Every move goes on the timeline as keyframes so the user can scrub it. Save early and often.

### Step 5 — One still before the full render

1. `check_in_frame` once the camera is animated.
2. `render_still(quality="draft")` as often as you like while building.
3. `render_still()` (final) on the **hero frame**, the same moment as the reference. Compare it point by point (§ T "Checking your own work"), fix, then show the user. For shots with a big change (a page reveal, a wide-to-close push), show a still of each state.

**No full render until the user approves the still.** This is what makes "close on the first try" real.

### Step 6 — Render and deliver

- The final still reports `estimate_full_render`. Keep the whole render **under 3 hours**: lower samples before resolution (§ T "Render budget"). Tell the user the estimate before starting.
- `render_animation` → poll `render_status` → open the first 3–4 frames with your eyes (render one as a draft still if you can't view files) → let it run.
- `encode_video` → poll `render_status` until finished.
- Deliver: 4K 30 fps MP4, the frames folder and the .blend, all in `Downloads/<shot-name>/` unless they named a place. End with the full path of each, plus the render time and anything that differs from the approved still.

### House rules

These apply to every shot. Each one is here because the opposite was tried and looked worse.

**Format and pacing**
- 3840×2160, 30 fps, Cycles. Vertical asks: 2160×3840, recomposed, never a crop of a horizontal shot.
- UI widgets 3 s (90 f). Cinematic shots 4–6 s (120–180 f). Slow reveals (a turning globe, a sliding page) 8 s (240 f).
- One idea per shot. Reveal elements one after another, never all at once.
- **The camera always moves**, slowly: push-in, drift, or a 10–40° orbit. Parallax is what separates a shot from a slideshow.
- Pop-ins overshoot slightly in the first ~0.5 s; exits shrink away in the last ~0.25 s.

**Look**
- It must read as a **filmed scene**, not a 3D demo on black: a lit backdrop, a little haze, one clear light direction.
- Grain: almost none. Bloom: soft, on bright things only. Vignette: gentle. (`finish_look` does bloom + vignette.)
- No flat uniform glow around objects. Use a thin bright rim and let haze carry the falloff.
- Spend effort on **texture and light**: paper fibre, wood grain, worn metal, smudged glass, dust in the air. Clean perfect surfaces read as fake.
- Key + rim + a little fill. Dark shots stay readable: a subject lost in black isn't moody, it's missing.

**Text, labels, interfaces**
- Callouts: a small dot on the subject, a thin white leader line, a label with a bold line and a lighter sub-line.
- Interface text: clean medium-weight sans. Titles: light serif over bold sans. Retro game text: a pixel font. "Handwritten" must be real handwriting, never a typed font.
- Text stays readable and **fully in frame** for the whole move (`check_in_frame`).
- Cards and labels stay square to the camera during orbits.
- Floating screens are real objects at different depths, not a flat overlay, so they slide against the subject when the camera moves.

**Colour**
- From the reference. With none: dark, moody base + one accent colour, one grade over the whole frame (cool teal, warm sepia, or black-and-white with one colour).
- A series shares one palette and one finish so shots cut together.

**Sound**: single shots are silent. Story formats (§ F) have voice and music; single shots don't.

**Assets**
- Never model a hero animal, person or hand from scratch; it looks childish. Use a model the user supplies for the outside and build only what goes around or inside it.
- No model for a hero character? Say so before building. Ask for one (.blend .fbx .glb), or agree a treatment that hides the gap: silhouette, faceted statue, wireframe, x-ray shell. Hard-surface props, rooms, paper and interfaces are fine to build.
- Missing textures on an import → replace with a plain fitting material, never leave the pink "missing" look.

**Originality**: every logo, cover, title, card, name and character in a shot is an original design. If the reference contains a real logo, brand, game asset, person's name or ID details, take the style and leave the specifics. Never recreate a channel's mascot or a game's official characters, skins or textures.

### Mistakes already made — don't repeat them

| What went wrong | Do this instead |
|---|---|
| Heavy grain / specks | Denoiser on, enough samples; grain ≈ 0 |
| Something behind glass rendered black | Shadow-ray fix on the glass (§ T) |
| Hand-built animal/person looked childish | Supplied model for the outside, or a stylised treatment |
| Looked like a 3D demo on black | Lit backdrop + one clear key + thin haze |
| Cheap flat outer glow | Thin rim + layered haze |
| Page flipped while objects sat on it | Slide the page out instead |
| UI as a flat 2D overlay | Real panels at different depths |
| Diagonal wireframe lines on a face | Thin horizontal scan lines that follow the surface |
| Figures walking stiffly | Let them stand and look around; light leads, body follows |
| Light beams invisible | Thin haze so cones show |
| Label drifted out of frame mid-orbit | `check_in_frame` at start / middle / end |
| Handwriting in a typed font | Real handwriting (image texture if no font) |
| Mist hid the horizon / planet looked cut off | Mist thinnest high up, densest at the surface; outline still reads |
| Back of a spinning card was blank | Design both sides of anything that turns |
| A planned light burst was missing in the final | Check every listed light in the test still |
| Files landed in the wrong folder | `create_project` first; report full paths |
| Render ran all night | Time a frame first; stay under 3 hours |

### Without Blender

Blender gives the best results. Say so **once**, without nagging. Still do Steps 1–3, then:

- They have Blender but the MCP isn't connected: offer the whole build as **one Python script** to paste into Blender's Scripting tab (Text → New → paste → Run Script), following § T exactly, ending with `bpy.ops.wm.save_as_mainfile`. Tell them to render with Render → Render Animation.
- Otherwise build with the best animation tool the session has (e.g. Three.js/canvas in code), holding to the approved still and house rules. Say which rules that tool can't meet (true depth of field, real volumetric haze, 4K) so they know what they're getting.

### What a good run looks like

**User:** `/fuckscales-blender` a 5-second shot of a vintage pocket watch with labels on its parts, dark and moody (reference attached)

1. Check tools: image generator + Blender present.
2. Read § L1 "Labelled hero object", write the frame prompt, generate at 4K with their reference, show it.
3. On yes: write the brief, read § T, `create_project("pocket-watch")`, `setup_shot(seconds=5)`, build in small `run_python` steps.
4. `check_in_frame`, draft stills while building, final still on the hero frame, compare, fix, show.
5. On approval: read the estimate, `render_animation`, check first frames, `encode_video`, report every path.

---

## T — Tool map and Blender playbook

### The tools (Scales Blender MCP)

| Tool | Use it for |
|---|---|
| `blender_status` | First call. Confirms connection, Blender version, ffmpeg |
| `create_project(name)` | Second call. Makes `Downloads/<name>/` + `stills/` + `frames/`, saves the .blend |
| `setup_shot(seconds, vertical, samples, transparent…)` | Resolution, fps, frame range, Cycles + denoise + GPU, PNG frames |
| `run_python(code)` | Everything you build. Variables persist between calls; the last bare expression is returned |
| `scene_info` / `object_info(name)` | Look before you change; confirm what a step actually did |
| `import_model(path)` | User's models; tells you if there's a rig and which textures are missing |
| `add_haze(density)` | Volume cube so beams read and the subject sits in air |
| `finish_look(bloom, vignette)` | Compositor bloom + vignette, correct for Blender 4.x or 5.x |
| `check_in_frame` | Text/labels/cards inside the frame at first/middle/last frame |
| `render_still(frame, quality)` | `"draft"` while iterating, final for approval + render-time estimate. You see the image |
| `viewport_snapshot` | Instant look at the 3D view, no render |
| `render_animation` → `render_status` → `encode_video` | Background render, progress/ETA, MP4 |
| `list_fonts(query)` | Pick real installed fonts for each text role |

Work in **small steps**: one `run_python` for setup, one per group of objects, one for lights, one for the camera. Small calls are easy to check and redo. **Never render the animation inside `run_python`**; it freezes Blender and the call times out.

### Start of every shot

```
blender_status
create_project("<shot-name>")
setup_shot(seconds=5)            # 3840x2160 30fps Cycles 128 spp, denoise, GPU
```

Then clear the default scene in your first `run_python`:

```python
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
s = bpy.context.scene
s.view_settings.view_transform = "AgX"     # "Standard" for flat/cartoon/game looks
try: s.view_settings.look = "AgX - Medium High Contrast"   # a little more punch; skip if not offered
except TypeError: pass
```

Frame counts at 30 fps: 3 s = 90 · 4 s = 120 · 5 s = 150 · 6 s = 180 · 8 s = 240.

### Helpers worth defining once (they persist)

```python
import bpy, math
from mathutils import Vector
S = bpy.context.scene

def mat(name, color=(0.8,0.8,0.8), rough=0.5, metal=0.0, emit=None, strength=1.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = strength
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
    return m

def key(ob, path, frame, value, index=-1):
    setattr(ob, path, value) if index == -1 else getattr(ob, path).__setitem__(index, value)
    ob.keyframe_insert(path, frame=frame, index=index)

def ease_all(ob, kind="BEZIER", easing="EASE_IN_OUT"):
    ad = ob.animation_data
    for fc in fcurves_of(ad.action) if ad and ad.action else []:
        for k in fc.keyframe_points:
            k.interpolation = kind
            k.easing = easing

def fcurves_of(action):            # works on 4.x and 5.x (layered actions)
    try:
        fc = list(action.fcurves)
        if fc: return fc
    except Exception: pass
    out = []
    for L in action.layers:
        for st in L.strips:
            for bag in st.channelbags: out += list(bag.fcurves)
    return out

def text(body, size=0.2, font=None, name=None, align="LEFT", extrude=0.0):
    cu = bpy.data.curves.new(name or body[:20], "FONT")
    cu.body = body; cu.size = size; cu.align_x = align; cu.extrude = extrude
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    ob = bpy.data.objects.new(name or body[:20], cu); S.collection.objects.link(ob)
    return ob

def pop_in(ob, f, size=1.0, frames=14):     # overshoot pop
    for fr, sc in ((f, 0.0), (f + int(frames*0.6), size*1.08), (f + frames, size)):
        ob.scale = (sc, sc, sc); ob.keyframe_insert("scale", frame=fr)

def pop_out(ob, f_end, size=1.0, frames=8):
    ob.scale = (size,)*3; ob.keyframe_insert("scale", frame=f_end - frames)
    ob.scale = (0,0,0); ob.keyframe_insert("scale", frame=f_end)
```

### Bringing in the user's models

- `import_model(path)`. If it reports **no armature**, the model moves as one piece: tilt, rotate, drift. Don't try to bend limbs.
- Rigged: pose it out of the default A/T-pose before anything else; set an expression if the face has controls.
- Missing textures: look for a `textures/` folder or zip next to the model; unpack into the project folder and relink (`img.filepath = ...`). Still missing → plain fitting material (dark wood for furniture, worn steel for machines).
- Faceted statue look: duplicate, Decimate (ratio so ≈2,000 faces), shade flat, mirror-bright metal.
- Tiny background figures: decimated copies are enough and render faster.

### Making it look filmed

**Not a demo on black.** Never leave the world pure black. Large curved backdrop (a plane bent with a Simple Deform or a cyclorama) lit dimly, one clear key direction, `add_haze(0.01–0.03)`.

**Glass makes things behind it black.** In Cycles, glass casts a near-solid shadow. Fix on the glass material: Mix Shader (Glass → input 1, Transparent → input 2), Factor = Light Path **Is Shadow Ray**. Shadow rays pass through, so the dial behind stays lit.

```python
m = bpy.data.materials.new("GlassFix"); m.use_nodes = True
nt = m.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
g = nt.nodes.new("ShaderNodeBsdfGlass"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); lp = nt.nodes.new("ShaderNodeLightPath")
g.inputs["Roughness"].default_value = 0.03; g.inputs["IOR"].default_value = 1.45
nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs[0]); nt.links.new(g.outputs[0], mix.inputs[1])
nt.links.new(t.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o.inputs["Surface"])
```

**X-ray bodies.** Tinted glass shell with the same fix, and raise bounce limits or the inside goes black where rays run out:
`S.cycles.transparent_max_bounces = 32; S.cycles.transmission_bounces = 16; S.cycles.max_bounces = 16`.

**Haze and beams.** `add_haze(0.015)`, then raise until spot cones just read. Too much greys everything and slows renders a lot. For mist hugging a floor or planet surface, drive density by height (Gradient Texture on Z → Map Range → Density), thickest at the surface, gone a short way up.

**Edge glow that isn't cheap.** No uniform emissive halo. Use a real rim light behind the subject, or a slightly larger shell with Fresnel-driven emission (Layer Weight → Facing → emission strength), then let haze carry the falloff.

**Bloom and vignette.** `finish_look(bloom=0.3, vignette=0.25)`. Bright text and bulbs should glow; the whole frame shouldn't go milky. Bloom only shows on values above the threshold, so give glowing things emission strength 3–20.

**Grain and fireflies.** Denoiser + enough samples. Fireflies (stray bright pixels) aren't grain: `S.cycles.sample_clamp_indirect = 10` or raise samples.

**Depth of field.** Camera DOF on, focus object = an empty at the subject, f/2.8–f/5.6 for 4K. Animate the empty if focus travels. Check that everything the brief says must be sharp, is.

**Texture.** Flat colour reads fake. Layer Noise/Musgrave-style noise into Roughness and a Bump node for paper, wood, concrete, metal; add smudges to glass via a noise-driven roughness. Real artwork (covers, photos, labels) → image texture, generated if needed. Images as planes: `bpy.ops.image.import_as_mesh_planes(files=[{"name": fn}], directory=dir)` (4.2+).

**Paper and pages.** Give sheets thickness (Solidify 0.0008), a little curl (Simple Deform Bend) and offset. A page with things resting on it leaves by **sliding out**, never flipping. Afterwards look for stray strips, gaps or shadows across the spread.

**Light list.** Build every light the brief names and give each one job (key, rim, fill, kicker, practical). In the test still, confirm each is visibly doing that job.

Light starting points (Cycles, metres, Watts):
| Light | Typical |
|---|---|
| Key, area 1–2 m, 45° side, 30° up | 300–1500 W |
| Rim, area/spot behind subject | 1.5–3× key |
| Fill, large area opposite key | 10–20 % of key |
| Practical (lamp, screen) | emission 2–15 |
| World | very dim, 0.02–0.1 strength, tinted to the grade |

### Text, callouts and interface panels

- `list_fonts("Inter")`, `list_fonts("serif")` etc.; load real fonts. If no handwriting font exists, make the handwriting as an image texture (generate it), never a typed fallback.
- Callout = small dot (emissive sphere/circle) + leader line + label. Make the line a curve so it draws on by keyframing `bevel_factor_end` 0 → 1:

```python
def leader(p0, p1, name="Leader", width=0.004, color=(1,1,1)):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY"); sp.points.add(1)
    sp.points[0].co = (*p0, 1); sp.points[1].co = (*p1, 1)
    cu.bevel_depth = width; cu.bevel_factor_mapping_end = "SPLINE"
    ob = bpy.data.objects.new(name, cu); S.collection.objects.link(ob)
    ob.data.materials.append(mat(name + "_m", color, emit=color, strength=4))
    return ob
# draw on: ob.data.bevel_factor_end = 0 → keyframe_insert("bevel_factor_end") on ob.data, then 1 a few frames later
```

- Labels that must face the camera during an orbit: Copy Rotation constraint targeting the camera. Labels that follow a moving subject: parent to an empty that follows the subject, not to the camera.
- Interface panels are planes/thin slabs at **different distances** from the camera, some in front of the subject and some behind, so the move produces parallax.
- Scan lines on a face: thin horizontal lines shrink-wrapped to the surface so they follow its shape.
- After the camera is animated: `check_in_frame`. Fix by moving the label or tightening the orbit, then check again.

### Animation

- Every move on the timeline as keyframes. Ease camera moves (`ease_all(cam)`); constant speed reads robotic.
- Orbits: parent the camera to an empty at the subject and rotate the empty; push-in on the camera's local axis.
- Pop-in with overshoot (`pop_in`), stagger reveals 4–8 frames apart in the brief's order. Write each beat's frame number in the brief and build to those numbers.
- Flicker-on for lights and text: a few on/off keys with CONSTANT interpolation, then hold.
- Human-feeling motion (a figure looking around, a torch sweeping): slow drift + small irregular jitter + one quick move, offset in time per figure. Light leads, body follows a few frames later. Identical timing on every figure looks mechanical.
- Things that stay attached (threads, cables, leader lines to a moving subject) need their ends driven by the objects they join (Hook modifiers or constraints). Check attachment at several frames.
- A turning object shows its back. Design both sides.

### Checking your own work

Look before you show. After each stage take a draft still and compare with the reference, in this order:

1. **Layout**: is each element where it is in the reference, at the same size?
2. **Text**: every word present, spelled right, readable, right font role, inside the frame?
3. **Light**: direction, contrast, colour; subject readable; every named light visible doing its job?
4. **Finish**: grain low, bloom soft, vignette gentle, no fireflies, no stray strips or gaps.
5. **Traps**: go through the recipe's "Traps" line and the table in § R.

Fix what fails, re-render, and only then show the final still.

### Render budget

The final `render_still` times one frame. Stay under 3 hours:

| Clip | Frames | Max seconds per frame |
|---|---|---|
| 3 s | 90 | 120 |
| 4 s | 120 | 90 |
| 5 s | 150 | 72 |
| 6 s | 180 | 60 |
| 8 s | 240 | 45 |

Over budget, in this order: lower samples (64, then 32) and let the denoiser cover it → fewer bounces (`max_bounces` 6–8) → thinner or smaller haze → hide what the camera never sees (`hide_render`) → simpler volumes. **Lower the resolution last, and only with the user's agreement.**

### Background render, staying awake, encoding

- `render_animation()` saves and starts a separate Blender process; the open Blender stays usable. On macOS it keeps the computer awake by itself. On Windows/Linux **ask the user to turn sleep off** until it finishes.
- Poll `render_status`. When 3–4 frames exist, look at one (`render_still(frame=N, quality="draft")` if you can't open files). Right → let it run. Wrong → `stop_render`, fix, restart.
- When done: `encode_video()` (CRF 14 H.264, ffmpeg or Blender's sequencer). Poll until `running: false` and `output_exists: true`.
- Never report finished until the last frame exists and the MP4 exists.

### Final report

A short list: the MP4, the frames folder, the .blend (full paths), the render time, and anything that differs from the approved still.

---

## V — Version traps (Blender 4.2 → 5.x)

Check `blender_status` for the version first. If a call fails, it's usually one of these.

| Area | 4.2 – 4.5 | 5.x |
|---|---|---|
| EEVEE engine id | `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` (`setup_shot(engine="EEVEE")` handles both) |
| Animation curves | `action.fcurves` | Layered actions: `action.layers[].strips[].channelbags[].fcurves`. Use `fcurves_of()` from § T |
| Compositor | `scene.use_nodes = True`, `scene.node_tree` | `scene.compositing_node_group` (a node group with a Group Output). Use `finish_look` |
| Glare settings | properties (`glare_type`, `quality`, `mix`) | input sockets (`inputs["Type"] = "Bloom"`, `inputs["Strength"]`) |
| Mix colours in compositor | `CompositorNodeMixRGB` | `ShaderNodeMix` with `data_type = "RGBA"` |
| Video sequencer | `sequence_editor.sequences` | `sequence_editor.strips` |
| Video output | `image_settings.file_format = "FFMPEG"` | set `image_settings.media_type = "VIDEO"` first |
| Principled BSDF | `Emission Color`, `Subsurface Weight`, `Coat Weight` (4.0+ names) | same |
| Images as planes | core: `bpy.ops.image.import_as_mesh_planes` | same |
| Grease Pencil | v3 from 4.3: API changed | avoid for 2.5D characters; use flat curve/mesh cut-outs (§ F3) |

General rules:
- Look up an unfamiliar call before relying on memory: `print([p.identifier for p in bpy.types.X.bl_rna.properties])`, or inspect a node's `inputs`.
- Version-specific code: branch on `bpy.app.version >= (5, 0, 0)`.
- Colour management: AgX is the default view transform. Use **Standard** for flat cartoon/game looks (block-town, voxel, UI widgets) or colours wash out. Hex colours in the brief are sRGB; convert to linear for Base Color: `c = ((h/255 + 0.055)/1.055) ** 2.4` per channel (for values above 0.04045).

---

## L1 — Recipes: objects and forensics

Every recipe has the same parts: **Use for** · **Length** · **Frame prompt** (for the reference still) · **Build** · **Motion** (frame beats at 30 fps) · **Light & finish** · **Traps**. Swap in the user's subject and text.

### L1.1 Labelled hero object
- **Use for:** "show the parts of X": a watch, an engine, a camera, a skull, a sneaker.
- **Length:** 6 s (180 f), 16:9.
- **Frame prompt:** "Cinematic 4K product-documentary still of a [object] on a dark textured plinth, three-quarter view, shallow depth of field, thin white leader lines from points on the object to small labels: bold sans line '[PART 1]' with a lighter sub-line '[detail]', and [2–4 more]. Warm key from upper left, cool rim behind, faint haze, dark charcoal backdrop with soft falloff, subtle bloom on the label text, no grain."
- **Build:** user's model (or hard-surface build) on a bevelled plinth; curved backdrop; 3–5 callouts (dot + `leader()` + two text objects) on an empty per label, Copy Rotation to camera.
- **Motion:** camera orbit 25° + push-in 8 % over the whole shot, eased. Callout 1 dot pops f20, line draws f22–34, label pops f30; each next callout +18 f. Hold all from f120. Optional slow focus pull from object to first label at f20.
- **Light & finish:** key area 800 W warm, rim spot 2× key cool, fill 10 %; `add_haze(0.012)`; `finish_look(0.25, 0.25)`.
- **Traps:** labels drifting out of frame at the orbit's end (`check_in_frame`); leader lines that don't touch the surface; labels too small at 4K (cap height ≥ 1.8 % of frame height).

### L1.2 X-ray cutaway
- **Use for:** see-through anatomy or machinery: "what's inside a shark / a jet engine / a heart".
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K documentary x-ray still: a [subject] rendered as a translucent cyan glass shell with glowing internal [organs/parts] in warm amber and red, thin horizontal scan line passing over it, dark blue-black lab backdrop with haze, two small labels with leader lines '[PART]' / '[sub-line]', soft bloom, no grain."
- **Build:** user's model as the **outside**: tinted glass with the shadow-ray fix (§ T); internal parts built or supplied as separate meshes with emission 2–6; scan line = thin emissive plane shrink-wrapped or a ring that travels along the body.
- **Motion:** 0–30 f opaque skin, 30–60 f skin fades to glass (keyframe the Mix factor between opaque material and glass), internals brighten 45–75 f, scan line sweeps 60–120 f, labels on 100 / 120 f, slow drift + 15° orbit throughout.
- **Light & finish:** low key, strong cool rim; raise bounce limits (§ T); `finish_look(0.35, 0.3)`.
- **Traps:** black patches inside the shell (bounces too low); building the animal from scratch (use a model); internals clipping through the shell.

### L1.3 Exploded view
- **Use for:** how a product is put together.
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K studio still of a [product] exploded into its parts along one axis, each part floating with even gaps, clean soft grey cyclorama, soft overhead key and rim, crisp shadows on the floor, tiny labels on three parts, premium tech-ad look, no grain."
- **Build:** parts as separate objects; store assembled positions, then offsets along one axis (local Z or the product's long axis), larger gaps near the middle.
- **Motion:** assembled 0–20 f, parts separate 20–70 f with eased stagger (outer parts first, 3 f apart), slight rotation per part (±8°), labels 80–110 f, hold, optional re-assemble in the last 30 f.
- **Light & finish:** big soft area key overhead, two strip rims; floor catches soft shadows; `finish_look(0.15, 0.2)`.
- **Traps:** parts intersecting mid-move (check a draft at the midpoint); uneven gaps look sloppy.

### L1.4 Globe with highlighted region
- **Use for:** "where is X", a country, a shipping lane, a spread.
- **Length:** 8 s (240 f).
- **Frame prompt:** "4K still of Earth from space, night side with city lights, a glowing [colour] outline and fill over [region], thin atmosphere rim, soft mist at the limb, a small label '[REGION]' with leader line, deep navy space with faint stars, cinematic, no grain."
- **Build:** UV sphere (subdiv 6), Earth day/night textures if the user supplies them (else a stylised land mask from generated art); atmosphere = slightly larger sphere with Fresnel emission + volume; region = projected decal mesh or a mask image driving emission.
- **Motion:** globe rotates 20° over the shot, camera pushes 15 % toward the region, region outline draws 60–120 f, fill brightens 110–150 f, label 150 f.
- **Light & finish:** sun light from the side for a terminator line; `finish_look(0.35, 0.3)`.
- **Traps:** planet looking cut off (mist densest at surface, thin at edge); real country borders drawn sloppily: get the outline from data the user supplies.

### L1.5 Product turntable
- **Use for:** a hero reveal of a single product.
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K hero still of a [product] on a slowly turning glossy black disc, gradient backdrop from [accent] to black, sharp rim highlights tracing its silhouette, soft reflection on the floor, premium ad lighting, no text, no grain."
- **Build:** product + disc with glossy dielectric material; backdrop gradient (emission plane with gradient texture) behind.
- **Motion:** disc turns 60–90° eased; camera slow push-in 6 %; a light sweep (rim light animates across) 40–100 f.
- **Light & finish:** two strip lights as rims, one soft key; `finish_look(0.2, 0.25)`.
- **Traps:** blown-out reflections (lower strip strength); a back side that was never modelled.

---

## L2 — Recipes: archive and history

### L2.1 Photo parallax (old photo given depth)
- **Use for:** bringing an archive photo to life.
- **Length:** 5 s (150 f).
- **Frame prompt:** "The same photograph [describe] as a 4K film still with gentle depth, foreground figure slightly separated from the background, warm sepia grade, soft dust in the air, subtle vignette."
- **Build:** split the photo into 2–4 layers (subject cut-outs with alpha + a cleaned background plate, generated fill where the subject was removed) as image planes at different depths; or one subdivided plane with a Displace modifier from a depth map.
- **Motion:** camera dolly 10 % + slight lateral drift; layers don't move themselves; dust particles drift.
- **Light & finish:** emission-based planes (photos shouldn't be re-lit); sepia grade via `finish_look` + a colour ramp if needed.
- **Traps:** visible stretching at layer edges (keep moves small); holes where the subject was cut out (fill the plate first).

### L2.2 Front-page reveal
- **Use for:** "the headline that changed everything".
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K close still of a vintage broadsheet front page lying on a dark wooden desk, original masthead '[PAPER NAME]', huge headline '[HEADLINE]', columns of small text and one halftone photo, warm desk-lamp key, shallow focus with the headline sharp, dust in the light, paper fibre visible."
- **Build:** page as an image texture (generate it with the exact headline and an **invented** masthead), plane with Solidify + slight Bend; desk with wood material; lamp practical.
- **Motion:** page slides in from the edge 0–30 f and settles, camera starts close on the masthead and pushes/tilts down to the headline 30–120 f, focus follows.
- **Light & finish:** warm lamp key, cold window fill; `finish_look(0.15, 0.35)`.
- **Traps:** a real newspaper's masthead (invent one); headline spelling; flat paper with no fibre bump.

### L2.3 Period TV with footage
- **Use for:** showing the user's footage as "broadcast at the time".
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K still of a 1960s wood-cabinet television in a dim living room, the curved screen showing [footage subject] with faint scan lines and glow, warm lamp in the background, dust in the air, nostalgic film grade."
- **Build:** TV body hard-surface; screen = curved plane with the user's video as an image sequence/movie texture (Image Texture, source MOVIE, auto refresh) + emission + a scanline overlay; glass front with the shadow-ray fix.
- **Motion:** slow push-in from the room to fill the frame with the screen; screen flickers on 0–12 f.
- **Light & finish:** the screen is the key light (emission 3–6) + warm practical lamp; light haze.
- **Traps:** footage too dark through the glass (shadow-ray fix + raise emission); the video not playing (`image_user.use_auto_refresh = True`, frame count set).

### L2.4 Strategy table (war room)
- **Use for:** plans, battles, heists, campaigns.
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K top-three-quarter still of a large strategy table covered by a parchment map, wooden unit markers and small flags, arrows drawn in red, a hanging lamp pooling light in the centre, faces out of frame, smoky air, dramatic chiaroscuro."
- **Build:** map image on a slightly curled plane, markers as bevelled blocks/flags; arrows as curves drawing on.
- **Motion:** camera cranes down 10 % and orbits 15°; markers slide along paths 40–120 f; arrows draw 60–110 f.
- **Light & finish:** single warm spot overhead, everything else falls off; `add_haze(0.02)`.
- **Traps:** markers floating above the map (snap to surface); flat overhead light (keep it a pool).

### L2.5 Terrain flyover
- **Use for:** a journey, a border, a mountain, a valley.
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K aerial still flying low over [terrain] at golden hour, long shadows across ridges, light mist in the valleys, a thin glowing route line on the ground, atmospheric perspective fading to the horizon."
- **Build:** heightmap (user-supplied or generated) → subdivided plane + Displace; or the A.N.T. Landscape add-on if installed. Mist = volume with height gradient. Route = curve shrink-wrapped to the surface.
- **Motion:** camera follows a curve path (Follow Path constraint) low over the ground; route line draws ahead of the camera.
- **Light & finish:** low sun, warm; world sky tinted; `finish_look(0.2, 0.25)`.
- **Traps:** visible terrain edges (extend past the view); mist hiding the horizon (keep it in valleys).

---

## L3 — Recipes: case files

### L3.1 Dossier on a desk, page reveal
- **Use for:** "the file on X", investigations, profiles.
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K top-down still of a worn manila case file open on a dark desk, paper-clipped photo, typed pages with one handwritten red note in the margin '[NOTE]', a 'CLASSIFIED'-style rubber stamp of an invented agency, desk-lamp key from the left, dust, paper fibre."
- **Build:** folder + 3–4 sheets (image textures with the user's text), Solidify + curl; clip; stamp as image decal.
- **Motion:** camera top-down, slow push-in + 8° rotation; top sheet **slides off** 60–100 f to reveal the next; stamp pops 110 f.
- **Light & finish:** lamp key, faint cool fill; `finish_look(0.12, 0.35)`.
- **Traps:** page flip with objects on it (slide instead); typed font used for handwriting; real agency seals.

### L3.2 Evidence board with string
- **Use for:** connecting people, places, events.
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K still of a cork evidence board: pinned photos, index cards, a map fragment, red string linking them pin to pin, one card circled in marker '[KEY CLUE]', moody side light, shallow depth of field."
- **Build:** cork material (noise bump), items as image planes with pins; strings as curves between pin empties (Hook modifiers), so they stay attached.
- **Motion:** camera slides along the board left-to-right with slight push; strings draw on in sequence 30–140 f; final circle draws 140–160 f.
- **Light & finish:** low raking key to show cork texture; `finish_look(0.1, 0.3)`.
- **Traps:** strings detaching from pins mid-move; too many items (6–9 max).

### L3.3 Light table collage
- **Use for:** layered evidence: negatives, x-rays, transparencies.
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K top-down still of a glowing light table with overlapping film negatives, a contact sheet, a loupe and a grease-pencil circle around one frame, cool white glow from below, dark room."
- **Build:** table top = emission plane; films = image planes with alpha + slight transparency; loupe = glass with shadow-ray fix.
- **Motion:** films slide in and settle one after another 0–90 f; loupe slides over the key frame 90–130 f.
- **Light & finish:** the table is the key; very little else; `finish_look(0.3, 0.3)`.
- **Traps:** everything blown out (table emission 1.5–3, not more).

### L3.4 Character with floating displays
- **Use for:** a detective/hacker/analyst surrounded by data.
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K cinematic still of a [silhouetted/hooded figure] in a dark room surrounded by floating translucent screens at different depths showing maps, faces blurred, data columns, cyan UI glow on the figure, haze, shallow depth of field."
- **Build:** user's character model or a silhouette; panels = thin emissive slabs with UI textures (generated), placed in front of **and** behind the figure at 3+ depths.
- **Motion:** camera orbit 20° + push; panels pop in staggered 10–60 f and drift slightly; one panel swings to the front 100 f.
- **Light & finish:** panels light the figure (cyan), warm rim from behind; `add_haze(0.02)`; `finish_look(0.35, 0.3)`.
- **Traps:** panels as a flat overlay (they must parallax); diagonal wireframes on the face.

### L3.5 Shattered-glass title card
- **Use for:** chapter titles, episode cards.
- **Length:** 4 s (120 f).
- **Frame prompt:** "4K title card: a pane of glass shattering into shards in front of a dark backdrop, behind it the title in light serif '[TITLE]' over a bold sans sub-line '[SUBTITLE]', shards catching rim light, slow-motion feel."
- **Build:** glass plane fractured (Cell Fracture add-on if available; else pre-cut shards via a Voronoi script), rigid body or keyframed outward drift; text behind.
- **Motion:** glass intact 0–15 f, shatters 15–60 f in slow motion, title revealed and pushes in 2 % to 120 f.
- **Light & finish:** strong rim lights to catch shard edges; `finish_look(0.3, 0.3)`.
- **Traps:** shards too uniform (vary size); text hidden by shards at the hero frame.

---

## L4 — Recipes: maps and data

### L4.1 Route trace on a map
- **Use for:** journeys, trade routes, escapes.
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K still of a vintage paper map on a desk, a red route line drawn from [A] to [B] with a small ship/plane icon at its head, place labels in a serif, paper texture, warm light, shallow focus at the route head."
- **Build:** map image (generated or user-supplied) on a plane with paper bump; route = curve with `bevel_factor_end` animated; icon follows the curve (Follow Path, offset synced to the draw).
- **Motion:** camera tracks the route head with slight lag; route draws 20–150 f; labels pop as the route reaches them.
- **Light & finish:** soft warm key; `finish_look(0.15, 0.3)`.
- **Traps:** icon out of sync with the line head (drive both from one value); labels on the wrong spot.

### L4.2 Bar chart rise
- **Use for:** comparisons with numbers.
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K still of a 3D bar chart on a dark glossy floor, [N] bars in a muted palette with one accent bar, values on top in bold sans, thin baseline and gridlines, soft reflections, haze."
- **Build:** bevelled cubes scaled in Z from a base (origin at the bottom); value labels that count up, baked as one text object per shown value with keyed visibility (see L6.5), stepping every 2 f.
- **Motion:** bars rise one after another 10–90 f with overshoot; numbers count up with them; camera pushes 8 % and orbits 10°.
- **Light & finish:** accent bar emission rim; `finish_look(0.25, 0.25)`.
- **Traps:** values not matching bar heights (compute from data); numbers out of frame at the end.

### L4.3 Line graph draw
- **Use for:** trends over time.
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K still of a glowing line graph drawing across a dark grid, the line in [accent] with a bright head and a soft area fill below, year labels along the bottom, one annotated spike '[EVENT]'."
- **Build:** curve from data points (POLY spline, smoothed), bevel for thickness, `bevel_factor_end` animated; area fill = mesh below the line revealed by an animated mask or scale.
- **Motion:** line draws 15–120 f; camera follows the head slightly; annotation pops when the head passes the spike.
- **Light & finish:** emission line strength 5–10; `finish_look(0.4, 0.25)`.
- **Traps:** jagged line (more points + smoothing); labels colliding.

### L4.4 Timeline rail
- **Use for:** sequences of dates/events.
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K still of a long glowing timeline rail receding into depth, date markers with small cards above each '[YEAR] — [event]', camera low and close to the rail, dark backdrop, haze, bloom on the markers."
- **Build:** rail = long thin emissive mesh; markers at intervals; cards Copy Rotation to camera.
- **Motion:** camera dollies along the rail; each card pops as the camera arrives; date numbers flicker on.
- **Light & finish:** markers are the lights; `add_haze(0.015)`; `finish_look(0.35, 0.3)`.
- **Traps:** cards unreadable at speed (slow down; 1.5–2 s per card).

### L4.5 Crowd statistic (people as numbers)
- **Use for:** "1 in 5 people…".
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K top-three-quarter still of a grid of [N] simple matte figures on a pale floor, [k] of them lit in [accent], a large number '[1 IN 5]' floating above in bold sans, soft shadows."
- **Build:** one simple figure mesh (capsule body + sphere head) instanced on a grid (Geometry Nodes Instance on Points, or linked duplicates); accent material on a random/selected subset.
- **Motion:** figures pop in as a wave 0–60 f, accent subset lights 70–100 f, number pops 100 f, camera pulls back 10 %.
- **Light & finish:** soft daylight; `finish_look(0.15, 0.2)`.
- **Traps:** too many objects slowing the scene (instances, not copies).

---

## L5 — Recipes: brand and type

### L5.1 Logo reveal
- **Use for:** the user's own logo or an invented brand.
- **Length:** 4 s (120 f).
- **Frame prompt:** "4K still of a [user's logo] as a brushed-metal 3D emblem emerging from darkness, a light sweep across its bevel, haze behind, [accent] rim, premium intro feel."
- **Build:** import the logo SVG (`bpy.ops.import_curve.svg`), extrude 0.05–0.1, bevel; metal material with noise roughness.
- **Motion:** logo emerges from dark (key light fades up 0–40 f), light sweep 40–80 f, tiny push 2 %.
- **Light & finish:** moving strip light for the sweep; `finish_look(0.3, 0.35)`.
- **Traps:** using a real company's logo that isn't theirs; SVG holes filled wrong (check fill mode).

### L5.2 Kinetic quote
- **Use for:** a quote or a hook line, word by word.
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K still of a short quote in large type '[QUOTE]' with one key word in [accent], the words standing at slightly different depths in a dark hazy space, light serif with bold sans attribution '— [NAME]'."
- **Build:** one text object per word, placed at varied depths; key word emission.
- **Motion:** words pop in on the voice timing (5–8 f apart), camera drifts so depth reads; attribution last.
- **Light & finish:** soft key; `finish_look(0.3, 0.3)`.
- **Traps:** depth making the sentence unreadable (keep depth offsets small); attributing quotes to real people they didn't say.

### L5.3 Lower third overlay (transparent)
- **Use for:** name/title bars over the user's footage.
- **Length:** 4 s (120 f), **transparent**.
- **Frame prompt:** (none needed; describe in the brief) a bar with name in bold sans and role in lighter sans, accent stripe, slight 3D depth.
- **Build:** `setup_shot(seconds=4, transparent=True)`; bar = thin bevelled slab; text objects; no backdrop, no haze.
- **Motion:** stripe wipes in 0–10 f, bar slides 6–20 f, text slides 12–26 f, hold, exit reversed in the last 12 f.
- **Light & finish:** no vignette (it's an overlay): `finish_look(0.15, 0)`; deliver PNG frames with alpha **and** a ProRes 4444/QuickTime if asked (encode separately with ffmpeg `-c:v prores_ks -profile:v 4444`).
- **Traps:** MP4 has no alpha (deliver frames or ProRes); text too close to frame edges.

### L5.4 Phone screen mockup
- **Use for:** showing an app/screen in a hand-free 3D phone.
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K still of a modern smartphone floating at a slight angle in a soft gradient space, its screen showing [screen], glossy edges catching light, soft shadow below, clean premium ad look."
- **Build:** rounded-rect phone body (bevelled cube), screen = emission plane with the user's screenshot or screen recording (movie texture); glass with mild reflection.
- **Motion:** phone rotates 15° and rises slightly, screen content scrolls (UV offset) or plays the recording.
- **Light & finish:** strip rims; `finish_look(0.2, 0.2)`.
- **Traps:** real phone-brand design details/logos; screen too dark (emission 1.5–2.5).

### L5.5 Versus comparison
- **Use for:** A vs B.
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K split still: [A] on the left lit warm, [B] on the right lit cool, a glowing vertical divider, 'VS' in bold condensed type in the middle, a stat under each, dark backdrop with haze."
- **Build:** two subjects on plinths, divider emissive bar, stats as text.
- **Motion:** divider draws 0–20 f, subjects slide in from their sides 15–45 f, VS slams in 45 f with overshoot, stats count up 70–110 f.
- **Light & finish:** warm key left, cool key right; `finish_look(0.3, 0.3)`.
- **Traps:** uneven visual weight (match sizes); stats unreadable.

---

## L6 — Recipes: 3-second UI widgets

All widgets: 3 s (90 f), pop in with overshoot by f15, do their thing, shrink away in the last 8 f. Usually `transparent=True` so they sit over footage; otherwise a dark blurred backdrop. Clean medium sans, one accent colour, thin strokes, subtle depth (2–3 layers at different Z), `finish_look(0.35, 0)`.

**Rendering a pack:** build each widget in its own collection in one .blend; for each, set `hide_render` on the others, render into its own `frames/<widget>/` (set `S.render.filepath` per widget via `run_python`, then `render_animation`), encode each, then concatenate if asked.

### L6.1 Fingerprint scan
- **Frame prompt:** "UI widget: rounded dark glass card with a fingerprint icon, a bright scan line moving down over it, a progress ring filling, label 'SCANNING…' turning to 'MATCH 98%' in [accent]."
- **Build:** fingerprint as curves (concentric arcs with gaps); scan line = emissive plane masked to the card; ring = curve circle with `bevel_factor_end`.
- **Motion:** pop 0–15 f, scan 15–60 f, ring fills with it, text swaps 62 f with a flash, exit 82–90 f.
- **Traps:** scan line leaking outside the card (parent + mask by boolean/geometry).

### L6.2 Radar / map scan
- **Frame prompt:** "UI widget: circular radar over a dark stylised map, a rotating sweep wedge in [accent], three blips appearing, coordinates ticking in monospace."
- **Build:** disc + rings + crosshair; sweep = emissive wedge mesh with gradient alpha; blips = emissive dots that flash when the sweep passes.
- **Motion:** sweep rotates 1.2 turns 10–80 f; blips light on pass; coordinates text changes every 3 f.
- **Traps:** blips lighting before the sweep reaches them (compute their angle).

### L6.3 Six-digit code entry
- **Frame prompt:** "UI widget: six rounded boxes, digits typing in one by one, the active box outlined in [accent], then all boxes flash and a check mark appears."
- **Build:** six bevelled boxes, digit text objects, outline as slightly larger box with emissive edges.
- **Motion:** digits pop 15, 22, 29, 36, 43, 50 f; flash 58 f; check draws 60–72 f.
- **Traps:** digits misaligned in boxes (`align_x = "CENTER"`, `align_y = "CENTER"`).

### L6.4 Lock to unlock
- **Frame prompt:** "UI widget: a padlock icon in a glass circle, shackle lifting open, ring turning from red to [accent], label 'ACCESS GRANTED'."
- **Build:** lock body + shackle (curve/torus segment); colour via keyframed emission.
- **Motion:** shake 15–30 f, shackle lifts 35–50 f, colour shift 40–55 f, label 55 f.
- **Traps:** red/green alone for colour-blind viewers (also change the icon).

### L6.5 Counter / loading
- **Frame prompt:** "UI widget: a large number counting from 0 to [N] in bold sans with a thin progress bar beneath in [accent], tiny label '[UNIT]'."
- **Build:** bake the count: one text object per displayed value, each shown for its frames by keyframing `hide_render` / `hide_viewport` (CONSTANT). Frame-change handlers don't run in background renders.
- **Motion:** ease-out count 10–70 f, bar fills in sync, hold, exit.
- **Traps:** handler-based counters that work in the viewport but not in the background render (bake it).

---

## L7 — Recipes: worlds and metaphors

### L7.1 City at night
- **Use for:** scale, economy, "in a city of millions…".
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K aerial still of a dense city at night, warm window grids, streets as light threads, light fog between towers, one district glowing [accent], camera high and slowly descending."
- **Build:** procedural blocks (Geometry Nodes grid with random heights, or a script placing boxes); windows via a brick/voronoi texture into emission with random on/off; streets as emissive lines.
- **Motion:** slow descent + forward drift; accent district brightens 90–130 f.
- **Light & finish:** moonlight blue key very low; windows do the work; `add_haze(0.01)`; `finish_look(0.4, 0.3)`.
- **Traps:** all windows on (randomise 30–60 % lit); repeating pattern visible (vary block sizes).

### L7.2 Neural network / glowing nodes
- **Use for:** AI, networks, ideas spreading.
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K still of a 3D network of glowing nodes connected by thin lines, pulses of light travelling along the lines, depth of field with near nodes blurred, dark space with haze."
- **Build:** points in layers/cloud, nearest-neighbour edges as curves, pulses as small emissive spheres following the curves (Follow Path with offset animation).
- **Motion:** camera drifts through the network; pulses fire in waves.
- **Light & finish:** emission only; `finish_look(0.45, 0.3)`.
- **Traps:** too dense (cap edges per node at 3–4); everything the same brightness.

### L7.3 DNA helix (or any science subject)
- **Use for:** biology, genetics, "it's in your DNA".
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K still of a glossy DNA double helix twisting in a dark blue space, base pairs in four soft colours, depth of field, light particles floating, cinematic science-documentary look."
- **Build:** two backbones as curves along a helix (parametric points), base-pair cylinders between, Array + Curve modifiers or a script.
- **Motion:** helix rotates 90°, camera tracks along it.
- **Light & finish:** soft key + cool rim; `finish_look(0.3, 0.3)`.
- **Traps:** wrong-handed helix (DNA is right-handed); pairs not connecting both strands.

### L7.4 Domino chain
- **Use for:** chain reactions, "one decision led to…".
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K low-angle still of a long curving line of dominoes falling one after another on a dark polished floor, the last domino huge, warm key light, shallow depth of field."
- **Build:** dominoes along a curve (Array + Curve, then apply), growing in size; rigid body simulation (bake it!) or keyframed rotations with a time offset per domino.
- **Motion:** camera tracks along the fall; last giant domino falls in slow motion.
- **Light & finish:** warm low key, rim on edges; `finish_look(0.2, 0.3)`.
- **Traps:** an unbaked simulation renders differently in the background (bake to keyframes: Object → Rigid Body → Bake To Keyframes).

### L7.5 Money stacks
- **Use for:** wealth, cost, scale of money.
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K still of tall stacks of banknotes (invented design, no real currency) on a dark marble table, one stack rising higher than the rest, warm overhead light, dust in the air."
- **Build:** one note mesh with a generated invented-banknote texture, instanced into stacks; heights from the user's numbers.
- **Motion:** stacks grow from the table 10–90 f (scale Z with origin at base), camera cranes up with the tallest.
- **Light & finish:** warm spot overhead; `add_haze(0.015)`.
- **Traps:** real currency designs (invent them); obvious repetition (randomise slight rotation per note).

---

## L8 — Recipes: figures and story beats

### L8.1 Astronaut adrift with a menu
- **Use for:** "game over", isolation, "what if you got lost in space".
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K still of a lone astronaut drifting slowly in deep space with Earth's limb below, a floating retro game menu beside them reading 'GAME OVER' / 'CONTINUE? 9' in a pixel font, the menu at a different depth, cold rim light, faint stars."
- **Build:** user's astronaut model (or a stylised silhouette); menu = emissive panels with pixel-font text at a different depth than the figure.
- **Motion:** figure rotates slowly on two axes, camera drift; menu flickers on 40 f, countdown digit changes every 30 f.
- **Light & finish:** hard sun key from one side, Earth-glow fill; `finish_look(0.35, 0.3)`.
- **Traps:** menu as a flat overlay; a stiff figure (add slow irregular rotation).

### L8.2 Collectible card flip
- **Use for:** introducing a person/character/item as a "card".
- **Length:** 5 s (150 f).
- **Frame prompt:** "4K still of a glossy collectible card floating at an angle, holographic foil sheen, original art of [subject], name '[NAME]', stat lines, rarity badge, dark backdrop with haze, rim light tracing the edge."
- **Build:** card = thin bevelled slab; front and **back** both designed (generated art); foil = thin-film/iridescent effect via Layer Weight driving a colour ramp.
- **Motion:** card spins in 0–40 f, settles facing camera, slow tilt shows foil sheen 40–150 f.
- **Light & finish:** moving rim light; `finish_look(0.3, 0.3)`.
- **Traps:** blank back when it spins; real trading-card brand frames (invent the frame).

### L8.3 Puppet strings
- **Use for:** control, manipulation, "who's really pulling the strings".
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K still of a giant hand above holding a wooden puppet control bar, thin strings down to a [subject] below, a small callout card following the subject '[LABEL]', dramatic top light, dark haze."
- **Build:** hand model **supplied** (or a silhouette treatment); control bar wood; strings = curves hooked to bar ends and subject points; callout parented to an empty following the subject.
- **Motion:** bar tilts, strings follow, subject jerks slightly; callout follows.
- **Light & finish:** hard top light; `add_haze(0.02)`.
- **Traps:** strings detaching (hooks on both ends); a hand built from scratch.

### L8.4 Miniature room (diorama)
- **Use for:** "inside the life of…", cut-away rooms, timelines of a home.
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K tilt-shift still of a miniature cut-away room on a pedestal: tiny furniture, warm lamp inside, window glow, details like books and a mug, very shallow depth of field, soft studio backdrop."
- **Build:** room box with one wall and the ceiling removed, simple props; strong DOF (f/1.4 at short focus distance) for the miniature feel.
- **Motion:** slow orbit 30°, lamp flickers on at 20 f.
- **Light & finish:** interior practical + soft outside key; `finish_look(0.25, 0.3)`.
- **Traps:** DOF too weak (the miniature look comes from it); empty room (props sell it).

### L8.5 Tiny figures in a huge set
- **Use for:** scale, being lost, mazes, giant machines.
- **Length:** 6 s (180 f).
- **Frame prompt:** "4K wide still of a vast [maze/hall/machine] with tiny figures with torches searching at its base, light beams cutting through dust, epic scale, cold ambience with warm torch pools."
- **Build:** set from instanced modules; figures = decimated simple models; torches = spot lights parented to figures.
- **Motion:** camera cranes up and back; figures stand and look around (not walk); torch beams sweep with jitter.
- **Light & finish:** dim cold ambience, warm spots, `add_haze(0.02)` so beams show.
- **Traps:** stiff walking (don't walk them); beams invisible (haze).

---

## F — Story-Short formats

A single shot is § L. A **story Short** is 30–75 s of narrated, captioned video with many cuts. All six formats share one pipeline (F0); each format then sets its own look and structure.

### F0 — The shared pipeline

**1. Ask (one message):**
- The story in one line, or "pitch me 3". Every pitch is the user's own story, never a remake of an existing video.
- Length (default per format).
- Voice: **free** (Kokoro, runs locally) or **ElevenLabs** (their key, ~$0.15–0.30 per Short). No voice tool? They can record it themselves, or you deliver silent + script.
- Music: they supply a royalty-free track, or none.

**2. Script + beat sheet first.** Write the script (one line = one visual) and a beat sheet with seconds. Show both. **Nothing gets built until they say yes**; this is the cheapest place to fix the story.
Write numbers twice where they're spoken: caption form "11:58 PM" and spoken form "eleven fifty-eight P M" for the voice.

**3. Voice → word timings.** Do these with a shell if the session has one; otherwise run them from Blender with `run_python` + `subprocess` (Blender's Python can `pip install` into a user folder).

```bash
pip install kokoro soundfile faster-whisper
```
```python
# voice.py — Kokoro (free) → vo.wav
from kokoro import KPipeline; import soundfile as sf, numpy as np
pipe = KPipeline(lang_code="a")                      # American English
audio = [a for _, _, a in pipe(open("script.txt").read(), voice="am_michael", speed=1.08)]
sf.write("vo.wav", np.concatenate(audio), 24000)
```
```python
# words.py — word timings → words.json
from faster_whisper import WhisperModel; import json
m = WhisperModel("small", compute_type="int8")
segs, _ = m.transcribe("vo.wav", word_timestamps=True)
json.dump([{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in s.words], open("words.json", "w"))
```

**4. Shot list from timings.** Each shot gets a start and end frame from the word timings (frame = round(t × 30)). Cut on every sentence that changes the idea. Keep each format's cut-length rules.

**5. Build in one .blend** (`create_project`, then `setup_shot(vertical=True, seconds=<VO length>, engine=...)`, see each format):
- Each **set** is a collection. Each **character** is a collection you duplicate (Shift-D-style copies, or linked duplicates for repeats).
- **One camera per shot**, and timeline markers bound to cameras, so one render contains every cut:
```python
def shot(name, frame, cam):
    m = S.timeline_markers.new(name, frame=frame); m.camera = cam
```
- Something moves in **every** frame (camera push 5–15 % per shot, idle bob, blink). No frame where nothing moves.
- Draft-check with `render_still(frame=…, quality="draft")` on 4–6 key frames before rendering everything.

**6. Render** (`render_animation`). Vertical 1080×1920 (`setup_shot(width=1080, height=1920)`): 4K isn't needed for Shorts and quadruples render time.
- Flat/toon formats → **EEVEE**: ≈0.3–1.5 s/frame, so a 60 s Short renders in 10–45 min.
- 3D-lit formats → **Cycles 32–64 samples** + denoise, budget ≤ 4 s/frame (2 h for 60 s).

**7. Captions, audio, assembly** (ffmpeg on their machine):
```python
# captions.py — words.json → captions.ass (one word at a time; edit style per format)
import json
W = json.load(open("words.json"))
KEY = {"never","dead","gone","money","secret"}           # words to colour (per story)
def t(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return f"{h}:{m:02d}:{s:05.2f}"
head = """[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginV
Style: W,Montserrat ExtraBold,104,&H00FFFFFF,&H00000000,&H99000000,1,1,13,4,5,0
[Events]
Format: Layer, Start, End, Style, Text
"""
rows = []
for i, w in enumerate(W):
    end = W[i+1]["s"] if i+1 < len(W) else w["e"] + 0.4
    word = w["w"].strip(".,!?").title()
    if word.lower() in KEY: word = r"{\c&H241CEC&}" + word          # BGR hex (#EC1C24 red)
    rows.append(f"Dialogue: 0,{t(w['s'])},{t(end)},W,{{\\pos(540,1229)\\fscx118\\fscy118\\t(0,90,\\fscx100\\fscy100)}}{word}")
open("captions.ass", "w").write(head + "\n".join(rows))
```
```bash
# frames + voice + music (ducked) + captions → final, loudness -14 LUFS
ffmpeg -framerate 30 -i frames/frame_%04d.png -i vo.wav -i music.mp3 -filter_complex \
 "[2:a]volume=0.18[m];[1:a][m]amix=inputs=2:duration=first,loudnorm=I=-14:TP=-1.5[a];[0:v]ass=captions.ass[v]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k final.mp4
```
(No music: drop `-i music.mp3` and use `[1:a]loudnorm=I=-14:TP=-1.5[a]`.)

**8. Watch the whole thing before "done".** Contact sheet, one frame every 0.5 s:
```bash
ffmpeg -i final.mp4 -vf "fps=2,scale=270:-1,tile=8x8" -frames:v 1 sheet_%02d.png
```
Look for: props sinking into floors, the camera inside a head, a frame where nothing moves, captions covering faces, text spelled wrong, a cut that lands mid-word.

**9. Deliver** `final.mp4`, the .blend, `script.txt`, `captions.ass`, with full paths. Suggest the title (hides the ending) and the first comment.

---

### F1 — Block-Town Story (blocky-avatar story Shorts)

- **Look:** a town of plain parts in saturated flat colours, like a screen recording of a block game, **all original**: no game logos, catalogue faces, or assets.
  - Characters: R6-style block avatars built from bevelled cubes (head 1×1×1, torso 2×2×1, limbs 1×2×1, bevel 0.04). Faces are flat black mesh shapes a hair in front of the head (eyes: flattened spheres; mouth: curve). Expressions = swap face shape sets by keyframing `hide_render` (CONSTANT).
  - Sets: flat colours, two-tone noisy grass (#3D8C21 → #4FA32B), sky gradient #B8D9FF horizon → #3378F7 overhead, warm sun strength 3–4 at ~42°.
  - `setup_shot(width=1080, height=1920, engine="EEVEE", view_transform="Standard")`. No motion blur, no depth of field.
- **Voice:** a kid narrating in first person, fast (~210 wpm), saying sound words out loud ("Pop!", "Swoosh!").
- **Captions:** one word at a time, Title Case, Montserrat ExtraBold ~104 px, white with 13 px black outline + soft shadow, key nouns red #EC1C24, centred at 64 % of the screen height. No full stops.
- **Structure (30–60 s, cut every 0.6–2.5 s, median ~1.2 s):**
  0 s the rule in one line ("In this town, if you ___, you ___") over a wide of someone already paying for it → 2–3 quick examples of the town living with it → "Me? I'm the ___" (narrator snaps into a pose on his word) → the incident in 3 fast shots, consequence lands on its word with a white puff → escalation, 3 cuts each bigger → at 60–70 % a reveal (new place or crowd) with one slow slide → music drops for 1–2 s, one sound lands → the twist → payoff and a last line that loops back to the first.
- **Motion:** blocky walk = limbs swing ±35° (CONSTANT-ish, snappy), body bob; arrivals with a white poof (small emissive spheres scaling out).
- **Night/horror variant:** sky #212B54 → #060917, cold moon, warm practicals (streetlamps, windows #FCC773) do the real lighting; the threat is one very tall thin matte-black figure with a glowing white face of your own design; narrator deep and serious, third person, no sound words.

### F2 — Voxel Drama (blocky-world dialogue Shorts)

- **Look:** a world of 1 m cubes with **16×16 pixel textures you generate in code** (grass, dirt, stone, planks, leaves, water, ore) with nearest-neighbour sampling, all original, no game textures or skins.
```python
import numpy as np, bpy
def pixel_tex(name, palette, seed=0):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(palette), (16, 16))
    px = np.array(palette, dtype=np.float32)[idx]            # (16,16,4) linear RGBA
    img = bpy.data.images.new(name, 16, 16, alpha=True); img.pixels = px[::-1].ravel()
    img.pack(); return img
# in the material: Image Texture node .interpolation = "Closest"
```
  - Characters: blocky voxel people with your own skins (each character owns one colour: purple / orange / pink for borders, headset, key caption words).
  - Sky 178,214,255 → 96,156,245, flat white box clouds, warm sun, `view_transform="Standard"`, EEVEE, no motion blur/DOF.
- **Voice:** pure dialogue, a different voice per character, no narrator.
- **Captions:** one word at a time, UPPERCASE, heavy sans 96 px, white with 12 px black outline, key words in the speaker's colour.
- **Structure (25–60 s, cut every 0.7–2.3 s):** 0 s the mean character is already in danger and screams for help → helper 1 arrives (low angle) and hints at what he did → **FLASHBACK** (sepia grade + tag) in a new place: he does the mean thing and it lands with a big physical payoff → back to now, helper 1 leaves → repeat with helper 2–3 → last-second twist → end on a line that asks the viewer to choose.
- **Optional split screen:** top 640 px = talking avatar of whoever speaks, in a dark gaming room, border in their colour; bottom 1080×1280 = the action. Render the two as separate cameras into separate frame folders and stack with ffmpeg `vstack`.

### F3 — 2.5D Cartoon Story (flat characters in a 3D toon world)

- **Look:** flat 2D cartoon people (white round heads, dot eyes, simple bodies, dark ink outline) acting inside lit, dressed 3D toon sets, with one camera that keeps **travelling** instead of cutting.
  - Sets: one connected world per story built from boxes, cylinders and extrusions. **EEVEE** toon shading: Principled → Shader to RGB → Color Ramp (Constant, 3–4 steps, darkest step never black) → Emission. Ink outlines: Solidify (thickness −0.03, flip normals, material offset) + a dark #2a2230 outline material with backface culling. Dress every corner with props and scatter clutter (instanced).
  - Characters: flat cut-outs, either curve shapes (fill both sides, emission material) or image planes drawn by you, parented part by part (head, torso, arms, legs) to an empty "rig" so you can pose and walk them. They always turn to face the camera's side (Locked Track constraint on Z).
  - `view_transform="Standard"`, warm sun + soft sky fill; sun-direction shading on characters is optional polish.
- **Voice:** one storyteller, warm and conversational, ~165–180 wpm.
- **Captions:** 1–2 words at a time, bold rounded sans, white with dark outline, lower third.
- **Story:** true and little known. Someone does something that looks ridiculous, someone mocks them, the reveal flips who was smart (a trick, a loophole, revenge). Hook in one sentence, no "once upon a time", no year as the first word.
- **Structure (45–75 s):** hook line over the "ridiculous" act → who they are (5 s) → the mocker and the stakes → the plan in motion (camera travels between places in the one world) → the reveal → the consequence → a last line that recontextualises the first.
- **Camera rules:** push in on the word that matters; travel to the next place instead of cutting when the story moves; never let the camera pass through a wall or a head (check with draft stills at every travel).

### F4 — Documentary Cutaway Explainer

- **Look:** a sequence of 6–12 shots from § L (x-rays, labelled objects, maps, charts, title cards) sharing one palette and finish, cut together over a narration. 16:9 4K for YouTube, or 1080×1920 for Shorts (recompose each shot vertically).
- **Voice:** calm, confident documentary narrator.
- **Captions:** none burned in for 16:9; for Shorts, 2–3 words at a time, clean sans, lower third.
- **Structure (45–90 s):** a cold-open hero shot with the hook question → 3–5 "what's inside / how it works" shots, each answering one sub-question → the surprising fact (the shot that earns the share) → back to the hero shot, now understood → end line.
- **Build tip:** build each shot as its own collection + camera in one .blend so they share materials and lighting; render each shot range separately (markers + `render_animation(start, end)`), then join with the VO in ffmpeg.

### F5 — Map Story

- **Look:** a vintage paper map for wide views (ocean #A9C2C4, land #ECE2CA, muted pastel regions, dashed borders, serif labels), terrain (§ L2.5) for close-ups, a red marker #D9291D that draws on and slightly "boils" (redraw its wobble every 3–4 frames), physical paper callouts (cream tags with tape, torn strips with a highlighter swipe, a rubber stamp).
- **Voice:** curious, fast documentary (~175 wpm).
- **Captions:** none word-by-word; the information lives on the paper tags.
- **Structure (30–45 s, one continuous camera, no hard cuts):** open tight on the place with the hook ("From this ___, you can ___"), a marker circle draws on the key word → pull out to the map, tags slap on to name places → the route or border draws → the surprising consequence → push back in to the start point, which now means something new.
- **Data:** place shapes and coastlines come from data the user supplies or public-domain sources they download; check every fact before writing.

### F6 — Stickman Survival Series ("Day 1")

- **Look:** real 3D low-poly sets with real light and shadow, mood from light (one warm practical, one cold fill, one strong accent like a door gap, a screen or a siren); the stickman is flat and 2D-looking: light body, thick dark outline, round strokes, dot eyes, no mouth, plus one mark (a scar, cap or colour) so callbacks read. Build him from curves with round caps, parented to an empty rig.
  - Overlay (composited in ffmpeg or as text objects on a camera-parented plane): monospace HUD top-left with DAY number and a clock that moves forward, chunky captions (1–3 words, key words in an accent colour), a tilted rule sticker with a big condensed title, phone screens drawn flat.
  - Cycles 32–48 samples for the sets' real shadows; or EEVEE for speed.
- **Voice:** second person, tense, ~170 wpm.
- **Structure (60–90 s, new shot every 1.5–3 s):** "Imagine you…" hook with a time stamp in the first 3 s → 3–4 RULES, each one paid off on screen → the threat escalates, mostly shown, not told; POV shots through a door, window, phone or peephole for the scary parts → a twist that makes one rule impossible → a two-choice ending ("DO YOU OPEN IT?", a green and a red option, both look bad) → "COMMENT BELOW" + "FOLLOW FOR DAY 2". Rotate settings between episodes (apartment, subway, school at night, hospital, cabin, motel).

---

## X — Rescue guide

### A shot that isn't in the library

Answer these seven before writing the brief:
1. What is the **one idea** a viewer must get?
2. What is the **hero object or figure**, and do we have a model for it?
3. Where is the **text**, and what does every word say?
4. What **moves**: camera (always) plus which elements, in what order?
5. What is the **light**: key direction, rim, practicals, haze?
6. What's the **finish**: grade, bloom, vignette?
7. Which existing recipe has the **closest structure** (hero-with-labels, reveal, data-draw, card, world-flythrough, widget)?

### Reading a test still: fix in this order

1. **Composition and scale** (is the idea readable at phone size?)
2. **Text** (spelling, size, in frame)
3. **Light direction and contrast** (is the subject separated from the background?)
4. **Materials and texture**
5. **Finish** (bloom, vignette, grade)

Fixing the finish before the composition wastes renders.

### Symptoms → fixes: the picture

| Symptom | Usual cause | Fix |
|---|---|---|
| Looks like a 3D demo | Black world, no haze, flat light | Lit backdrop, one key direction, `add_haze` |
| Looks plasticky / CG | Uniform roughness, no texture | Noise into roughness + bump; dust, smudges, wear |
| Washed out flat colours | AgX on a cartoon look | `view_transform = "Standard"` |
| Colours don't match the hex in the brief | sRGB value typed as linear | Convert sRGB → linear (§ V) |
| Thing behind glass is black | Glass shadow | Shadow-ray fix (§ T) |
| Black blotches inside transparent body | Bounce limits | Raise transparent/transmission bounces |
| Milky, low-contrast frame | Haze too dense / bloom too strong | Halve density; bloom 0.2 |
| Beams invisible | No volume | `add_haze(0.015)` and spot lights |
| Fireflies | Caustics/indirect spikes | `sample_clamp_indirect = 10`, more samples |
| Text blurry | DOF focus on subject | Move focus or raise f-stop; or text on its own focal plane |
| Pink objects | Missing textures | Relink or replace with a plain fitting material |

### Symptoms → fixes: the motion

| Symptom | Fix |
|---|---|
| Feels like a slideshow | Camera must move every frame; add parallax layers |
| Robotic moves | Ease all keys; stagger timings; add small jitter |
| Everything appears at once | Stagger reveals 4–8 frames in brief order |
| Labels swimming / leaving frame | Copy Rotation to camera; `check_in_frame`; tighten orbit |
| Attached things detach (strings, lines) | Hooks/constraints on both ends; check several frames |
| Simulation differs in final render | Bake to keyframes before rendering |
| Counter/handler animation missing in render | Bake it into keyframes; handlers don't run in background renders |

### Symptoms → fixes: the render

| Symptom | Fix |
|---|---|
| Estimate over 3 h | Samples → bounces → haze → hide unseen objects → (last, with agreement) resolution |
| `render_status` shows errors / exit code ≠ 0 | Read `log_tail`; out of memory → fewer subdivisions, smaller textures, CPU fallback |
| Frames render but look different from the still | The still used draft settings: compare at final quality on the same frame |
| Compositor effects missing | `S.render.use_compositing = True`; re-run `finish_look` |
| MP4 won't play | Use `encode_video` (yuv420p); check `output_exists` |

### Problems with what the user supplied

- **No model for a hero creature/person** → ask once; offer silhouette, faceted statue, wireframe or x-ray treatment.
- **Low-res reference** → treat it as composition guidance only; say so.
- **Text missing** → ask once; otherwise placeholder in brackets and say it must be replaced.
- **Footage with a different frame rate** → conform it (ffmpeg `-r 30`) before using it as a texture.

### When two rounds of fixes haven't worked

Simplify: fewer elements, a closer camera, a single light, a shorter move. A simple shot that lands beats a complex one that doesn't. Tell the user what you simplified and why.

### Telling the user the truth

- Say when a recipe or format is new to you and might need an extra round.
- Say which house rules a fallback tool can't meet.
- Never say a render is done until the MP4 exists. Never invent file paths. Report the real ones.
