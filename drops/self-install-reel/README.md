# Self-install reel kit · @fuckscales

Turn job-site photos into the "watch it install itself" reel: parts pop out, float in and screw themselves on, nobody in the shot. 1080x1920 with a hook box and free music, about 35 credits (~$1–2) a reel.

## Install (Claude Code)
1. Unzip.
2. `mv self-install-reel ~/.claude/skills/`
3. Check `~/.claude/skills/self-install-reel/SKILL.md` exists.

## Use
Open Claude Code in an empty folder and say:
- `/self-install-reel here are my job photos: ~/Desktop/fan-job`
- `/self-install-reel make a reel of replacing a kitchen faucet, starting from this photo: ~/Desktop/sink.jpg`

## Needs
- ffmpeg, Python 3 with Pillow + numpy
- Something that makes images and video: the Higgsfield MCP connected to Claude (default), or any generator that takes a start and an end frame

## What's inside
- `SKILL.md`: the workflow, from photos to step edits, clip prompts, previews, checks, stitch and receipt
- `reel.py`: the free half, all on your computer: prep, sheet, crop, paste, cost, check, hook, music, stitch, compare
- `plan.example.json`: a full kitchen-faucet plan with every prompt
- `assets/fonts`: Montserrat (SIL Open Font License)
