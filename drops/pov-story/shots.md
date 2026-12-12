# Shot grammar

Measured on a viral reference (77 s, ~40 shots): a new shot about every 1.9 s, most of them moving, almost all with a wide lens (14–18 mm on full frame), the hero filling a third of the frame, and an insert on every object the narration names.

## Camera recipes (povkit, hero = bike or car)

| Shot | Call | Notes |
|---|---|---|
| Front low chase | `chase_cam(hero, (f0,f1), offset=(0.5, 3.4, 0.55), look=(0,0,0.95), lens=15, orbit=(-10,12), lag=0.35)` | The money shot. Camera just above the road, hero coming at you. |
| Behind chase | `chase_cam(hero, fr, offset=(0.15, -1.9, 1.2), look=(0,3.5,0.95), lens=18)` | Shows the cargo label and the road ahead. |
| High behind | `chase_cam(hero, fr, offset=(0, -6, 3.5), look=(0,10,0.5), lens=20, lag=0.5)` | Shows traffic to weave through. |
| Side swoop | `chase_cam(hero, fr, offset=(1.6, -2.9, 0.55), lens=15, orbit=(40,-10), lag=0.3)` | Orbit 40° to -10°: the "whip around" move. Great on lane changes. |
| Wheel level | `chase_cam(hero, fr, offset=(0.9, 0.2, 0.25), look=(0,2,0.3), lens=14, shake=0.02)` | Speed. Tarmac rushing, motion blur. |
| Over-shoulder | `chase_cam(hero, fr, offset=(0.35, -0.6, 1.55), look=(0,6,1.0), lens=20)` | Rider's view of the road and a threat ahead. |
| Threat look-back | `chase_cam(threat, fr, offset=(-2.4, 4.2, 1.15), look=(0,0.6,0.95), lens=17)` | Police / truck filling the frame, beacons flashing. |
| Insert | `insert_cam(obj, fr, dist=0.34, angle=(0.15,-1,0.9), lens=40, dof=2.2)` | The speedo, a label, a phone. Hold 1.2–1.8 s. |
| Wide establish | `fixed_cam((x,y,z), look_at, fr, lens=20, push=2)` | New place. High for scale, low for drama. |
| Reaction | `fixed_cam(loc, face_point, fr, lens=35, push=0.3, dof=2.8)` | A face, slow push in. |
| Walk-with | `chase_cam(person, fr, offset=(0.6, 1.8, 1.55), look=(0,0,1.5), lens=24)` | Running into a building, down a corridor. |

`offset` and `look` are in the hero's own frame: x right, y forward, z up, metres. `orbit` swings the offset around the hero over the shot. `lag` makes the camera trail like a drone. `shake` adds handheld wobble.

## Timing
- Shots 1.2–3.5 s. Inserts 1.2–1.8 s. Nothing over 4 s unless the camera is doing something new.
- Render each shot 0.5 s longer than planned so the editor can trim.
- Frames in a set run on continuously (shot 2 starts where shot 1 ends), so the world stays continuous across cuts.

## Look
- Sky: `pk.sky(sun_elevation=30-40, sun_rotation=60, clouds=0.6)` for the bright blue reference look. 8–12° for golden hour; `clouds=0.9` + `zenith="#6b7d92"` for overcast drama.
- `pk.look(engine="EEVEE", motion_blur=0.5)`: motion blur on, AgX Punchy, soft bloom.
- Interiors: `interior_light()` + ceiling panels; push DOF (`dof=2-2.8`) on faces.

## Checking a shot (every time)
Contact stills at start, middle and end:
- The hero is in frame and not cut off.
- Text is readable at phone size.
- No camera inside geometry.
- Wheels are on the ground.
- Something moves.
- The horizon makes sense.
