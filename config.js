// ─────────────────────────────────────────────────────────────
//  EDIT THIS FILE ONLY. Everything on the page comes from here.
// ─────────────────────────────────────────────────────────────
window.SITE = {
  name: "fuckscales",
  handle: "fuckscales",            // your X handle, no @
  verified: false,                 // true = show the blue check next to your name
  avatar: "https://unavatar.io/x/fuckscales", // or "assets/avatar.png"
  badge: "FREE DROPS",
  theme: "grape",                  // "ocean" (deep blue) | "grape" (purple) | "cream" (light)

  // Step 2 of the unlock. Set either to false/"" to remove that step.
  gate: {
    followX: true,
    telegram: "https://t.me/affcooker",
  },

  // Which drop a pasted post unlocks.
  // Add a line per post:  "POST_ID": "drop-id"
  // The POST_ID is the number at the end of x.com/fuckscales/status/POST_ID
  posts: {
    // "1999999999999999999": "blender-mcp",
  },

  // Used when someone pastes one of your posts that isn't listed above.
  // Set to "" to show "no drop on that post" instead.
  defaultDrop: "blender-mcp",

  drops: {
    "blender-mcp": {
      chip: "CLAUDE + BLENDER MCP",
      title: "fuckscales × Blender MCP (All-in-One Kit)",
      description:
        "One skill file with everything inside: /fuckscales-blender (40 4K shot recipes), story-short formats for block-world, voxel and 2.5D cartoon stories and the full Blender playbook. Plus The Blender Shot Book (51 more prompts) and my own Blender MCP so Claude can build, check and render straight inside Blender.",
      downloads: [
        {
          label: "Download fuckscales-blender.md",
          sub: "The skill. Save it as SKILL.md",
          file: "drops/fuckscales-blender.md",
          primary: true,
          auto: true,
        },
        {
          label: "Download the 40-shot recipe library",
          sub: "PDF",
          file: "drops/shot-library.pdf",
        },
        {
          label: "Download The Blender Shot Book",
          sub: "PDF · 51 prompts for short 3D animations",
          file: "drops/blender-shot-book.pdf",
        },
        {
          label: "Download Scales Blender MCP",
          sub: "Blender add-on + MCP server · .zip",
          file: "drops/scales-blender-mcp.zip",
        },
      ],
      setupTitle: "1 time setup",
      setup: [
        {
          html: "<b>Install Blender</b> (free, 4.2 or newer). In Blender: <b>Edit → Preferences → Add-ons → Install from Disk</b> and pick <b>scales_blender_mcp.py</b> from the zip. Press <b>N</b> in the 3D view → <b>Scales MCP</b> tab → <b>Start</b>. Keep Blender open.",
        },
        {
          html: "<b>Connect the MCP to Claude.</b> Needs <b>uv</b> (astral.sh/uv). Claude Code, run this once:",
          code: "claude mcp add blender -- uvx --from git+https://github.com/Ahmednadeem666/fuckscalesstyle#subdirectory=mcp scales-blender-mcp",
        },
        {
          html: "<b>Save the skill as SKILL.md</b> in <b>~/.claude/skills/fuckscales-blender/</b>, or attach it to a chat. Everything is inside.",
        },
        {
          html: "<b>Connect an image generator</b> for reference stills (optional), or drop in your own screenshots.",
        },
        {
          html: "<b>Run any shot in 1 prompt.</b> Hit Allow, then call:",
          code: "/fuckscales-blender make a 6s 4K x-ray cutaway of a vintage camera, or a 45s block-world story short",
        },
      ],
    },
  },
};
