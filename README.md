# fuckscales — free drops site

Paste an X post link → follow on X + join Telegram → files unlock. One site serves every drop.

## Deploy (Vercel)
1. Push this folder to a new GitHub repo (e.g. `fuckscales-drops`).
2. Vercel → Add New → Project → import the repo → Framework preset: **Other** → Deploy. No build step.

## Edit
- **config.js**: site settings: `handle`, `name`, `verified`, `avatar`, `theme` (`grape` | `ocean` | `cream`), and `gate` (follow on X / Telegram step).
- **db.js**: the database of drops. Each drop has:
  - `links`: its X post link(s). Paste the full link; only the number at the end matters.
  - `keywords`: words people can type instead of the link (not case sensitive). Put the keyword in your post, e.g. "type REEL".
  - the content: title, description, downloads, and optionally `inside` (file list), `howto` (numbered steps), `prompt` (copyable install prompt), `setup` (accordion), `media` (demo video/image).
- `fallback` in db.js: what any other @fuckscales post link unlocks (`""` to reject it).

## Add a new drop
1. Put its files in `drops/<drop-id>/`.
2. Copy an entry in `db.js`, give it a new `id`, its `links` and `keywords`.
3. Push. Vercel redeploys on its own.

Deep links: `/?p=POST_ID` or `/?k=KEYWORD` pre-fill the box.

## Notes
- Keywords: case and a leading # don't matter (`reel`, `#REEL`, `Reel!` all work).
- Links accepted: x.com / twitter.com, `/fuckscales/status/ID`, `/i/status/ID`, `/i/article/ID`, with or without `?s=` tracking bits.
- A post from another account is rejected with a clear message.
- Follow/join can't be verified from a static site; the buttons unlock after they're clicked (same as most drop pages).
- Returning visitors go straight back to their last unlocked drop. Deep link: `/?p=POST_ID` pre-fills the box.

## Repo layout
- Site files at the root (Vercel serves them).
- `mcp/`: the Scales Blender MCP (add-on + server). The setup command installs it straight from here with `uvx --from git+https://github.com/Ahmednadeem666/fuckscalesstyle#subdirectory=mcp scales-blender-mcp`.
- `drops/scales-blender-mcp.zip` is a zipped copy of `mcp/` for the download button. Re-zip it after changing `mcp/`.
