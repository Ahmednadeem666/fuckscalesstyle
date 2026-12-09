---
name: self-install-reel
description: Turns job-site photos into the "watch it install itself" reel for any trade or local business (electrician, plumber, handyman, cleaner, installer). Real step photos, or one photo plus a list of steps, become clips where every part moves into place on its own, stitched into a 1080x1920 reel with a hook box and free music for about $1-2. Prices every paid call first and keeps a receipt. Use when someone asks for a self-install reel, "make the job install itself", "animate my job photos", an AI before/after install reel, or types /self-install-reel. Not for talking-head videos, editing existing footage, or reels without a step-by-step job.
---

# Self-install reel

**What comes out:** a vertical reel where the job does itself. The old fixture pops out, the new one floats in, screws spin home, the mess clears away, and nobody is ever in the shot. It's made from the user's own job photos (best) or from one photo plus a list of steps.

**How it works:** every pair of neighbouring photos becomes one short clip, made by a video model that takes a **start image and an end image**. The clips join end-to-start, so the reel plays as one continuous move. A black hook box sits on top for the first 3 seconds and a music bed runs underneath.

**The rule that keeps it cheap:** the free work (cropping, checking, stitching, music, receipts) happens on the user's computer with `reel.py`. Only photos and clips cost money, and **nothing gets generated before the user has seen the estimate and said yes**.

`S` below means this skill's folder (e.g. `~/.claude/skills/self-install-reel`). All commands run from the reel's own folder: `reels/<job-name>/`.

---

## 0. Before anything: check the setup

Run these once per machine and say what's missing. Ask before installing anything.

```
ffmpeg -version && ffprobe -version
python3 -c "import PIL, numpy; print('ok')"
```

Missing Python packages: `python3 -m pip install pillow numpy`. Missing ffmpeg: macOS `brew install ffmpeg`, Windows `winget install ffmpeg`, Linux your package manager.

**Something that makes images and video.** Check in this order:
1. **Higgsfield MCP** connected to Claude: the tools `generate_image`, `generate_video`, `estimate_video_cost` exist. This is the default route; section 4 has the calls.
2. Any other connected image/video tool that accepts a **start frame and an end frame** for video. Use it the same way: same files, same names, same ledger.
3. Nothing connected: say so. The user can connect Higgsfield (or another generator) and come back. `reel.py` still works on clips they make elsewhere and drop into `clips/`.

## 1. Ask (one message)

- **The job**, in a few words: "swap a ceiling fan", "mount a 65-inch TV", "replace a kitchen faucet".
- **Photos:** a folder of real photos in order (best: real photos read as real), **or** one starting photo (or just a description of the room) plus the steps.
- **Hook lines:** two short lines for the box. Default `How to install` / `A <thing>`; match the job ("How to mount / A TV on the wall").
- **Music:** "synth" (made on their computer, no licence worries, the default) or their own track.
- **Budget:** default "under 50 credits". Show the estimate before spending either way.

If they gave everything, skip the questions and say what you assumed.

## 2. Make the plan

Make the folder and the plan:

**Real photos:**
```
python3 S/reel.py prep ~/Desktop/fan-job --out reels/fan-job --job "Swap a ceiling fan"
```
This rotates each photo upright, crops it to 9:16 around the centre (`--focus-x/--focus-y` to shift), saves `photos/01.png …`, writes `photos_sheet.jpg` and a starter `plan.json` with one clip per neighbouring pair. Use `--order time` if the file names aren't in order.

**One photo or none + steps:** copy `S/plan.example.json` to `reels/<job>/plan.json` and write the steps (format below). Aim for **7–10 photos → 30–45 s**.

Open `photos_sheet.jpg` and read it like a storyboard:
- **One visible change per photo.** Two changes at once → add a photo in between. No change → drop the photo.
- The camera stands in one spot for the whole job. Only close-ups move in (see "Close-ups" below).
- Real photos with a person or hands in them: crop them out or drop the photo. The format only works because nobody is in it.

### plan.json

```json
{
  "job": "Replace a kitchen faucet",
  "hook": ["How to install", "A kitchen faucet"],
  "hook_seconds": 3.0,
  "music": "synth",
  "cover_at": 0.5,
  "hold_end": 1.0,
  "steps": [
    {"photo": "photos/01.png", "what": "wide: old chrome faucet, dish rack, window", "prompt": "<only for a generated first photo>"},
    {"photo": "photos/02.png", "what": "wide: old faucet gone, two holes, supply lines hanging", "edit": "<what changed since the step before>"},
    {"photo": "photos/03.png", "what": "close-up of the holes", "crop": {"cx": 0.5, "top": 0.42, "width": 0.5}, "edit": "<optional change>"},
    {"photo": "photos/04.png", "what": "back to wide with the new faucet", "paste": {"closeup": 3, "into": 2}, "edit": "<change>"}
  ],
  "clips": [
    {"from": 0, "to": 1, "seconds": 5, "prompt": "<what moves by itself>"},
    {"from": 1, "to": 2, "seconds": 5, "prompt": "…", "trim": [0.2, 4.8], "speed": 1.1}
  ]
}
```

- `steps[i].photo`: the file the step ends up as. `what`: a note for you.
- `prompt`: only for a first photo made from nothing. `edit`: only what changed since the step before.
- `crop` / `paste`: close-ups (below).
- `clips[i]`: `from`/`to` step indexes (0-based), `seconds` (5 for one small change, 6 when the camera also moves), `prompt`, optional `trim` [start, end] seconds, `speed`, `file` (default `clips/NN.mp4`).

## 3. Price it and get a yes

Quote the real prices first. They're free to check and they change:
- Video: `estimate_video_cost` with the exact model, `duration`, `resolution`, `aspect_ratio: "9:16"`.
- Images: `estimate_image_cost` for the edit model and (if needed) the first-photo model.

Prices quoted on 10 Dec 2026 on Higgsfield (re-check, they move):

| job | model | settings | credits |
|---|---|---|---|
| step photo edits (keeps the room) | `seedream_5_5` | 2k, 9:16 | 1.5 each |
| first photo from nothing | `gpt_image_2_6` | quality medium, 1k | 1 |
| clip, cheapest start+end model | `seedance_2_0_mini` | 480p, 5 s, no audio | 2.5 |
| clip, step up if parts warp | `minimax_h3_max` | 480p, 5 s | 7.5 |
| clip, step up again | `kling3_0` / `seedance_2_5_flash` | 5 s | 10 |

Only models whose `models_explore` entry lists both `start_image` and `end_image` roles can do this. Don't use a model without an end frame: the clip won't land on the next photo.

Print the estimate and say the number:
```
python3 S/reel.py cost estimate --first-photo 1 --edits 7 --previews 2 --clips 7 --clip-redos 1 \
  --edit-credits 1.5 --first-photo-credits 1 --preview-credits 2 --clip-credits 2.5 --usd-per-credit <their rate>
```
(Real photos: `--first-photo 0 --edits 0`.) A typical 8-photo reel lands around **35 credits**. Ask "Go ahead for ~35 credits?" and wait.

Their dollar rate depends on their plan. Ask, or leave `--usd-per-credit` off and talk in credits.

**Every paid call gets one ledger line**, straight after it's submitted:
```
python3 S/reel.py cost log --what "clip 03" --credits 2.5 --model seedance_2_0_mini --job <job id>
```
Use `what` names like `first photo`, `edit 04`, `preview 03`, `clip 03`, `redo clip 03`. The receipt at the end is built from this file.

## 4. Make the step photos (only when there are no real ones)

**First photo** (no real photo): `generate_image` with `gpt_image_2_6`, `aspect_ratio: "9:16"`. Write it like a phone snapshot, not a render:

> An ordinary phone photo taken by a tradesperson before starting a job, vertical. [The room, what's in it, where the light comes from.] The camera stands about [2–3 m] back at chest height, facing [the wall / sink / ceiling] straight on, so the whole work area and some floor are in frame. Slight phone-camera noise, natural white balance, a lived-in room, not staged. No people, no hands, no readable text, no brand logos.

**Every next photo:** `generate_image` with `seedream_5_5`, `aspect_ratio: "9:16"`, `resolution: "2k"`, with **the previous step's photo as the only reference image**. Upload it first (`media_upload` → PUT the file → `media_confirm`), or pass the previous image job's id as the media value.

> Edit this photo and change only what's described. Same room, same camera position and framing, same light, same objects in the same places, same colours and phone-photo grain. The change: [one change, with where it is in the frame, e.g. "the old chrome faucet is gone; two round holes in the countertop behind the sink, with two braided supply lines hanging down from under the counter"]. No people, no hands, no text, no logos.

Save each result as `photos/NN.png` (download the finished job's image URL with curl), then rebuild the sheet:
```
python3 S/reel.py sheet "photos/*.png" --out photos_sheet.jpg --height 480
```

**Look at every photo before moving on.** Redo one (1.5 credits) when a part sits somewhere impossible, the room shifted, a logo or text crept in, or the change is unclear. A bad photo becomes a bad clip, and clips cost more.

### Close-ups (stay true to the wide shot)

Never ask a model for "the same room, closer": the room drifts. Cut the close-up out of the wide photo instead (free and exact), then edit it:
```
python3 S/reel.py crop photos/02.png --out photos/03.png --cx 0.5 --top 0.42 --width 0.5
```
To go back out to the wide shot after editing close-ups, paste the edited close-up back into the wide photo at the same spot, then run the next edit on that:
```
python3 S/reel.py paste photos/05.png --into photos/02.png --out photos/06.png --box photos/03.box.json
```
Now the wide shot matches the close-ups exactly.

## 5. Write the clip prompts

One prompt per pair. The model sees the start photo and the end photo; the prompt tells it **how the parts get from one to the other on their own**.

- Describe things moving **by themselves**, in the order they happen: "the old faucet unscrews itself, lifts straight up and floats out of frame to the right".
- **Name the exact end state** the end photo shows ("…and settles into the left hole, its base flush on the counter"). Vague endings get snapped into place in the last few frames.
- **Rigid things stay rigid:** say "solid steel", "stays straight", "doesn't bend". Cheap models like to melt metal.
- Camera: same framing in both photos → "handheld phone, the camera stays still with slight natural shake". Wide → close-up → "the camera moves slowly in toward [the spot] and stops". Close-up → wide → "the camera pulls back to show the whole [room]".
- Always end with: "Nobody in the shot, no hands, no people. Real materials, realistic physics, smooth motion."
- 5 s for one small change, 6 s when the camera also moves.

## 6. Preview only the risky pairs

A preview is the same model at its shortest duration (`seedance_2_0_mini`: 4 s, ~2 credits). Don't preview everything: a final is a fresh roll anyway, so full previews double the bill. Preview pairs where a lot changes at once: a camera move plus a new part, a big object arriving, something entering from out of frame. Simple pairs go straight to the full clip.

`generate_video` call (Higgsfield):
- `model`: the chosen start+end model (`seedance_2_0_mini` to start)
- `medias`: `[{"value": <start photo media id or job id>, "role": "start_image"}, {"value": <end photo ...>, "role": "end_image"}]`
- `duration`, `resolution: "480p"`, `aspect_ratio: "9:16"`, `generate_audio: false` (music is added later)
- Submit several clips at once with `generate_video_batch`, then wait with `jobs_wait`.

Save previews as `preview/NN.mp4` and check them:
```
python3 S/reel.py check preview/03.mp4 --start photos/03.png --end photos/04.png
```
A preview that melts, crossfades or misses the end photo means the **pair** needs fixing (add a step between, move a part, rewrite the prompt), not more rolls of the same thing.

## 7. Full clips, then check every one

Generate all clips (log each one), save them as `clips/01.mp4 …` in order, then:
```
python3 S/reel.py check --plan plan.json --json qa.json
```
What it looks for, per clip:
- **start / end match:** the first frame should be the start photo and the last frame the end photo. If not, the seam will jump.
- **crossfade:** the middle frame looks like a see-through mix of both photos. That's a dissolve, not motion → redo with a clearer prompt or a step in between.
- **jumps:** a sudden frame-to-frame change far bigger than the rest of the clip.
- **dead time:** nothing moves for over ~1.2 s → set `trim` in the plan instead of paying for a redo.

Also look with your eyes: `python3 S/reel.py sheet clips/03.mp4 --out qa/03.jpg --fps 4 --height 320`.
Fix order: `trim`/`speed` (free) → better prompt on the same model → a step in between → a stronger model for that one clip only. Use model step-ups for a single pair; don't switch the whole reel.

## 8. Stitch

```
python3 S/reel.py stitch --plan plan.json
```
For each clip it trims, sets the speed, scales and crops to 1080x1920 at 30 fps, sharpens a little (480p upscales well this way), and drops the first frame of every clip after the first (it repeats the last frame of the clip before). Then it joins everything, holds the last frame for `hold_end` seconds, lays the hook box over the first `hook_seconds`, adds the music (made on the spot when `music` is `"synth"`), fades it out, sets loudness to about −14 LUFS, and writes `reel.mp4` + `cover.jpg`.

Watch the whole reel (or sheet it at 4 fps) before calling it done. Check the seams especially.

Optional: a side by side against the reel they copied, for posting:
```
python3 S/reel.py compare original.mp4 reel.mp4 --out side_by_side.mp4 \
  --left-label "Original" --right-label "Made with Claude · $1.40"
```

## 9. Deliver

```
python3 S/reel.py cost receipt --usd-per-credit <rate>
```
Report, with full paths: `reel.mp4`, `cover.jpg`, `cost.json` (the receipt: what was made, credits, dollars), and `side_by_side.mp4` if made. Then one line on anything that differs from the plan, and the caption idea: say it was made from their own job photos with AI. People love finding that out.

---

## Fixes

| Problem | Fix |
|---|---|
| Metal bends or melts mid-clip | Prompt "solid, rigid, stays straight"; if it still melts, that one pair on `minimax_h3_max` or `kling3_0` |
| Clip dissolves instead of moving | Too much changes at once: add a step photo in between |
| Part snaps into place at the very end | Name the exact end position in the prompt |
| Room shifts between photos | Redo the edit with the previous photo as the only reference; for close-ups use `crop`/`paste` |
| Logos or text appear on boxes | "no text, no logos" in the edit; redo that photo |
| Hands or people appear | Add "nobody in the shot, no hands" to the clip prompt; redo |
| Seam jumps between clips | `check` shows start/end mismatch: regenerate that clip, or trim its last frames |
| Reel feels slow | `speed: 1.15` on long clips, trim dead time, keep hook to 3 s |
| Audio too loud/quiet | `"music_volume": 0.6–1.0` in the plan (loudness is normalised afterwards anyway) |
| Over budget | Real photos instead of generated ones; fewer steps; preview only the riskiest 1–2 pairs |

## Honest notes

- Model quality changes month to month. The table in section 3 is a starting point; the preview is the real test.
- Never write API keys into the reel folder or the plan. Keys stay in the user's environment.
- Every number you tell the user comes from a quote or from the ledger, not from memory.
