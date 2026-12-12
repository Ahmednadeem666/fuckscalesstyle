# The look

## In one paragraph
A reconstructed world that looks **filmed**: real rooms, real materials and real light, but the people are **smooth matte mannequins**, sculpted, uniform warm-grey skin, simple painted-on features, no pores, no individual likeness. The contrast between a photoreal world and stylised people tells the viewer "this is a reconstruction" without a caption, and it keeps every face consistent across 80 shots. Colour is muted and slightly desaturated. One accent colour (red) is kept for danger, the key fact, and lines on maps. Shallow depth of field, slow camera, film grain, letterboxed.

## Style prompt (paste at the start of every reconstruction still)

```
Cinematic 3D-rendered documentary reconstruction still, 16:9. The people are smooth matte mannequin figures with uniform warm grey clay-like skin, sculpted hair in the same material tinted slightly darker, simple sculpted facial features with no skin texture and no individual likeness. Their clothes are real fabric in muted period-correct colours. Everything else (the room, furniture, props, light) is photoreal with real materials, wear and dust. Moody motivated lighting from practical sources in the scene, soft falloff into shadow, shallow depth of field, 35mm lens at eye level, subtle film grain, slightly desaturated cool-neutral grade. No text, no writing, no logos, no watermarks.
```

Then add the shot (templates below). Keep the era in every prompt ("1983 Soviet military control room", "1999 London office") and name the objects that prove the era.

## Shot templates

**Interior with figure** (most common)
```
[STYLE]. [Era] [place]. A mannequin [man/woman] in [clothes] [doing one clear action] at [where]. [2-3 era props]. Light from [practical source: desk lamp / monitor glow / window at dusk], the rest of the room falls into shadow. Camera at eye level, [medium / close / over-the-shoulder] shot, background softly out of focus.
```

**Hero object**
```
[STYLE]. A single [object, era, material] lying on a dark [wood / marble / metal] surface, lit by one soft key light from above left with a thin rim light, deep black background, shallow depth of field, the object fills the middle third of the frame. Reflections on the surface. Nothing else in frame.
```
Color pops here: the object is the one saturated thing in the frame (orange hair dryer, red folder, gold watch).

**Establishing / aerial**
```
Cinematic aerial establishing shot of [city / building / landscape], [era-appropriate], [time of day: overcast morning / dusk with first lights], muted colours, light haze, slow drone perspective from [height], photoreal, subtle film grain, 16:9. No text.
```
For a real place, say "in the style of" an aerial photograph, and don't present it as footage of the event.

**Crowd / scale**
```
[STYLE]. Hundreds of identical mannequin figures [standing in rows / filling a square / queueing], seen from high above at an angle, uniform clay skin, period clothes, [one figure highlighted in red], dark ground, dramatic overhead light.
```

**Diagram figure (x-ray / neon)**, for "how it worked" moments
```
3D render, dark studio, a translucent glowing cyan x-ray-style human figure [doing the action], internal [object] visible in [colour], thin neon outline, black reflective floor, cinematic, no text.
```

**Device / screen in the room**: generate the room with the screen **blank or glowing without text**, and put any readable screen text in a code `screen` shot instead. Image models garble text.

## Thumbnail template (16:9, 2 options max)
```
YouTube documentary thumbnail, 16:9, high contrast, one bold idea: [subject] [doing / being the twist], [a red glowing outline / a cyan x-ray figure / a red circle] drawing the eye to [the key detail], dark background, cinematic lighting. Leave clean space at [left/right] for a short caption. No text.
```
Add the caption yourself afterwards (1–3 words, white on a black box: "FALSE ALARM", "BUSTED", "FAT SUIT"). Text from image models is unreliable.

## Character sheets
```
[STYLE]. Character reference sheet on a plain mid-grey background: the same mannequin figure shown front, three-quarter and profile, full body, [build], [hair shape], [clothes with colours], [one distinguishing prop or detail]. Even studio light. No text.
```
Approve it, then pass it as a reference every time that person appears, and name them the same way in every prompt.

## Colour and grade
- Base grade `doc`: a little contrast, saturation ~0.85, cool shadows, warm highlights.
- `archive` for real old footage (desaturated, contrast, grain). `bw` for flashbacks or photos. `warm` for home/safety, `cold` for institutions/threat.
- Red (#d3242c) is the accent: map lines, highlighter, the one thing that matters. Don't use it decoratively.

## Blender route (true 3D)
Figures: one shared material. Principled BSDF base colour #b9a99a, roughness 0.55, subsurface weight 0.05, no texture. Hair: same material, base colour a shade darker. Clothes: separate fabric materials with a noise bump. Light: practicals (lamp, monitor emission 3–8) plus a soft key, `add_haze(0.01)`. Camera: 35–50 mm, f/2.8, slow push. Finish: `finish_look(0.15, 0.3)`.

## Don'ts
- Photoreal faces of real people. Fake "archive" photos of real events.
- Text inside generated images (signs, screens, documents, newspapers).
- Saturated colour everywhere; the accent stops working.
- Static shots. Every still gets a move, every code shot drifts.
- Modern objects in period scenes: check every still for phones, flat screens and modern cars.
