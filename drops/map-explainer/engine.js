/* Map explainer engine · @fuckscales
 * Draws any frame of a film as a pure function of time: drawFrame(ctx, t).
 * The film itself lives in film.js (window.FILM). You don't need to edit this file.
 */
(function () {
  "use strict";

  const FILM = window.FILM;
  const W = (FILM.size || [1080, 1920])[0], H = (FILM.size || [1080, 1920])[1];
  const FONT = '"Display", "Montserrat", "Arial Black", system-ui, sans-serif';
  const EMOJI = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';
  const FADE = 0.35;

  // ───────────── small maths ─────────────
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, u) => a + (b - a) * u;
  const easeIO = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
  const easeOut = (u) => 1 - Math.pow(1 - u, 3);
  const pop = (u) => { u = clamp(u); const c = 1.7; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };
  const rnd = (seed) => { let s = (seed * 9301 + 49297) % 233280; return () => ((s = (s * 9301 + 49297) % 233280) / 233280); };
  const alphaOf = (L, t) => {
    if (t < L.in) return 0;
    const out = L.out == null ? Infinity : L.out;
    if (t > out) return 0;
    const f = L.fade == null ? FADE : L.fade;
    return clamp((t - L.in) / f) * clamp((out - t) / f);
  };
  const hexA = (hex, a) => {
    const h = hex.replace("#", "");
    const n = parseInt(h.length === 3 ? h.split("").map((c) => c + c).join("") : h, 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
  };

  // ───────────── camera ─────────────
  const KEYS = (FILM.camera || []).slice().sort((a, b) => a.t - b.t);
  function camAt(t) {
    if (!KEYS.length) return { lon: 0, lat: 0, span: 120, rot: 0 };
    let k0 = KEYS[0], k1 = KEYS[0];
    if (t <= KEYS[0].t) k1 = KEYS[0];
    else if (t >= KEYS[KEYS.length - 1].t) k0 = k1 = KEYS[KEYS.length - 1];
    else for (let i = 0; i < KEYS.length - 1; i++) if (t >= KEYS[i].t && t < KEYS[i + 1].t) { k0 = KEYS[i]; k1 = KEYS[i + 1]; break; }
    let lon, lat, span, rot;
    if (k0 === k1) { lon = k0.lon; lat = k0.lat; span = k0.span; rot = k0.rot || 0; }
    else {
      const start = k1.whip ? Math.max(k0.t, k1.t - k1.whip) : k0.t;
      const e = easeIO(clamp((t - start) / (k1.t - start)));
      lon = lerp(k0.lon, k1.lon, e);
      lat = lerp(k0.lat, k1.lat, e);
      rot = lerp(k0.rot || 0, k1.rot || 0, e);
      // fly: zoom out a little in the middle of long moves
      const dist = Math.hypot(k1.lon - k0.lon, k1.lat - k0.lat);
      const bump = k1.fly === false ? 0 : Math.min(1.2, (dist / Math.max(k0.span, k1.span)) * 0.55);
      span = Math.exp(lerp(Math.log(k0.span), Math.log(k1.span), e)) * (1 + bump * Math.sin(Math.PI * e));
    }
    // the camera never stops: slow drift and breathing
    const d = FILM.drift == null ? 1 : FILM.drift;
    lon += Math.sin(t * 0.21) * span * 0.006 * d;
    lat += Math.cos(t * 0.17) * span * 0.005 * d;
    span *= 1 + Math.sin(t * 0.23 + 1) * 0.012 * d;
    return { lon, lat, span: Math.max(span, 4), rot };
  }

  // camera → screen
  let CAM = camAt(0), K = W / CAM.span, COS = 1, SIN = 0;
  function setCam(t) {
    CAM = camAt(t); K = W / CAM.span;
    const r = (CAM.rot * Math.PI) / 180; COS = Math.cos(r); SIN = Math.sin(r);
  }
  function wrapLon(lon) { return lon + 360 * Math.round((CAM.lon - lon) / 360); }
  function P(lon, lat) {
    const x = (wrapLon(lon) - CAM.lon) * K, y = -(lat - CAM.lat) * K;
    return [W / 2 + x * COS - y * SIN, H / 2 + x * SIN + y * COS];
  }
  function mapTransform(ctx, off = 0) { // draw in (lon, -lat) degree space
    ctx.translate(W / 2, H / 2);
    ctx.rotate((CAM.rot * Math.PI) / 180);
    ctx.scale(K, K);
    ctx.translate(-CAM.lon + off, CAM.lat);
  }
  function wrapOffsets() { // which ±360 copies of the world are on screen
    const half = (Math.hypot(W, H) / 2) / K;
    const out = [];
    for (const off of [-360, 0, 360]) {
      const a = -180 + off, b = 180 + off;
      if (b > CAM.lon - half && a < CAM.lon + half) out.push(off);
    }
    return out;
  }

  // ───────────── assets ─────────────
  let BASE = null; // graded basemap canvas
  const COUNTRY = {}; // name → { path: Path2D, box }
  let ALL = null; // Path2D of every border

  function decodeWorld(topo) {
    const sx = topo.transform.scale[0], sy = topo.transform.scale[1];
    const tx = topo.transform.translate[0], ty = topo.transform.translate[1];
    const arcs = topo.arcs.map((arc) => {
      let x = 0, y = 0;
      return arc.map(([dx, dy]) => { x += dx; y += dy; return [x * sx + tx, y * sy + ty]; });
    });
    const ringPts = (ring) => {
      const pts = [];
      for (const i of ring) {
        const a = i >= 0 ? arcs[i] : arcs[~i].slice().reverse();
        for (let j = pts.length ? 1 : 0; j < a.length; j++) pts.push(a[j]);
      }
      return pts;
    };
    ALL = new Path2D();
    for (const g of topo.objects.countries.geometries) {
      const name = g.properties && g.properties.name;
      const polys = g.type === "Polygon" ? [g.arcs] : g.type === "MultiPolygon" ? g.arcs : [];
      const p = new Path2D();
      const box = [999, 999, -999, -999];
      for (const poly of polys) for (const ring of poly) {
        const pts = ringPts(ring);
        pts.forEach(([lo, la], i) => {
          (i ? p.lineTo : p.moveTo).call(p, lo, -la);
          (i ? ALL.lineTo : ALL.moveTo).call(ALL, lo, -la);
          box[0] = Math.min(box[0], lo); box[1] = Math.min(box[1], la); box[2] = Math.max(box[2], lo); box[3] = Math.max(box[3], la);
        });
        p.closePath();
      }
      if (name) COUNTRY[name] = { path: p, box };
    }
  }

  function gradeBase(img) {
    const c = document.createElement("canvas");
    c.width = img.naturalWidth; c.height = img.naturalHeight;
    const g = c.getContext("2d");
    const look = FILM.look || {};
    g.filter = `saturate(${look.saturate ?? 1.25}) contrast(${look.contrast ?? 1.18}) brightness(${look.brightness ?? 0.78})`;
    g.drawImage(img, 0, 0);
    g.filter = "none";
    g.globalCompositeOperation = "soft-light";
    g.fillStyle = look.tint || "#0b2a5a";
    g.fillRect(0, 0, c.width, c.height);
    return c;
  }

  window.MAP_READY = false;
  async function load() {
    const img = new Image();
    img.src = FILM.map || "assets/earth.jpg";
    await img.decode();
    BASE = gradeBase(img);
    if (window.WORLD) decodeWorld(window.WORLD);
    try { await document.fonts.load(`900 80px Display`); await document.fonts.ready; } catch (e) {}
    window.MAP_READY = true;
  }

  // ───────────── base map ─────────────
  function drawBase(ctx) {
    ctx.fillStyle = "#020812";
    ctx.fillRect(0, 0, W, H);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    const offs = wrapOffsets();
    // detail mode: the satellite image is ~11 px per degree, so as the camera zooms in
    // we blend to crisp vector land + coastlines (0 = all satellite, 1 = mostly vector)
    const look = FILM.look || {};
    const detail = ALL ? clamp(((look.detailFrom ?? 26) - CAM.span) / ((look.detailFrom ?? 26) - (look.detailFull ?? 7))) : 0;
    if (detail > 0) {
      ctx.fillStyle = look.ocean || "#072448";
      ctx.fillRect(0, 0, W, H);
      for (const off of offs) {
        ctx.save(); mapTransform(ctx, off);
        ctx.fillStyle = look.land || "#1f3a27";
        ctx.fill(ALL);
        ctx.restore();
      }
    }
    for (const off of offs) {
      ctx.save(); mapTransform(ctx, off);
      ctx.globalAlpha = 1 - 0.62 * detail;
      ctx.drawImage(BASE, -180, -90, 360, 180);
      ctx.restore();
    }
    if (ALL && FILM.borders !== false) {
      for (const off of offs) {
        ctx.save(); mapTransform(ctx, off);
        ctx.lineJoin = "round";
        if (detail > 0) { // soft coast glow, then the line
          ctx.strokeStyle = `rgba(140,210,255,${0.10 * detail})`;
          ctx.lineWidth = 9 / K;
          ctx.stroke(ALL);
        }
        ctx.strokeStyle = `rgba(255,255,255,${0.2 + 0.3 * detail})`;
        ctx.lineWidth = (1.4 + 1.2 * detail) / K;
        ctx.stroke(ALL);
        ctx.restore();
      }
    }
  }

  function drawFinish(ctx) {
    // vignette + a darker band behind captions for readability
    const v = ctx.createRadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.5, H * 0.72);
    v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,0.55)");
    ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
    const b = ctx.createLinearGradient(0, H * 0.62, 0, H);
    b.addColorStop(0, "rgba(0,0,0,0)"); b.addColorStop(1, "rgba(0,0,0,0.5)");
    ctx.fillStyle = b; ctx.fillRect(0, H * 0.62, W, H * 0.38);
  }

  // ───────────── path helpers (screen space) ─────────────
  function smooth(points, steps = 24) { // Catmull-Rom through screen points
    if (points.length < 3) {
      const out = [];
      const [a, b] = [points[0], points[points.length - 1]];
      for (let i = 0; i <= steps * 2; i++) out.push([lerp(a[0], b[0], i / (steps * 2)), lerp(a[1], b[1], i / (steps * 2))]);
      return out;
    }
    const pts = [points[0], ...points, points[points.length - 1]], out = [];
    for (let i = 1; i < pts.length - 2; i++) {
      const [p0, p1, p2, p3] = [pts[i - 1], pts[i], pts[i + 1], pts[i + 2]];
      for (let s = 0; s < steps; s++) {
        const u = s / steps, u2 = u * u, u3 = u2 * u;
        out.push([0, 1].map((k) => 0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * u + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * u3)));
      }
    }
    out.push(points[points.length - 1]);
    return out;
  }
  function measure(pts) {
    const acc = [0];
    for (let i = 1; i < pts.length; i++) acc.push(acc[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    return acc;
  }
  function at(pts, acc, d) { // point + tangent at distance d
    const L = acc[acc.length - 1]; d = clamp(d, 0, L);
    let i = 1; while (i < acc.length - 1 && acc[i] < d) i++;
    const seg = acc[i] - acc[i - 1] || 1, u = (d - acc[i - 1]) / seg;
    const a = pts[i - 1], b = pts[i];
    const dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy) || 1;
    return { x: lerp(a[0], b[0], u), y: lerp(a[1], b[1], u), tx: dx / n, ty: dy / n };
  }
  function screenPath(lonlats) {
    // keep longitudes continuous along the path, then project
    const cont = [];
    lonlats.forEach(([lo, la], i) => {
      if (i) { const prev = cont[i - 1][0]; lo = lo + 360 * Math.round((prev - lo) / 360); }
      cont.push([lo, la]);
    });
    const shift = 360 * Math.round((CAM.lon - cont[0][0]) / 360);
    return cont.map(([lo, la]) => {
      const x = (lo + shift - CAM.lon) * K, y = -(la - CAM.lat) * K;
      return [W / 2 + x * COS - y * SIN, H / 2 + x * SIN + y * COS];
    });
  }

  // ───────────── layers ─────────────
  const draw = {};

  draw.glow = (ctx, L, t, a) => { // soft blob: heat, cold, drought, smoke, rain
    let lon = L.lon, lat = L.lat, rx = L.rx, ry = L.ry ?? L.rx;
    if (L.to) {
      const e = easeIO(clamp((t - (L.to.at ?? L.in)) / (L.to.dur ?? 2)));
      lon = lerp(lon, L.to.lon ?? lon, e); lat = lerp(lat, L.to.lat ?? lat, e);
      rx = lerp(rx, L.to.rx ?? rx, e); ry = lerp(ry, L.to.ry ?? ry, e);
    }
    const [x, y] = P(lon, lat);
    const R = rnd(L.seed || 3);
    const grow = 0.55 + 0.45 * easeOut(clamp((t - L.in) / 1.2));
    ctx.save();
    ctx.globalCompositeOperation = L.blend || "screen";
    ctx.translate(x, y);
    ctx.rotate(((L.tilt || 0) * Math.PI) / 180 + (CAM.rot * Math.PI) / 180);
    ctx.scale(1, (ry / rx));
    const r = rx * K * grow;
    const lobes = L.lobes || 7;
    for (let i = 0; i < lobes; i++) {
      const ang = R() * Math.PI * 2 + Math.sin(t * 0.4 + i) * 0.15;
      const dist = r * (0.15 + R() * 0.35);
      const cx = Math.cos(ang) * dist, cy = Math.sin(ang) * dist;
      const rr = r * (0.55 + R() * 0.35) * (1 + 0.04 * Math.sin(t * 0.9 + i * 1.7));
      const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, rr);
      const al = (L.alpha ?? 0.5) * a / Math.sqrt(lobes / 3);
      g.addColorStop(0, hexA(L.color || "#ff4d1a", al));
      g.addColorStop(0.55, hexA(L.color || "#ff4d1a", al * 0.45));
      g.addColorStop(1, hexA(L.color || "#ff4d1a", 0));
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(cx, cy, rr, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();
  };

  draw.fill = (ctx, L, t, a) => { // country lights up
    const names = Array.isArray(L.country) ? L.country : [L.country];
    const color = L.color || "#ffb020";
    const grow = easeOut(clamp((t - L.in) / 0.6));
    for (const off of wrapOffsets()) {
      ctx.save(); mapTransform(ctx, off);
      for (const n of names) {
        const c = COUNTRY[n];
        if (!c) { if (!draw._warned) { console.warn("unknown country", n); draw._warned = 1; } continue; }
        ctx.fillStyle = hexA(color, (L.alpha ?? 0.45) * a * grow);
        ctx.fill(c.path);
        ctx.shadowColor = hexA(color, 0.9 * a);
        ctx.shadowBlur = 18;
        ctx.strokeStyle = hexA(color, 0.95 * a);
        ctx.lineWidth = (L.line ?? 3) / K;
        ctx.stroke(c.path);
        ctx.shadowBlur = 0;
      }
      ctx.restore();
    }
  };

  draw.flow = (ctx, L, t, a) => { // streaks travelling along a path: winds, currents, money, people
    const pts = smooth(screenPath(L.path));
    const acc = measure(pts), len = acc[acc.length - 1];
    const R = rnd(L.seed || 7);
    const n = L.count || 36, spread = (L.spread ?? 1.2) * K, tail = (L.tail ?? 0.09) * len;
    const speed = (L.speed ?? 1) * len * 0.22;
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    ctx.lineCap = "round";
    for (let i = 0; i < n; i++) {
      const off = (R() - 0.5) * spread, ph = R(), sp = speed * (0.75 + R() * 0.5);
      const head = ((ph * len + (t - L.in) * sp) % (len + tail));
      const seg = 7;
      for (let s = 0; s < seg; s++) {
        const d0 = head - tail * (1 - s / seg), d1 = head - tail * (1 - (s + 1) / seg);
        if (d1 < 0 || d0 > len) continue;
        const p0 = at(pts, acc, d0), p1 = at(pts, acc, d1);
        const edge = Math.min(1, head / (len * 0.08), (len - head + tail) / (len * 0.08));
        ctx.strokeStyle = hexA(L.color || "#bfe6ff", (L.alpha ?? 0.7) * a * ((s + 1) / seg) * clamp(edge));
        ctx.lineWidth = (L.width ?? 3.2) * (0.6 + 0.4 * (s + 1) / seg);
        ctx.beginPath();
        ctx.moveTo(p0.x - p0.ty * off, p0.y + p0.tx * off);
        ctx.lineTo(p1.x - p1.ty * off, p1.y + p1.tx * off);
        ctx.stroke();
      }
    }
    ctx.restore();
  };

  draw.route = (ctx, L, t, a) => { // a line that draws itself, with an arrowhead or a rider
    const pts = smooth(screenPath(L.path));
    const acc = measure(pts), len = acc[acc.length - 1];
    const prog = easeIO(clamp((t - L.in) / (L.draw ?? 1.6)));
    const end = len * prog;
    const color = L.color || "#ffd23f", w = L.width ?? 9;
    ctx.save();
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    ctx.shadowColor = hexA(color, 0.8 * a); ctx.shadowBlur = 16;
    ctx.strokeStyle = hexA(color, a);
    ctx.lineWidth = w;
    if (L.dash) ctx.setLineDash([w * 2.2, w * 1.8]);
    ctx.beginPath();
    ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length && acc[i] <= end; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    const tip = at(pts, acc, end);
    ctx.lineTo(tip.x, tip.y);
    ctx.stroke();
    ctx.setLineDash([]);
    if (prog > 0.02 && L.head !== false && !L.ride) {
      const s = w * 2.6;
      ctx.fillStyle = hexA(color, a);
      ctx.beginPath();
      ctx.moveTo(tip.x + tip.tx * s, tip.y + tip.ty * s);
      ctx.lineTo(tip.x - tip.ty * s * 0.75, tip.y + tip.tx * s * 0.75);
      ctx.lineTo(tip.x + tip.ty * s * 0.75, tip.y - tip.tx * s * 0.75);
      ctx.closePath(); ctx.fill();
    }
    ctx.shadowBlur = 0;
    if (L.ride) {
      ctx.font = `${L.rideSize || 84}px ${EMOJI}`;
      ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.globalAlpha = a;
      ctx.fillText(L.ride, tip.x, tip.y - (L.rideSize || 84) * 0.1);
    }
    ctx.restore();
  };

  draw.ping = (ctx, L, t, a) => { // pulsing rings and/or a hand-drawn circle around a place
    const [x, y] = P(L.lon, L.lat);
    const color = L.color || "#ffffff";
    const r = (L.radius ?? 70);
    ctx.save();
    ctx.lineCap = "round";
    if (L.rings !== false) {
      for (let j = 0; j < 3; j++) {
        const ph = (((t - L.in) * 0.7 + j / 3) % 1 + 1) % 1;
        ctx.strokeStyle = hexA(color, a * (1 - ph) * 0.9);
        ctx.lineWidth = 5 * (1 - ph) + 1;
        ctx.beginPath(); ctx.arc(x, y, r * 0.25 + ph * r * 1.2, 0, Math.PI * 2); ctx.stroke();
      }
      ctx.fillStyle = hexA(color, a);
      ctx.shadowColor = hexA(color, a); ctx.shadowBlur = 20;
      ctx.beginPath(); ctx.arc(x, y, 9, 0, Math.PI * 2); ctx.fill();
      ctx.shadowBlur = 0;
    }
    if (L.circle) { // marker-pen circle that draws itself
      const p = easeOut(clamp((t - L.in) / 0.7));
      const R = rnd(L.seed || 11);
      ctx.strokeStyle = hexA(L.circleColor || "#ff3b3b", a);
      ctx.lineWidth = 8;
      ctx.beginPath();
      const steps = 80, rx = r * 1.25, ry = r * 1.05;
      const j = [R(), R(), R()];
      for (let i = 0; i <= steps * p * 1.08; i++) {
        const u = (i / steps) * Math.PI * 2 - 1.9;
        const wob = 1 + 0.05 * Math.sin(u * 2 + j[0] * 6) + 0.03 * Math.sin(u * 5 + j[1] * 6) + (i / steps) * 0.07;
        const px = x + Math.cos(u) * rx * wob, py = y + Math.sin(u) * ry * wob;
        i ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
      }
      ctx.stroke();
    }
    ctx.restore();
  };

  draw.emoji = (ctx, L, t, a) => { // a prop pinned to the map: 🚢 ☀️ 🌧 🏭 🌡
    let lon = L.lon, lat = L.lat;
    if (L.to) {
      const e = easeIO(clamp((t - (L.to.at ?? L.in)) / (L.to.dur ?? 2)));
      lon = lerp(lon, L.to.lon ?? lon, e); lat = lerp(lat, L.to.lat ?? lat, e);
    }
    const [x, y] = P(lon, lat);
    const s = (L.size ?? 110) * pop((t - L.in) / 0.45);
    const bob = Math.sin((t + (L.seed || 0)) * 2.2) * (L.size ?? 110) * 0.04;
    ctx.save();
    ctx.globalAlpha = a;
    ctx.font = `${Math.max(1, s)}px ${EMOJI}`;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.shadowColor = "rgba(0,0,0,0.55)"; ctx.shadowBlur = 18; ctx.shadowOffsetY = 6;
    ctx.fillText(L.char, x, y + bob);
    ctx.restore();
  };

  draw.place = (ctx, L, t, a) => { // dot + place name
    const [x, y] = P(L.lon, L.lat);
    const size = L.size ?? 44, side = L.side || "right";
    const u = easeOut(clamp((t - L.in) / 0.4));
    ctx.save();
    ctx.globalAlpha = a;
    if (L.dot !== false) {
      ctx.fillStyle = L.color || "#fff";
      ctx.beginPath(); ctx.arc(x, y, 8, 0, Math.PI * 2); ctx.fill();
    }
    ctx.font = `800 ${size}px ${FONT}`;
    ctx.textBaseline = "middle";
    ctx.textAlign = side === "left" ? "right" : side === "center" ? "center" : "left";
    const dx = side === "left" ? -22 : side === "center" ? 0 : 22;
    const dy = side === "center" ? -size * 0.95 : 0;
    ctx.lineWidth = size * 0.16; ctx.strokeStyle = "rgba(0,0,0,0.75)"; ctx.lineJoin = "round";
    const tx = x + dx - (1 - u) * 14 * Math.sign(dx || 1), ty = y + dy;
    ctx.strokeText(L.text, tx, ty);
    ctx.fillStyle = L.color || "#fff";
    ctx.fillText(L.text, tx, ty);
    ctx.restore();
  };

  function bigText(ctx, lines, x, y, size, color, glow, a, scale) {
    ctx.save();
    ctx.translate(x, y); ctx.scale(scale, scale);
    ctx.font = `900 ${size}px ${FONT}`;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.lineJoin = "round";
    lines.forEach((ln, i) => {
      const yy = (i - (lines.length - 1) / 2) * size * 1.05;
      if (glow) { ctx.shadowColor = hexA(glow, 0.95 * a); ctx.shadowBlur = size * 0.45; }
      ctx.fillStyle = hexA(color, a);
      ctx.fillText(ln, 0, yy);
      ctx.shadowBlur = 0;
      ctx.lineWidth = Math.max(2, size * 0.035); ctx.strokeStyle = `rgba(0,0,0,${0.35 * a})`;
      ctx.strokeText(ln, 0, yy);
      ctx.fillText(ln, 0, yy);
    });
    ctx.restore();
  }

  draw.headline = (ctx, L, t, a) => { // the big word to remember
    const lines = String(L.text).split("\n");
    bigText(ctx, lines, (L.x ?? 0.5) * W, (L.y ?? 0.22) * H, L.size ?? 118, L.color || "#ffffff", L.glow || "#ff7a18", a, pop((t - L.in) / 0.5));
  };

  draw.stat = (ctx, L, t, a) => { // a number that counts
    const u = easeOut(clamp((t - L.in - 0.15) / (L.dur ?? 1.4)));
    const v = lerp(L.from ?? 0, L.to, u);
    const dec = L.decimals ?? 0;
    const num = v.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    const text = (L.prefix || "") + num + (L.suffix || "");
    const x = (L.x ?? 0.5) * W, y = (L.y ?? 0.22) * H;
    bigText(ctx, [text], x, y, L.size ?? 150, L.color || "#ffffff", L.glow || "#2aa8ff", a, pop((t - L.in) / 0.5));
    if (L.label) {
      ctx.save();
      ctx.globalAlpha = a;
      ctx.font = `800 ${L.labelSize ?? 46}px ${FONT}`;
      ctx.textAlign = "center"; ctx.textBaseline = "top";
      ctx.lineWidth = 9; ctx.strokeStyle = "rgba(0,0,0,0.7)"; ctx.lineJoin = "round";
      const ly = y + (L.size ?? 150) * 0.62;
      ctx.strokeText(L.label, x, ly);
      ctx.fillStyle = "#ffffff";
      ctx.fillText(L.label, x, ly);
      ctx.restore();
    }
  };

  draw.mood = (ctx, L, t, a) => { // whole-frame colour: night, heat, cold, past
    const m = {
      night: ["multiply", "rgba(20,26,60,1)", 0.55],
      heat: ["soft-light", "rgba(255,80,0,1)", 0.55],
      cold: ["soft-light", "rgba(0,140,255,1)", 0.55],
      past: ["color", "rgba(150,110,60,1)", 0.6],
      danger: ["soft-light", "rgba(255,0,30,1)", 0.5],
    }[L.tone || "night"];
    ctx.save();
    ctx.globalCompositeOperation = m[0];
    ctx.globalAlpha = a * (L.strength ?? m[2]);
    ctx.fillStyle = m[1];
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  };

  draw.source = (ctx, L, t, a) => {
    ctx.save();
    ctx.globalAlpha = a * 0.85;
    ctx.font = `700 26px ${FONT}`;
    ctx.textAlign = "center"; ctx.textBaseline = "bottom";
    ctx.fillStyle = "rgba(255,255,255,0.85)";
    ctx.fillText(L.text, W / 2, H - 70);
    ctx.restore();
  };

  // ───────────── captions ─────────────
  const CHUNKS = [];
  (function buildChunks() {
    const max = FILM.captionWords || 3;
    for (const [t0, t1, text] of FILM.captions || []) {
      const words = String(text).split(/\s+/).filter(Boolean);
      const groups = [];
      let cur = [];
      words.forEach((w, i) => {
        cur.push(w);
        const breakHere = /[,.;:!?—]$/.test(w) || cur.length >= max;
        if (breakHere || i === words.length - 1) { groups.push(cur); cur = []; }
      });
      const weight = groups.map((g) => g.join(" ").length + 4);
      const total = weight.reduce((x, y) => x + y, 0);
      let s = t0;
      groups.forEach((g, i) => {
        const d = ((t1 - t0) * weight[i]) / total;
        CHUNKS.push([s, s + d, g.join(" ").replace(/[,.;:]$/, "")]);
        s += d;
      });
    }
  })();
  function drawCaptions(ctx, t) {
    const c = CHUNKS.find(([a, b]) => t >= a && t < b);
    if (!c) return;
    const size = FILM.captionSize || 82, y = (FILM.captionY ?? 0.75) * H;
    const sc = 0.88 + 0.12 * pop((t - c[0]) / 0.18);
    ctx.save();
    ctx.translate(W / 2, y); ctx.scale(sc, sc);
    ctx.font = `900 ${size}px ${FONT}`;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.lineJoin = "round";
    ctx.lineWidth = size * 0.2; ctx.strokeStyle = "rgba(0,0,0,0.92)";
    ctx.strokeText(c[2], 0, 0);
    ctx.fillStyle = FILM.captionColor || "#ffffff";
    ctx.fillText(c[2], 0, 0);
    ctx.restore();
  }

  // ───────────── frame ─────────────
  function drawFrame(ctx, t) {
    setCam(t);
    drawBase(ctx);
    const UI = { headline: 1, stat: 1, source: 1 };
    const layers = FILM.layers || [];
    for (const pass of [0, 1]) {
      if (pass === 1) drawFinish(ctx);
      for (const L of layers) {
        if (!!UI[L.type] !== (pass === 1)) continue;
        const a = alphaOf(L, t);
        if (a <= 0.001) continue;
        const fn = draw[L.type];
        if (fn) fn(ctx, L, t, a);
      }
    }
    drawCaptions(ctx, t);
  }

  window.MAP = { drawFrame, W, H, load, camAt, countries: () => Object.keys(COUNTRY).sort() };
})();
