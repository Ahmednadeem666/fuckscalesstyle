// Example film: "This canal runs on rain" (Panama Canal drought, 2023). 32 s, 1080x1920.
// Facts: Panama Canal Authority (pancanal.com) advisories and statements, Oct–Dec 2023; Britannica, "Panama Canal: Locks".
// One sentence = one shot. lon/lat in degrees (west and south negative). in/out in seconds.
window.FILM = {
  size: [1080, 1920],
  fps: 30,
  duration: 32,
  // audio: "voiceover.mp3",

  camera: [
    { t: 0.0, lon: -88, lat: 10, span: 62, rot: -2 },
    { t: 2.4, lon: -79.8, lat: 9.1, span: 24, rot: 1, whip: 1.7 },
    { t: 3.9, lon: -79.72, lat: 9.15, span: 2.4, rot: 2, whip: 1.3 },
    { t: 7.6, lon: -79.71, lat: 9.15, span: 2.2, rot: 2 },
    { t: 12.4, lon: -79.7, lat: 9.12, span: 2.7, rot: 1 },
    { t: 14.4, lon: -101, lat: 3, span: 64, rot: -2, whip: 1.8 },
    { t: 17.4, lon: -99, lat: 3, span: 60, rot: -2 },
    { t: 19.0, lon: -79.8, lat: 9.1, span: 22, rot: 1, whip: 1.5 },
    { t: 21.6, lon: -79.75, lat: 9.05, span: 20, rot: 2 },
    { t: 27.4, lon: -79.7, lat: 9.0, span: 17, rot: 2 },
    { t: 30.2, lon: -83, lat: 7, span: 60, rot: -1, whip: 2.2 },
    { t: 32.0, lon: -83, lat: 7, span: 57, rot: -1 },
  ],

  layers: [
    // 1 · This canal runs on rain.
    { type: "fill", country: "Panama", color: "#ffb020", alpha: 0.32, in: 1.6, out: 3.7 },
    { type: "place", text: "PANAMA CANAL", lon: -79.75, lat: 9.75, side: "center", size: 50, in: 2.1, out: 3.5, fade: 0.25 },

    // 2 · Ships climb 26 m to a freshwater lake, then drop back to the sea.
    { type: "place", text: "CARIBBEAN", lon: -79.4, lat: 9.55, side: "center", size: 40, dot: false, color: "#bfe6ff", in: 3.8, out: 12.2 },
    { type: "place", text: "PACIFIC", lon: -79.15, lat: 8.5, side: "center", size: 40, dot: false, color: "#bfe6ff", in: 3.8, out: 12.2 },
    { type: "glow", lon: -79.86, lat: 9.16, rx: 0.15, ry: 0.1, color: "#33a6ff", alpha: 0.8, seed: 4, in: 4.3, out: 12.4 },
    { type: "place", text: "Gatún Lake", lon: -79.9, lat: 9.15, side: "left", size: 42, in: 4.8, out: 7.6 },
    { type: "route", path: [[-79.93, 9.6], [-79.92, 9.36], [-79.92, 9.27], [-79.86, 9.17], [-79.74, 9.13], [-79.67, 9.07], [-79.61, 9.02], [-79.58, 8.97], [-79.54, 8.9], [-79.49, 8.76]], color: "#ffd23f", width: 10, ride: "🚢", rideSize: 80, draw: 3.4, in: 4.0, out: 7.8 },
    { type: "stat", to: 26, suffix: " m", label: "up to a lake, then back down", x: 0.5, y: 0.2, size: 170, glow: "#2aa8ff", dur: 1.6, in: 4.2, out: 7.7 },

    // 3 · Every crossing flushes about 200 million litres into the sea.
    { type: "flow", path: [[-79.86, 9.17], [-79.92, 9.27], [-79.92, 9.36], [-79.93, 9.6]], color: "#7fd0ff", count: 30, spread: 0.03, speed: 0.8, width: 5, in: 8.0, out: 12.4 },
    { type: "flow", path: [[-79.86, 9.17], [-79.74, 9.13], [-79.61, 9.02], [-79.54, 8.9], [-79.49, 8.76]], color: "#7fd0ff", count: 30, spread: 0.03, speed: 0.8, width: 5, seed: 9, in: 8.0, out: 12.4 },
    { type: "stat", to: 200, suffix: "M", label: "litres of fresh water, per ship", x: 0.5, y: 0.2, size: 190, glow: "#2aa8ff", dur: 1.8, in: 8.1, out: 12.4 },
    { type: "source", text: "Source: Britannica, Panama Canal locks", in: 8.4, out: 12.4 },

    // 4 · In 2023, El Niño warmed the Pacific and the rain stopped.
    { type: "glow", lon: -112, lat: 0, rx: 14, ry: 5, color: "#ff3d1a", alpha: 0.65, seed: 2, tilt: -4,
      to: { at: 14.6, dur: 2.6, lon: -105, rx: 30, ry: 8 }, in: 13.9, out: 19.4 },
    { type: "place", text: "El Niño", lon: -112, lat: 6.5, side: "center", size: 52, dot: false, color: "#ffd2c2", in: 14.8, out: 17.8 },
    { type: "mood", tone: "heat", strength: 0.45, in: 13.8, out: 21.4 },
    { type: "emoji", char: "☀️", lon: -80.5, lat: 13.5, size: 130, in: 15.4, out: 21.4 },
    { type: "glow", lon: -79.9, lat: 9.0, rx: 2.2, ry: 1.4, color: "#ff8a1e", alpha: 0.55, seed: 6, in: 15.6, out: 27.6 },

    // 5 · October was the driest on record.
    { type: "headline", text: "DRIEST\nOCTOBER\nON RECORD", x: 0.5, y: 0.22, size: 116, glow: "#ff7a18", in: 19.2, out: 21.6 },
    { type: "source", text: "Source: Panama Canal Authority, Oct 2023", in: 19.2, out: 21.6 },

    // 6 · So the canal cut traffic from 36 ships a day to 22. A first in its history.
    { type: "mood", tone: "night", strength: 0.35, in: 21.6, out: 28.4 },
    { type: "stat", from: 36, to: 22, label: "ships a day", x: 0.5, y: 0.2, size: 210, glow: "#ff2a2a", dur: 1.5, in: 24.2, out: 27.6 },
    { type: "ping", lon: -79.75, lat: 9.08, radius: 120, circle: true, rings: false, in: 22.6, out: 27.6 },
    { type: "emoji", char: "🚢", lon: -79.3, lat: 8.45, size: 74, seed: 1, in: 23.0, out: 27.8 },
    { type: "emoji", char: "🚢", lon: -79.05, lat: 8.6, size: 74, seed: 2, in: 23.3, out: 27.8 },
    { type: "emoji", char: "🚢", lon: -79.55, lat: 8.25, size: 74, seed: 3, in: 23.6, out: 27.8 },
    { type: "emoji", char: "🚢", lon: -80.2, lat: 9.85, size: 74, seed: 4, in: 23.9, out: 27.8 },
    { type: "emoji", char: "🚢", lon: -79.75, lat: 9.95, size: 74, seed: 5, in: 24.2, out: 27.8 },
    { type: "emoji", char: "🚢", lon: -78.8, lat: 8.35, size: 74, seed: 6, in: 24.5, out: 27.8 },
    { type: "headline", text: "A FIRST IN\n109 YEARS", x: 0.5, y: 0.37, size: 70, glow: "#ff2a2a", in: 25.9, out: 27.6 },
    { type: "source", text: "Source: Panama Canal Authority, Dec 2023", in: 22.0, out: 27.6 },

    // 7 · The world's shortcut runs on rain.
    { type: "route", path: [[-79.93, 9.6], [-79.92, 9.36], [-79.92, 9.27], [-79.86, 9.17], [-79.74, 9.13], [-79.67, 9.07], [-79.61, 9.02], [-79.58, 8.97], [-79.54, 8.9], [-79.49, 8.76]], color: "#ffd23f", width: 7, draw: 0.6, head: false, in: 28.4 },
    { type: "emoji", char: "🌧", lon: -79.8, lat: 12.5, size: 120, in: 29.6 },
    { type: "headline", text: "IT RUNS\nON RAIN", x: 0.5, y: 0.22, size: 140, glow: "#2a8bff", in: 30.0 },
  ],

  captions: [
    [0.3, 3.1, "This canal runs on rain."],
    [3.3, 7.7, "Ships climb 26 meters to a freshwater lake, then drop back to the sea."],
    [7.9, 12.5, "Every crossing flushes about 200 million litres into the sea."],
    [12.7, 17.5, "In 2023, El Niño warmed the Pacific and the rain stopped."],
    [17.7, 21.5, "October was the driest on record."],
    [21.7, 27.5, "So the canal cut traffic from 36 ships a day to 22. A first in its history."],
    [27.7, 31.8, "The world's shortcut runs on rain."],
  ],
};
