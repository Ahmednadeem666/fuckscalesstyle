// ─────────────────────────────────────────────────────────────
//  SITE SETTINGS. Drops (files, links, keywords) live in db.js.
// ─────────────────────────────────────────────────────────────
window.SITE = {
  name: "fuckscales",
  handle: "fuckscales",            // your X handle, no @
  verified: false,                 // true = show the blue check next to your name
  avatar: "https://unavatar.io/x/fuckscales", // or "assets/avatar.png"
  badge: "FREE DROPS",
  theme: "grape",                  // "ocean" (deep blue) | "grape" (purple) | "cream" (light)

  // Step 2 of the unlock. Set any to false/"" to remove that step.
  // repost: they repost the exact post they pasted (or the drop's post if they typed a keyword).
  gate: {
    repost: true,
    followX: true,
    telegram: "https://t.me/affcooker",
  },
};
