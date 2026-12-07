# fuckscales — free drops site

Paste an X post link → follow on X + join Telegram → files unlock. One site serves every drop.

## Deploy (Vercel)
1. Push this folder to a new GitHub repo (e.g. `fuckscales-drops`).
2. Vercel → Add New → Project → import the repo → Framework preset: **Other** → Deploy. No build step.

## Edit
Everything lives in **config.js**:
- `handle`, `name`, `verified`, `avatar`: your header. `avatar` pulls your X picture by default; to use your own file, put it at `assets/avatar.png` and set `avatar: "assets/avatar.png"`.
- `gate.followX` / `gate.telegram`: the step-2 actions (set either to `false` / `""` to remove it).
- `posts`: map each X post ID to a drop, e.g. `"1999999999999999999": "blender-mcp"`.
- `defaultDrop`: what any other @fuckscales post unlocks (set `""` to reject unmapped posts).
- `drops`: title, description, download buttons and setup steps for each drop. Files go in `drops/`.

## Add a new drop
1. Put the files in `drops/`.
2. Add an entry under `drops: { "my-new-drop": { ... } }` (copy the blender one).
3. Add your post ID under `posts`.

## Notes
- Links accepted: x.com / twitter.com, `/fuckscales/status/ID`, `/i/status/ID`, `/i/article/ID`, with or without `?s=` tracking bits.
- A post from another account is rejected with a clear message.
- Follow/join can't be verified from a static site; the buttons unlock after they're clicked (same as most drop pages).
- Returning visitors go straight back to their last unlocked drop. Deep link: `/?p=POST_ID` pre-fills the box.

## Repo layout
- Site files at the root (Vercel serves them).
- `mcp/`: the Scales Blender MCP (add-on + server). The setup command installs it straight from here with `uvx --from git+https://github.com/Ahmednadeem666/fuckscalesstyle#subdirectory=mcp scales-blender-mcp`.
- `drops/scales-blender-mcp.zip` is a zipped copy of `mcp/` for the download button. Re-zip it after changing `mcp/`.
