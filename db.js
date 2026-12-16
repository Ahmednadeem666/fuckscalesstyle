// ─────────────────────────────────────────────────────────────
//  THE DATABASE. One entry per drop.
//
//  links:    the X post(s) for this drop. Paste the full link; only the
//            number at the end matters, so ?s=20 bits etc. are fine.
//  keywords: words people can type instead of the link (not case
//            sensitive). Put the keyword in the post: "type REEL".
//
//  Pasting any link in `links` OR typing any word in `keywords`
//  unlocks that drop.
// ─────────────────────────────────────────────────────────────
window.DB = {
  // A @fuckscales post that isn't in any drop's links unlocks this one.
  // Set to "" to say "no drop on that post" instead.
  fallback: "blender-mcp",

  drops: [
    // ── Cutaway "how X becomes Y" (Blender) ──
    {
      id: "cutaway-build",
      links: [
        "https://x.com/fuckscales/status/2133207020492992579",
      ],
      keywords: [],

      chip: "CLAUDE CODE SKILL",
      title: "The cutaway build kit",
      description:
        "The \"How a jungle hole becomes the Cu Chi tunnels\" format. The ground is sliced open like a cake: the jungle and people on top, and underneath a hole that grows into a shaft, tunnels, oil lamps, smoke vents, a flood pit and rooms, one big word of caption at a time. Claude checks the real facts, writes the script, lays out the build, digs it in Blender with voids that grow on cue, adds lamps, smoke, water, arrows and labels, renders every shot and cuts the short with captions and sound. All free, no AI credits needed.",
      media: { video: "drops/cutaway-build/demo.mp4", poster: "drops/cutaway-build/demo.jpg", label: "What it makes" },
      downloads: [
        { label: "Download cutaway-build.zip", sub: "The skill + Blender library + people fetcher + editor + example", file: "drops/cutaway-build/cutaway-build.zip", primary: true, auto: true },
        { label: "Download the tutorial", sub: "PDF · 4 pages · install, first short, the formula, fixes", file: "drops/cutaway-build/cutaway-build-tutorial.pdf" },
      ],
      insideTitle: "What's inside",
      inside: [
        { name: "SKILL.md", desc: "The workflow: script, layout, shots, build, checks, render, voice, edit", file: "drops/cutaway-build/SKILL.md" },
        { name: "cutkit.py", desc: "Blender: the sliced ground, jungle, growing shafts, tunnels, rooms and pits, lamps, smoke, water, arrows, labels, props, cameras", file: "drops/cutaway-build/cutkit.py" },
        { name: "script.md", desc: "The \"how X becomes Y\" formula and 25 topics", file: "drops/cutaway-build/script.md" },
        { name: "cut.py", desc: "The editor: vertical cut, one-word captions, SFX and music, loudness", file: "drops/cutaway-build/cut.py" },
      ],
      howtoTitle: "How to use it",
      howto: [
        "Download the zip and install Blender + the Scales Blender MCP",
        "Paste the install prompt into Claude Code",
        "Type /cutaway-build and name what becomes what",
      ],
      prompt: {
        file: "install-prompt.txt",
        button: "Copy install prompt",
        text:
"Set up the cutaway-build skill from the zip I just downloaded (cutaway-build.zip in my Downloads folder).\n\n" +
"1. Unzip it and put the cutaway-build folder in ~/.claude/skills/ (make that folder if it isn't there).\n" +
"2. Check that ~/.claude/skills/cutaway-build/SKILL.md exists.\n" +
"3. Check for Blender 4.2+, git, ffmpeg, and Python 3 with numpy and scipy. List anything missing and ask me before installing it.\n" +
"4. Check the Scales Blender MCP is connected (blender_status). If not, tell me how to start it.\n" +
"5. Run: python3 ~/.claude/skills/cutaway-build/fetch_avatars.py Construction_Male_07 Construction_Male_02\n" +
"6. Test it: build example/build_bunker.py in Blender and show me a still of each shot.\n\n" +
"Then ask me what \"how X becomes Y\" short to make and build a 30 second one with the cutaway-build skill, showing me the script and layout first.",
      },
    },

    // ── Street scam explainer (realistic 3D people in Blender) ──
    {
      id: "street-scam",
      links: [
        "https://x.com/fuckscales/status/2132434998837797366",
      ],
      keywords: [],

      chip: "CLAUDE CODE SKILL",
      title: "The street scam kit",
      description:
        "Those viral 3D \"tourist scam\" shorts. Realistic 3D people act out the friendship bracelet scam (or any street scam) on a blue-sky stage with a glossy teal grid floor and the Eiffel tower behind them, one white word of caption at a time, and a silly punchline at the end. Claude checks how the scam works, writes the script, casts free realistic people, poses them and makes their hands, heads and faces act in Blender, prints your channel name on the scammer's shirt, renders every shot, and cuts the short with captions and sound. All free, no AI credits needed.",
      media: { video: "drops/street-scam/demo.mp4", poster: "drops/street-scam/demo.jpg", label: "What it makes" },
      downloads: [
        { label: "Download street-scam.zip", sub: "The skill + Blender library + avatar fetcher + editor + example", file: "drops/street-scam/street-scam.zip", primary: true, auto: true },
        { label: "Download the tutorial", sub: "PDF · 4 pages · install, first short, the 5 beats, fixes", file: "drops/street-scam/street-scam-tutorial.pdf" },
      ],
      insideTitle: "What's inside",
      inside: [
        { name: "SKILL.md", desc: "The workflow: script, cast, shot list, build, checks, render, voice, edit", file: "drops/street-scam/SKILL.md" },
        { name: "scamkit.py", desc: "Blender: void stage, landmarks, realistic people with poses, IK hands, head looks, talking faces, expressions, shirt print, props, camera recipes", file: "drops/street-scam/scamkit.py" },
        { name: "fetch_avatars.py", desc: "Downloads only the realistic people you pick (Microsoft Rocketbox, MIT licence)", file: "drops/street-scam/fetch_avatars.py" },
        { name: "script.md", desc: "The 5-beat formula and 20 scams that make great shorts", file: "drops/street-scam/script.md" },
        { name: "cut.py", desc: "The editor: vertical cut, one-word captions, SFX and music, loudness", file: "drops/street-scam/cut.py" },
      ],
      howtoTitle: "How to use it",
      howto: [
        "Download the zip and install Blender + the Scales Blender MCP",
        "Paste the install prompt into Claude Code",
        "Type /street-scam and name the scam",
      ],
      prompt: {
        file: "install-prompt.txt",
        button: "Copy install prompt",
        text:
"Set up the street-scam skill from the zip I just downloaded (street-scam.zip in my Downloads folder).\n\n" +
"1. Unzip it and put the street-scam folder in ~/.claude/skills/ (make that folder if it isn't there).\n" +
"2. Check that ~/.claude/skills/street-scam/SKILL.md exists.\n" +
"3. Check for Blender 4.2+, git, ffmpeg, and Python 3 with numpy and scipy. List anything missing and ask me before installing it.\n" +
"4. Check the Scales Blender MCP is connected (blender_status). If not, tell me how to start it.\n" +
"5. Run: python3 ~/.claude/skills/street-scam/fetch_avatars.py Male_Adult_14 Female_Adult_05\n" +
"6. Test it: build example/build_bracelet.py in Blender and show me a still of each shot.\n\n" +
"Then ask me which scam to explain and my channel name, and make a 20 second short with the street-scam skill, showing me the script and cast first.",
      },
    },

    // ── Motion design studio (product launch ads in code) ──
    {
      id: "motion-design-studio",
      links: [
        "https://x.com/fuckscales/status/2132183300810899641",
      ],
      keywords: [],

      chip: "CLAUDE CODE SKILL",
      title: "The motion design studio kit",
      description:
        "Those clean product launch ads: a chrome 3D object on a card, the card flies into checkout, a click, a circle wipe, a receipt prints, PAID stamp, a +$49.00 counter, coins and confetti, a spinning 3D coin with your logo, then your end card. Hand-drawn scribbles, sparkles and sound on every hit. Every frame is drawn by code, so it renders in about 25 seconds on any laptop at 60 fps, wide and vertical. Drop in your logo SVG and one settings file, or tell Claude a new story and it rebuilds the animation.",
      media: { video: "drops/motion-design-studio/demo.mp4", poster: "drops/motion-design-studio/demo.jpg", label: "What it makes" },
      downloads: [
        { label: "Download motion-design-studio.zip", sub: "The skill + renderer + 3D coin, counter, scribble + export checker + examples", file: "drops/motion-design-studio/motion-design-studio.zip", primary: true, auto: true },
      ],
      insideTitle: "What's inside",
      inside: [
        { name: "SKILL.md", desc: "How to direct it: the beat table, timing and easing, 3D chrome and coin recipes, vertical reflow, sound, checks", file: "drops/motion-design-studio/SKILL.md" },
        { name: "extras.py", desc: "The finishing layer: your logo from an SVG, the 3D coin, the counting pill, scribble underlines, sparkles, arcs", file: "drops/motion-design-studio/extras.py" },
        { name: "fuckscales.json", desc: "Example settings: brand, logo, headline, product, price, button, stamp, colour, and every extra as an on/off switch", file: "drops/motion-design-studio/fuckscales.json" },
      ],
      howtoTitle: "How to use it",
      howto: [
        "Download the zip",
        "Paste the install prompt into Claude Code",
        "Change the settings file to your brand, or describe a new launch",
      ],
      prompt: {
        file: "install-prompt.txt",
        button: "Copy install prompt",
        text:
"Set up the motion-design-studio skill from the zip I just downloaded (motion-design-studio.zip in my Downloads folder).\n\n" +
"1. Unzip it and put the motion-design-studio folder in ~/.claude/skills/ (make that folder if it isn't there).\n" +
"2. Check for Python 3 and ffmpeg, then run pip install -r requirements.txt inside the folder. Ask me before installing anything else.\n" +
"3. Test it: render scripts/render.py --size 540 --fps 30 --out proof.mp4 and show me a few frames.\n\n" +
"Then ask me for my brand name, logo (SVG), colour, product and price, make a copy of examples/fuckscales.json with my details, and render a wide and a vertical 60 fps version. If I describe a different story, use the motion-design-studio skill to rebuild the animation for it.",
      },
    },

    // ── Trick explainer (paper cutouts in Blender) ─────────
    {
      id: "trick-explainer",
      links: [
        "https://x.com/fuckscales/status/2132070994902749263",
      ],
      keywords: [],

      chip: "CLAUDE CODE SKILL",
      title: "The trick explainer kit",
      description:
        "Those viral \"How a fake 50% off tag is built\" shorts. Flat cartoon people act out a sneaky business trick inside a 3D store while the price tag gets circled, struck through and rewritten in marker. Claude checks the trick is real, writes the script, draws your cast, builds the store, office and stockroom in Blender, animates the write-ons, and cuts the short with captions, whooshes and music. All free, no AI credits needed.",
      media: { video: "drops/trick-explainer/demo.mp4", poster: "drops/trick-explainer/demo.jpg", label: "What it makes" },
      downloads: [
        { label: "Download trick-explainer.zip", sub: "The skill + cast generator + Blender sets + editor + example", file: "drops/trick-explainer/trick-explainer.zip", primary: true, auto: true },
        { label: "Download the tutorial", sub: "PDF · 4 pages · install, first short, the 6 beats, fixes", file: "drops/trick-explainer/trick-explainer-tutorial.pdf" },
      ],
      insideTitle: "What's inside",
      inside: [
        { name: "SKILL.md", desc: "The workflow: trick, script, cast, shot list, build, checks, render, voice, edit", file: "drops/trick-explainer/SKILL.md" },
        { name: "cast.py", desc: "Draws the cartoon cast: hair, outfits, glasses, 14 expressions, 11 poses, walk frames", file: "drops/trick-explainer/cast.py" },
        { name: "paperkit.py", desc: "Blender: cutout actors, store, office, stockroom and storefront sets, price signs, marker write-ons, strike lines, calendars", file: "drops/trick-explainer/paperkit.py" },
        { name: "story.md", desc: "The 6-beat formula and 20 tricks that make great shorts", file: "drops/trick-explainer/story.md" },
        { name: "cut.py", desc: "The editor: vertical cut, word-timed captions, SFX and music, loudness", file: "drops/trick-explainer/cut.py" },
      ],
      howtoTitle: "How to use it",
      howto: [
        "Download the zip and install Blender + the Scales Blender MCP",
        "Paste the install prompt into Claude Code",
        "Type /trick-explainer and name the trick",
      ],
      prompt: {
        file: "install-prompt.txt",
        button: "Copy install prompt",
        text:
"Set up the trick-explainer skill from the zip I just downloaded (trick-explainer.zip in my Downloads folder).\n\n" +
"1. Unzip it and put the trick-explainer folder in ~/.claude/skills/ (make that folder if it isn't there).\n" +
"2. Check that ~/.claude/skills/trick-explainer/SKILL.md exists.\n" +
"3. Check for Blender 4.2+, ffmpeg, and Python 3 with pillow, numpy and scipy. List anything missing and ask me before installing it.\n" +
"4. Check the Scales Blender MCP is connected (blender_status). If not, tell me how to start it.\n" +
"5. Test it: run cast.py preview on example/cast.json and show me the line-up, then build example/build_scarcity.py in Blender and show me a still of each shot.\n\n" +
"Then ask me which trick to explain and make a 55 second short with the trick-explainer skill, showing me the script and cast first.",
      },
    },

    // ── POV story (3D Blender story shorts) ─────────────────
    {
      id: "pov-story",
      links: [
        "https://x.com/fuckscales/status/2131810880660840745",
      ],
      keywords: [],

      chip: "CLAUDE CODE SKILL",
      title: "The 3D POV story kit",
      description:
        "Those viral 3D story shorts everyone says are made with GPT Astra and Blender. \"I was riding down the highway when...\", chase cams, a glossy 3D world, readable labels and big pop captions. Claude writes the story, plans a new shot every 2 seconds, builds the sets, bikes, cars and props in Blender through the Scales Blender MCP, renders it, and cuts the short with captions, engine, sirens and music. Blender does the heavy lifting, so it's free.",
      media: { video: "drops/pov-story/demo.mp4", poster: "drops/pov-story/demo.jpg", label: "What it makes" },
      downloads: [
        { label: "Download pov-story.zip", sub: "The skill + Blender library + editor + example scene", file: "drops/pov-story/pov-story.zip", primary: true, auto: true },
        { label: "Download the tutorial", sub: "PDF · 4 pages · install, first short, shots, fixes", file: "drops/pov-story/pov-story-tutorial.pdf" },
      ],
      insideTitle: "What's inside",
      inside: [
        { name: "SKILL.md", desc: "The full workflow: story, shot list, sets, cameras, stills check, render, voice, edit", file: "drops/pov-story/SKILL.md" },
        { name: "povkit.py", desc: "The Blender library: highway, city and hospital sets, bike, rider, police, ambulance, traffic, readable labels, phone maps, speedos, chase and swoop cams", file: "drops/pov-story/povkit.py" },
        { name: "cut.py", desc: "The editor: 9:16 cut, word-timed pop captions, synth engine, siren, whooshes and music, ducking, loudness", file: "drops/pov-story/cut.py" },
        { name: "shots.md", desc: "Shot grammar from a viral reference: camera recipes, timing, the checks before every render", file: "drops/pov-story/shots.md" },
        { name: "story.md", desc: "Beat sheet, hooks that stop the scroll, 12 story seeds", file: "drops/pov-story/story.md" },
      ],
      howtoTitle: "How to use it",
      howto: [
        "Download the zip and install Blender + the Scales Blender MCP",
        "Paste the install prompt into Claude Code",
        "Type /pov-story and give it a story idea",
      ],
      prompt: {
        file: "install-prompt.txt",
        button: "Copy install prompt",
        text:
"Set up the pov-story skill from the zip I just downloaded (pov-story.zip in my Downloads folder).\n\n" +
"1. Unzip it and put the pov-story folder in ~/.claude/skills/ (make that folder if it isn't there).\n" +
"2. Check that ~/.claude/skills/pov-story/SKILL.md exists.\n" +
"3. Check for Blender 4.2+, ffmpeg, and Python 3 with numpy and scipy. List anything missing and ask me before installing it.\n" +
"4. Check the Scales Blender MCP is connected (blender_status). If not, tell me how to start it.\n" +
"5. Test it: build example/build_highway.py in Blender and show me a still from each of its 5 shots.\n\n" +
"Then ask me for a story idea and make a 70 second POV story short with the pov-story skill, showing me the script first.",
      },
    },

    // ── Doc explainer ──────────────────────────────────────
    {
      id: "doc-explainer",
      links: [
        "https://x.com/fuckscales/status/2131701884465668188",
      ],
      keywords: ["DOC", "DOCS", "DOCUMENTARY"],

      chip: "CLAUDE CODE SKILL",
      title: "The doc explainer kit",
      description:
        "Those long-form \"armchair documentary\" videos, made by Claude. Calm narration over 3D mannequin reconstructions, paper maps pinned to a wall with red lines, case-file notes with a red highlighter, old console screens and a source note on every claim. Claude researches the story with real sources, writes a chaptered script, plans every shot, quotes the credits before spending any, makes the reconstructions (Higgsfield or Blender), draws the maps and documents in code, adds the voice and music, and cuts a letterboxed 1080p film.",
      media: { video: "drops/doc-explainer/demo.mp4", poster: "drops/doc-explainer/demo.jpg", label: "What it makes" },
      downloads: [
        {
          label: "Download doc-explainer.zip",
          sub: "The skill + map/document engine + editor + example film",
          file: "drops/doc-explainer/doc-explainer.zip",
          primary: true,
          auto: true,
        },
        {
          label: "Download the tutorial",
          sub: "PDF · 4 pages · install, first film, costs, fixes",
          file: "drops/doc-explainer/doc-explainer-tutorial.pdf",
        },
      ],
      insideTitle: "What's inside",
      inside: [
        { name: "SKILL.md", desc: "The full workflow: research, script, shot plan, cost check, reconstructions, code shots, narration, edit, delivery", file: "drops/doc-explainer/SKILL.md" },
        { name: "look.md", desc: "The style bible: the mannequin reconstruction prompt, shot templates, character sheets, thumbnails, Blender materials", file: "drops/doc-explainer/look.md" },
        { name: "gfx.js", desc: "Draws the code shots: pinned paper maps with routes and date tags, case-file notes, CRT screens, timelines, chapter cards, stats", file: "drops/doc-explainer/gfx.js" },
        { name: "edit.py", desc: "The editor: camera moves on stills, grade, grain, letterbox, source notes, narration sync, music ducking, loudness", file: "drops/doc-explainer/edit.py" },
        { name: "timeline.json", desc: "The example film's edit, \"The night nothing happened\" (1983): 10 shots, narration lines, stamp, music", file: "drops/doc-explainer/timeline.json" },
      ],
      howtoTitle: "How to use it",
      howto: [
        "Download the zip",
        "Paste the install prompt into Claude Code",
        "Type /doc-explainer and name a true story",
      ],
      prompt: {
        file: "install-prompt.txt",
        button: "Copy install prompt",
        text:
"Set up the doc-explainer skill from the zip I just downloaded (doc-explainer.zip in my Downloads folder).\n\n" +
"1. Unzip it and put the doc-explainer folder in ~/.claude/skills/ (make that folder if it isn't there).\n" +
"2. Check that ~/.claude/skills/doc-explainer/SKILL.md exists.\n" +
"3. Check for Node 18+, ffmpeg, Python 3 with numpy, pillow and opencv-python, and Playwright with Chromium in the gfx folder. List anything missing and ask me before installing it.\n" +
"4. Test it: render the example shots with node render.cjs ../example/shots/*.js --out ../example/gfx, then python3 edit.py build example/timeline.json --preview, and show me a contact sheet.\n" +
"5. Tell me if the Higgsfield MCP or the Scales Blender MCP is connected (for reconstructions and voice).\n\n" +
"Then ask me for a true story and a length, research it with real sources, show me the outline and script, quote the credits, and make the film with the doc-explainer skill.",
      },
    },

    // ── Map explainer ──────────────────────────────────────
    {
      id: "map-explainer",
      links: [
        "https://x.com/fuckscales/status/2131421878413603262",
      ],
      keywords: ["MAP", "MAPS"],

      chip: "CLAUDE CODE SKILL",
      title: "The map explainer kit",
      description:
        "Those viral map videos, made by Claude. A satellite map fills the screen, the camera whips between places, and glowing zones, routes, countries, emoji, big numbers and captions land on the words. Every frame is drawn by code: no video model, no editor, no stock footage, zero credits. Claude researches the facts, puts every source on screen, shows you the shot list, checks its own frames and renders a 1080x1920 MP4.",
      media: { video: "drops/map-explainer/demo.mp4", poster: "drops/map-explainer/demo.jpg", label: "What it makes" },
      downloads: [
        {
          label: "Download map-explainer.zip",
          sub: "The skill + map engine + example film",
          file: "drops/map-explainer/map-explainer.zip",
          primary: true,
          auto: true,
        },
        {
          label: "Download the tutorial",
          sub: "PDF · 4 pages · install, first video, fixes",
          file: "drops/map-explainer/map-explainer-tutorial.pdf",
        },
      ],
      insideTitle: "What's inside",
      inside: [
        { name: "SKILL.md", desc: "The workflow: research with sources, script, shot list, build, check its own frames, render. Plus every layer and camera setting", file: "drops/map-explainer/SKILL.md" },
        { name: "film.js", desc: "The example film, \"This canal runs on rain\": 32 s, every layer type in use. The only file Claude writes for a new video", file: "drops/map-explainer/film.js" },
        { name: "engine.js", desc: "Draws any frame from time alone: satellite map, crisp close-ups, glows, routes, flows, counters, captions", file: "drops/map-explainer/engine.js" },
        { name: "render.cjs", desc: "Contact sheets for checking, single stills, and the final 1080x1920 MP4 (with voiceover if you add one)", file: "drops/map-explainer/render.cjs" },
      ],
      howtoTitle: "How to use it",
      howto: [
        "Download the zip",
        "Paste the install prompt into Claude Code",
        "Ask for a map explainer about any topic",
      ],
      prompt: {
        file: "install-prompt.txt",
        button: "Copy install prompt",
        text:
"Set up the map-explainer skill from the zip I just downloaded (map-explainer.zip in my Downloads folder).\n\n" +
"1. Unzip it and put the map-explainer folder in ~/.claude/skills/ (make that folder if it isn't there).\n" +
"2. Check that ~/.claude/skills/map-explainer/SKILL.md exists.\n" +
"3. Check for Node 18+, ffmpeg and Playwright with Chromium. List anything missing and ask me before installing it.\n" +
"4. Render the example as a test: in assets/template run node render.cjs --stills 3,10,20,30 and show me the contact sheet.\n\n" +
"Then ask me for a topic and a length, research it with real sources, show me the shot list, and make the video with the map-explainer skill.",
      },
    },

    // ── Self-install reel ──────────────────────────────────
    {
      id: "self-install-reel",
      links: [
        "https://x.com/fuckscales/status/2130756786621980993",
      ],
      keywords: ["REEL", "INSTALL"],

      chip: "CLAUDE + HIGGSFIELD",
      title: "The self-install reel kit",
      description:
        "The \"watch it install itself\" reel. The old fixture pops out, the new one floats in, screws spin home and nobody touches a thing. Give Claude your job photos in order, or one photo and the steps, and it builds the whole reel: step photos that keep the same room, start-to-end clips, frame checks, the hook box and free music, 1080x1920. It quotes every model before spending a credit and hands you a receipt. About 35 credits a reel.",
      // media: { video: "drops/self-install-reel/demo.mp4", poster: "drops/self-install-reel/demo.jpg", label: "WHAT IT MAKES" },
      downloads: [
        {
          label: "Download all (.zip)",
          sub: "Skill + reel.py + example plan + fonts",
          file: "drops/self-install-reel/self-install-reel-kit.zip",
          primary: true,
          auto: true,
        },
      ],
      insideTitle: "What's inside",
      inside: [
        { name: "SKILL.md", desc: "The whole workflow: photos, step edits, clip prompts, previews, frame checks, stitch, receipt. Plus today's model prices", file: "drops/self-install-reel/SKILL.md" },
        { name: "reel.py", desc: "The free half, runs on your computer: prep photos, exact close-ups, frame-by-frame checks, hook box, music, stitch, side by side, receipt", file: "drops/self-install-reel/reel.py" },
        { name: "plan.example.json", desc: "A full kitchen faucet job with every photo edit and every clip prompt written out", file: "drops/self-install-reel/plan.example.json" },
        { name: "README.md", desc: "Install and quick start", file: "drops/self-install-reel/README.md" },
      ],
      howtoTitle: "How to use it",
      howto: [
        "Download all (.zip)",
        "Copy the install prompt and paste it into Claude Code",
        "Send Claude your job photos (or one photo and the steps)",
      ],
      prompt: {
        file: "install-prompt.txt",
        button: "Copy install prompt",
        text:
"Set up the self-install-reel skill from the zip I just downloaded (self-install-reel-kit.zip in my Downloads folder).\n\n" +
"1. Unzip it and put the self-install-reel folder in ~/.claude/skills/ (make that folder if it isn't there).\n" +
"2. Make sure ~/.claude/skills/self-install-reel/ has SKILL.md and reel.py in it.\n" +
"3. Look for ffmpeg, Python 3, Pillow and numpy. List anything missing and ask me before you install it.\n" +
"4. See what I have for making images and video from a start frame and an end frame. The Higgsfield MCP connected to Claude is the default. Tell me what you found.\n" +
"5. Confirm it's ready.\n\n" +
"After that, ask me for my job photos (a folder, in order) or one photo plus the steps, show me the credit estimate, and make the reel with the self-install-reel skill.",
      },
    },

    // ── Blender MCP kit ────────────────────────────────────
    {
      id: "blender-mcp",
      links: [
        // "https://x.com/fuckscales/status/POST_ID",
      ],
      keywords: ["BLENDER", "3D"],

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
  ],
};
