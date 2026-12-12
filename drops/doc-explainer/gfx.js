/* doc-explainer graphics engine · @fuckscales
 * Draws one "code shot" (map, screen, note, timeline, title, stat) as a pure function of time.
 * A shot file sets window.SHOT = { type, duration, ... }. You don't need to edit this file.
 */
(function () {
  "use strict";
  const S = window.SHOT;
  const W = (S.frame || [1920, 1080])[0], H = (S.frame || [1920, 1080])[1];
  const U = Math.min(W, H) / 1080; // 1 unit = 1px at 1080p, scales for 4K / vertical
  const F = { head: "Head, sans-serif", body: "Body, sans-serif", type: "Type, monospace", typeB: "TypeBold, monospace", tag: "Tag, sans-serif" };
  const RED = S.red || "#d3242c";

  // ───────────── maths ─────────────
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, u) => a + (b - a) * u;
  const easeIO = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
  const easeOut = (u) => 1 - Math.pow(1 - u, 3);
  const prog = (t, at, dur) => clamp((t - at) / dur);
  const rnd = (seed) => { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };
  const life = (o, t) => { // fade in/out of an element with .at / .until
    if (o.at != null && t < o.at) return 0;
    const a = o.at == null ? 1 : clamp((t - o.at) / (o.fade ?? 0.3));
    const b = o.until == null ? 1 : clamp((o.until - t) / (o.fade ?? 0.3));
    return a * b;
  };

  // ───────────── textures (made once) ─────────────
  function noiseCanvas(w, h, seed, base, spread, grainSize = 1) {
    const c = document.createElement("canvas"); c.width = w; c.height = h;
    const g = c.getContext("2d"); const img = g.createImageData(w, h); const r = rnd(seed);
    for (let i = 0; i < w * h; i++) {
      const v = base + (r() - 0.5) * spread;
      img.data[i * 4] = img.data[i * 4 + 1] = img.data[i * 4 + 2] = v; img.data[i * 4 + 3] = 255;
    }
    g.putImageData(img, 0, 0);
    if (grainSize > 1) { const c2 = document.createElement("canvas"); c2.width = w * grainSize; c2.height = h * grainSize; const g2 = c2.getContext("2d"); g2.imageSmoothingEnabled = true; g2.drawImage(c, 0, 0, c2.width, c2.height); return c2; }
    return c;
  }
  let WALL = null, PAPER = null;
  function wall() { // dark plaster / board behind everything
    if (WALL) return WALL;
    const c = document.createElement("canvas"); c.width = W; c.height = H;
    const g = c.getContext("2d");
    g.fillStyle = S.wall || "#0d0e10"; g.fillRect(0, 0, W, H);
    g.globalAlpha = 0.5; g.globalCompositeOperation = "overlay";
    g.drawImage(noiseCanvas(Math.ceil(W / 3), Math.ceil(H / 3), 7, 128, 60, 3), 0, 0);
    g.globalAlpha = 0.25; g.drawImage(noiseCanvas(W, H, 9, 128, 40), 0, 0);
    g.globalCompositeOperation = "source-over"; g.globalAlpha = 1;
    const v = g.createRadialGradient(W * 0.5, H * 0.45, H * 0.1, W * 0.5, H * 0.5, H * 0.95);
    v.addColorStop(0, "rgba(255,255,255,0.05)"); v.addColorStop(1, "rgba(0,0,0,0.65)");
    g.fillStyle = v; g.fillRect(0, 0, W, H);
    return (WALL = c);
  }
  function paperTex(w, h, tone) {
    const c = document.createElement("canvas"); c.width = w; c.height = h;
    const g = c.getContext("2d");
    g.fillStyle = tone; g.fillRect(0, 0, w, h);
    g.globalCompositeOperation = "multiply"; g.globalAlpha = 0.18;
    g.drawImage(noiseCanvas(Math.ceil(w / 2), Math.ceil(h / 2), 3, 200, 90, 2), 0, 0);
    g.globalAlpha = 0.12; g.drawImage(noiseCanvas(w, h, 4, 210, 70), 0, 0);
    g.globalCompositeOperation = "source-over"; g.globalAlpha = 1;
    const e = g.createRadialGradient(w / 2, h / 2, Math.min(w, h) * 0.3, w / 2, h / 2, Math.max(w, h) * 0.75);
    e.addColorStop(0, "rgba(0,0,0,0)"); e.addColorStop(1, "rgba(60,45,20,0.10)");
    g.fillStyle = e; g.fillRect(0, 0, w, h);
    return c;
  }

  // ───────────── shared pieces ─────────────
  function camera(ctx, t) { // slow push + drift, the camera never stops
    const c = S.camera || {};
    const z = lerp(c.from ?? 1.0, c.to ?? 1.07, easeIO(clamp(t / S.duration)));
    const dx = Math.sin(t * 0.37) * W * 0.003 * (c.shake ?? 1) + (c.panX ?? 0) * W * easeIO(clamp(t / S.duration));
    const dy = Math.cos(t * 0.29) * H * 0.003 * (c.shake ?? 1) + (c.panY ?? 0) * H * easeIO(clamp(t / S.duration));
    const fx = (c.focusX ?? 0.5) * W, fy = (c.focusY ?? 0.5) * H;
    ctx.translate(fx + dx, fy + dy); ctx.scale(z, z); ctx.translate(-fx, -fy);
    if (c.tilt) ctx.rotate((c.tilt * Math.PI) / 180);
  }
  function shadowRect(ctx, x, y, w, h, blur, alpha) {
    ctx.save(); ctx.shadowColor = `rgba(0,0,0,${alpha})`; ctx.shadowBlur = blur * U; ctx.shadowOffsetY = blur * 0.35 * U;
    ctx.fillStyle = "#000"; ctx.fillRect(x, y, w, h); ctx.restore();
  }
  function tape(ctx, x, y, w, h, rot) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
    ctx.fillStyle = "rgba(205,205,200,0.55)"; ctx.fillRect(-w / 2, -h / 2, w, h);
    ctx.globalAlpha = 0.35; ctx.strokeStyle = "rgba(255,255,255,0.6)"; ctx.lineWidth = 1;
    for (let i = -w / 2; i < w / 2; i += 6 * U) { ctx.beginPath(); ctx.moveTo(i, -h / 2); ctx.lineTo(i + 3 * U, -h / 2 - 2 * U); ctx.stroke(); }
    ctx.restore();
  }
  function typeTag(ctx, text, x, y, size, a, rot = 0, style = "dark") { // black typewriter label
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(rot);
    ctx.font = `700 ${size}px ${F.typeB}`; ctx.textBaseline = "middle"; ctx.textAlign = "center";
    const w = ctx.measureText(text).width + size * 1.1, h = size * 1.45;
    ctx.shadowColor = "rgba(0,0,0,.5)"; ctx.shadowBlur = 6 * U; ctx.shadowOffsetY = 2 * U;
    ctx.fillStyle = style === "dark" ? "#141414" : "#eceae4"; ctx.fillRect(-w / 2, -h / 2, w, h);
    ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
    ctx.fillStyle = style === "dark" ? "#f1f1ee" : "#141414"; ctx.fillText(text, 0, size * 0.04);
    ctx.restore();
  }
  function pinTag(ctx, d, t) { // pinned date tag with red strings, bottom-left of the board
    const a = life(d, t); if (a <= 0) return;
    const x = (d.x ?? 0.17) * W, y = (d.y ?? 0.78) * H, size = (d.size ?? 64) * U;
    const drop = (1 - easeOut(prog(t, d.at ?? 0, 0.5))) * -30 * U;
    ctx.save(); ctx.globalAlpha = a;
    ctx.strokeStyle = "rgba(200,30,40,0.85)"; ctx.lineWidth = 1.6 * U;
    for (const [sx, sy] of [[-0.05, -0.04], [-0.05, 0.03], [-0.05, 0.11]]) {
      ctx.beginPath(); ctx.moveTo(x - size * 0.6, y + drop); ctx.quadraticCurveTo(x - size * 1.6, y + sy * H * 0.5, x + sx * W - x * 0.0 - x, y + sy * H); ctx.stroke();
    }
    ctx.translate(x, y + drop); ctx.rotate(-0.025);
    ctx.font = `600 ${size}px ${F.tag}`; ctx.textBaseline = "middle";
    const w = ctx.measureText(d.text).width + size * 1.6, h = size * 1.35;
    ctx.shadowColor = "rgba(0,0,0,.6)"; ctx.shadowBlur = 14 * U; ctx.shadowOffsetY = 5 * U;
    ctx.fillStyle = "#e9e8e3"; ctx.fillRect(-size * 0.6, -h / 2, w, h);
    ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
    ctx.fillStyle = "#101010"; ctx.fillText(d.text, size * 0.45, size * 0.05);
    const pg = ctx.createRadialGradient(-size * 0.1, -size * 0.08, 1, 0, 0, size * 0.22);
    pg.addColorStop(0, "#ffffff"); pg.addColorStop(0.4, "#c8c8c8"); pg.addColorStop(1, "#555");
    ctx.fillStyle = pg; ctx.beginPath(); ctx.arc(0, 0, size * 0.2, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
  function sourceNote(ctx, t) { // tiny bracketed source, bottom-left, always on
    if (!S.source) return;
    ctx.save(); ctx.globalAlpha = 0.75 * clamp(t / 0.4);
    ctx.font = `${15 * U}px ${F.type}`; ctx.fillStyle = "#bdbdbd"; ctx.textBaseline = "bottom";
    ctx.fillText(S.source, 22 * U, H - (S.sourceY ?? 125) * U);
    ctx.restore();
  }

  // ───────────── world shapes + projections ─────────────
  let RINGS = null;
  function rings() {
    if (RINGS) return RINGS;
    const topo = window.WORLD; if (!topo) return (RINGS = []);
    const [sx, sy] = topo.transform.scale, [tx, ty] = topo.transform.translate;
    const arcs = topo.arcs.map((arc) => { let x = 0, y = 0; return arc.map(([dx, dy]) => { x += dx; y += dy; return [x * sx + tx, y * sy + ty]; }); });
    const ring = (r) => { const pts = []; for (const i of r) { const a = i >= 0 ? arcs[i] : arcs[~i].slice().reverse(); for (let j = pts.length ? 1 : 0; j < a.length; j++) pts.push(a[j]); } return pts; };
    RINGS = [];
    for (const g of topo.objects.countries.geometries) {
      const polys = g.type === "Polygon" ? [g.arcs] : g.type === "MultiPolygon" ? g.arcs : [];
      const name = g.properties && g.properties.name;
      for (const p of polys) for (const r of p) RINGS.push({ name, pts: ring(r) });
    }
    return RINGS;
  }
  function makeProjection(m) {
    if ((m.projection || "plate") === "polar") { // north azimuthal equidistant, `turn` = meridian pointing down
      const l0 = ((m.turn ?? -100) * Math.PI) / 180;
      return { polar: true, f: (lon, lat) => { const r = 90 - lat, a = (lon * Math.PI) / 180 - l0; return [r * Math.sin(a), r * Math.cos(a)]; } };
    }
    const k = Math.cos(((m.midLat ?? 45) * Math.PI) / 180);
    return { polar: false, f: (lon, lat) => [lon * k, -lat] };
  }
  const PATHS = {}; // per projection key: { list: [Path2D], byName }
  function worldPaths(proj, key) {
    if (PATHS[key]) return PATHS[key];
    const byName = {};
    for (const R of rings()) {
      if (proj.polar && R.pts.some(([, la]) => la < -25)) continue;
      const p = byName[R.name] || (byName[R.name] = new Path2D());
      let shift = 0, prev = null;
      R.pts.forEach(([lo, la], i) => {
        if (!proj.polar && prev != null) { // keep longitudes continuous across the 180° line
          const d = lo + shift - prev;
          if (d > 180) shift -= 360; else if (d < -180) shift += 360;
        }
        const L = lo + shift; prev = L;
        const [x, y] = proj.f(L, la);
        i ? p.lineTo(x, y) : p.moveTo(x, y);
      });
      p.closePath();
    }
    return (PATHS[key] = { list: Object.values(byName), byName });
  }
  let LAND = null;
  function slerpPath(a, b, n = 64, lift = 0) { // great-circle points between [lon,lat] pairs
    const toV = ([lo, la]) => { const l = (lo * Math.PI) / 180, p = (la * Math.PI) / 180; return [Math.cos(p) * Math.cos(l), Math.cos(p) * Math.sin(l), Math.sin(p)]; };
    const A = toV(a), B = toV(b);
    const d = Math.acos(clamp(A[0] * B[0] + A[1] * B[1] + A[2] * B[2], -1, 1)) || 1e-6;
    const out = [];
    for (let i = 0; i <= n; i++) {
      const u = i / n, s1 = Math.sin((1 - u) * d) / Math.sin(d), s2 = Math.sin(u * d) / Math.sin(d);
      const v = [A[0] * s1 + B[0] * s2, A[1] * s1 + B[1] * s2, A[2] * s1 + B[2] * s2];
      const la = (Math.asin(clamp(v[2], -1, 1)) * 180) / Math.PI, lo = (Math.atan2(v[1], v[0]) * 180) / Math.PI;
      out.push([lo, la + Math.sin(Math.PI * u) * lift]);
    }
    return out;
  }

  // ───────────── shot: map (pinned paper map) ─────────────
  function drawMap(ctx, t) {
    const m = S;
    const proj = makeProjection(m), key = (m.projection || "plate") + (m.turn ?? "") + (m.midLat ?? "");
    const wp = worldPaths(proj, key);
    // paper rect on the wall
    const pw = (m.paper?.w ?? 0.68) * W, ph = (m.paper?.h ?? 0.66) * H;
    const px = (W - pw) / 2 + (m.paper?.dx ?? 0) * W, py = (H - ph) / 2 + (m.paper?.dy ?? -0.02) * H;
    const rot = ((m.paper?.rot ?? -0.4) * Math.PI) / 180;
    if (!PAPER) PAPER = paperTex(Math.ceil(pw), Math.ceil(ph), m.landTone || "#d6d6d2");
    ctx.save();
    ctx.translate(px + pw / 2, py + ph / 2); ctx.rotate(rot); ctx.translate(-pw / 2, -ph / 2);
    shadowRect(ctx, 0, 0, pw, ph, 40, 0.8);
    ctx.save();
    ctx.beginPath(); ctx.rect(0, 0, pw, ph); ctx.clip();
    // map camera: centre lon/lat + span (projected degrees across the paper width)
    const keys = (m.view || [{ t: 0, lon: 20, lat: 45, span: 40 }]).slice().sort((a, b) => a.t - b.t);
    let k0 = keys[0], k1 = keys[0];
    for (let i = 0; i < keys.length - 1; i++) if (t >= keys[i].t) { k0 = keys[i]; k1 = keys[i + 1]; }
    if (t >= keys[keys.length - 1].t) k0 = k1 = keys[keys.length - 1];
    const e = k0 === k1 ? 1 : easeIO(clamp((t - Math.max(k0.t, k1.t - (k1.move ?? (k1.t - k0.t)))) / (k1.move ?? (k1.t - k0.t))));
    const [cx0, cy0] = proj.f(k0.lon, k0.lat), [cx1, cy1] = proj.f(k1.lon, k1.lat);
    const cx = lerp(cx0, cx1, e), cy = lerp(cy0, cy1, e);
    const span = Math.exp(lerp(Math.log(k0.span), Math.log(k1.span), e));
    const s = pw / span;
    const P = (lon, lat) => { const [x, y] = proj.f(lon, lat); return [pw / 2 + (x - cx) * s, ph / 2 + (y - cy) * s]; };
    // sea + paper land
    ctx.fillStyle = m.seaTone || "#15171b"; ctx.fillRect(0, 0, pw, ph);
    // land = the paper showing through. Each country is filled separately into a mask so shapes never cancel out.
    if (!LAND) { LAND = document.createElement("canvas"); LAND.width = Math.ceil(pw); LAND.height = Math.ceil(ph); }
    const lg = LAND.getContext("2d");
    lg.setTransform(1, 0, 0, 1, 0, 0); lg.globalCompositeOperation = "source-over"; lg.clearRect(0, 0, LAND.width, LAND.height);
    lg.translate(pw / 2, ph / 2); lg.scale(s, s); lg.translate(-cx, -cy);
    lg.fillStyle = "#fff";
    for (const off of proj.polar ? [0] : [-360 * Math.cos(((m.midLat ?? 45) * Math.PI) / 180), 0, 360 * Math.cos(((m.midLat ?? 45) * Math.PI) / 180)]) {
      lg.save(); lg.translate(off, 0); for (const p of wp.list) lg.fill(p); lg.restore();
    }
    lg.setTransform(1, 0, 0, 1, 0, 0); lg.globalCompositeOperation = "source-in";
    lg.drawImage(PAPER, 0, 0, pw, ph);
    ctx.drawImage(LAND, 0, 0);
    // highlights and borders in map space
    ctx.save();
    ctx.translate(pw / 2, ph / 2); ctx.scale(s, s); ctx.translate(-cx, -cy);
    for (const f of m.fills || []) {
      const a = life(f, t); if (a <= 0) continue;
      for (const n of [].concat(f.country)) { const p = wp.byName[n]; if (!p) continue;
        ctx.globalAlpha = a * easeOut(prog(t, f.at ?? 0, 0.5)); ctx.fillStyle = f.color || "#8c8e92"; ctx.fill(p); }
    }
    ctx.globalAlpha = 1;
    ctx.strokeStyle = "rgba(90,90,92,0.55)"; ctx.lineWidth = 0.9 / s; ctx.lineJoin = "round";
    for (const p of wp.list) ctx.stroke(p);
    for (const o of m.outlines || []) {
      const a = life(o, t); if (a <= 0) continue;
      for (const n of [].concat(o.country)) { const p = wp.byName[n]; if (!p) continue;
        ctx.globalAlpha = a; ctx.strokeStyle = o.color || RED; ctx.lineWidth = (o.width ?? 2.6) / s;
        ctx.setLineDash(o.dash ? [6 / s, 4 / s] : []); ctx.stroke(p); }
    }
    ctx.setLineDash([]); ctx.globalAlpha = 1;
    ctx.restore();
    // routes (great-circle arcs that draw themselves)
    for (const r of m.routes || []) {
      const a = life(r, t); if (a <= 0) continue;
      const pts = (r.great === false ? r.path : slerpPath(r.from, r.to, 80, r.lift ?? 0)).map(([lo, la]) => P(lo, la));
      const p = easeIO(prog(t, r.at ?? 0, r.draw ?? 1.6));
      const n = Math.max(2, Math.floor(pts.length * p));
      ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = r.color || RED; ctx.lineWidth = (r.width ?? 3.2) * U; ctx.lineCap = "round";
      if (r.dash) ctx.setLineDash([10 * U, 8 * U]);
      ctx.shadowColor = r.color || RED; ctx.shadowBlur = (r.glow ?? 10) * U;
      ctx.beginPath(); pts.slice(0, n).forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.stroke();
      ctx.setLineDash([]);
      if (p < 1 && r.head !== false) { const [hx, hy] = pts[n - 1]; ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(hx, hy, 4.5 * U, 0, Math.PI * 2); ctx.fill(); }
      ctx.restore();
    }
    // dots
    for (const d of m.dots || []) {
      const a = life(d, t); if (a <= 0) continue;
      const [x, y] = P(d.lon, d.lat);
      ctx.save(); ctx.globalAlpha = a;
      const ph2 = ((t - (d.at ?? 0)) * 0.8) % 1;
      if (d.pulse !== false) { ctx.strokeStyle = d.color || RED; ctx.lineWidth = 2 * U; ctx.globalAlpha = a * (1 - ph2); ctx.beginPath(); ctx.arc(x, y, (8 + ph2 * 30) * U, 0, Math.PI * 2); ctx.stroke(); ctx.globalAlpha = a; }
      ctx.fillStyle = d.color || RED; ctx.beginPath(); ctx.arc(x, y, (d.r ?? 7) * U, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }
    // labels (typewriter tags) placed on the map
    for (const l of m.labels || []) {
      const a = life(l, t); if (a <= 0) continue;
      const [x, y] = P(l.lon, l.lat);
      typeTag(ctx, l.text, x + (l.dx ?? 0) * U, y + (l.dy ?? 0) * U, (l.size ?? 26) * U, a * easeOut(prog(t, l.at ?? 0, 0.25)), ((l.rot ?? -1) * Math.PI) / 180);
    }
    ctx.restore(); // clip
    // tape on the corners
    tape(ctx, pw * 0.18, -4 * U, 150 * U, 34 * U, -0.03);
    tape(ctx, pw * 0.86, ph + 6 * U, 130 * U, 32 * U, 0.05);
    ctx.restore();
    if (m.date) pinTag(ctx, m.date, t);
  }

  // ───────────── shot: screen (old CRT console) ─────────────
  function drawScreen(ctx, t) {
    const m = S;
    const bw = (m.monitor?.w ?? 0.62) * W, bh = bw * 0.74;
    const bx = (W - bw) / 2, by = (H - bh) / 2 - 0.01 * H;
    // bezel
    ctx.save();
    shadowRect(ctx, bx, by, bw, bh, 60, 0.9);
    const bz = ctx.createLinearGradient(0, by, 0, by + bh); bz.addColorStop(0, "#3a3b3d"); bz.addColorStop(1, "#1c1d1f");
    ctx.fillStyle = bz; roundRect(ctx, bx, by, bw, bh, 26 * U); ctx.fill();
    const sx = bx + bw * 0.07, sy = by + bh * 0.08, sw = bw * 0.86, sh = bh * 0.8;
    ctx.fillStyle = "#050806"; roundRect(ctx, sx - 6 * U, sy - 6 * U, sw + 12 * U, sh + 12 * U, 30 * U); ctx.fill();
    ctx.save(); roundRect(ctx, sx, sy, sw, sh, 26 * U); ctx.clip();
    const tone = m.tone || "#ffb347";
    const bg = ctx.createRadialGradient(sx + sw / 2, sy + sh / 2, 10, sx + sw / 2, sy + sh / 2, sw * 0.7);
    bg.addColorStop(0, "#14110a"); bg.addColorStop(1, "#040403"); ctx.fillStyle = bg; ctx.fillRect(sx, sy, sw, sh);
    // typed lines
    const fs = (m.fontSize ?? 40) * U;
    ctx.font = `700 ${fs}px ${F.typeB}`; ctx.textBaseline = "top";
    let ly = sy + sh * 0.09;
    for (const l of m.lines || []) {
      const a = life(l, t); if (a <= 0) { ly += fs * 1.45; continue; }
      const n = Math.floor((l.text.length + 1) * clamp((t - (l.at ?? 0)) / Math.max(0.05, (l.type ?? 0.035) * l.text.length)));
      const shown = l.text.slice(0, n);
      ctx.globalAlpha = a; ctx.fillStyle = l.color || tone; ctx.shadowColor = l.color || tone; ctx.shadowBlur = 12 * U;
      ctx.fillText(shown + (n <= l.text.length && Math.floor(t * 3) % 2 ? "▌" : ""), sx + sw * 0.07, ly);
      ly += fs * 1.45;
    }
    ctx.globalAlpha = 1; ctx.shadowBlur = 0;
    // banner (big flashing word)
    const b = m.banner;
    if (b && life(b, t) > 0) {
      const a = life(b, t), on = !b.flash || Math.floor((t - b.at) * (b.rate ?? 2.2)) % 2 === 0;
      const by2 = sy + sh * (b.y ?? 0.62), size = (b.size ?? 150) * U;
      ctx.globalAlpha = a * (on ? 1 : 0.18);
      ctx.fillStyle = b.color || "#ff2b2b"; ctx.shadowColor = b.color || "#ff2b2b"; ctx.shadowBlur = 40 * U;
      ctx.font = `700 ${size}px ${F.typeB}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText(b.text, sx + sw / 2, by2);
      if (b.sub) { ctx.shadowBlur = 10 * U; ctx.font = `700 ${size * 0.22}px ${F.typeB}`; ctx.globalAlpha = a * 0.85; ctx.fillText(b.sub, sx + sw / 2, by2 + size * 0.62); }
      ctx.textAlign = "left"; ctx.shadowBlur = 0; ctx.globalAlpha = 1;
    }
    // scanlines + glass
    ctx.globalAlpha = 0.18; ctx.fillStyle = "#000";
    for (let y = sy; y < sy + sh; y += 4 * U) ctx.fillRect(sx, y, sw, 2 * U);
    ctx.globalAlpha = 1;
    const gl = ctx.createRadialGradient(sx + sw * 0.3, sy + sh * 0.2, 10, sx + sw / 2, sy + sh / 2, sw * 0.95);
    gl.addColorStop(0, "rgba(255,255,255,0.06)"); gl.addColorStop(0.75, "rgba(255,255,255,0)"); gl.addColorStop(1, "rgba(0,0,0,0.3)");
    ctx.fillStyle = gl; ctx.fillRect(sx, sy, sw, sh);
    ctx.restore();
    // little LEDs on the bezel
    ["#3cff6a", m.alarm && life(m.alarm, t) > 0 && Math.floor(t * 4) % 2 ? "#ff2b2b" : "#5a1010"].forEach((c, i) => {
      ctx.fillStyle = c; ctx.shadowColor = c; ctx.shadowBlur = 10 * U;
      ctx.beginPath(); ctx.arc(bx + bw * (0.86 + i * 0.04), by + bh * 0.945, 6 * U, 0, Math.PI * 2); ctx.fill();
    });
    ctx.shadowBlur = 0;
    ctx.restore();
    // alarm wash over the room
    if (m.alarm) {
      const a = life(m.alarm, t);
      if (a > 0) {
        const pulse = 0.5 + 0.5 * Math.sin((t - m.alarm.at) * Math.PI * 2 * (m.alarm.rate ?? 1.1));
        ctx.save(); ctx.globalCompositeOperation = "soft-light"; ctx.globalAlpha = a * (0.35 + 0.45 * pulse);
        ctx.fillStyle = "#ff1a1a"; ctx.fillRect(0, 0, W, H); ctx.restore();
        ctx.save(); ctx.globalAlpha = a * 0.25 * pulse;
        const g = ctx.createRadialGradient(W * 0.5, -H * 0.2, 10, W * 0.5, 0, H);
        g.addColorStop(0, "rgba(255,40,40,1)"); g.addColorStop(1, "rgba(255,40,40,0)");
        ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
      }
    }
  }
  function roundRect(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }

  // ───────────── shot: note (case-file page with a highlighter sweep) ─────────────
  function drawNote(ctx, t) {
    const m = S;
    const pw = (m.page?.w ?? 0.46) * W, pad0 = pw * 0.1, fs0 = (m.fontSize ?? 40) * U;
    // measure the content so the page fits it
    ctx.save(); ctx.font = `700 ${fs0 * 1.15}px ${F.typeB}`;
    const titleLines = m.title ? wrap(ctx, m.title, 0, 0, pw - pad0 * 2).length : 0;
    ctx.font = `${fs0}px ${F.type}`;
    const bodyLines = wrap(ctx, m.text || "", 0, 0, pw - pad0 * 2).length;
    ctx.restore();
    const need = pw * 0.1 + (m.kicker ? fs0 * 1.1 : 0) + (titleLines ? titleLines * fs0 * 1.35 + fs0 * 1.5 : 0) + bodyLines * fs0 * 1.5 + pw * 0.12;
    const ph = Math.min(H * 0.86, Math.max(need, pw * 0.62));
    const px = (W - pw) / 2 + (m.page?.dx ?? 0) * W, py = (H - ph) / 2 + (m.page?.dy ?? 0.02) * H;
    if (!PAPER) PAPER = paperTex(Math.ceil(pw), Math.ceil(ph), m.paperTone || "#e6e0d2");
    ctx.save();
    ctx.translate(px + pw / 2, py + ph / 2); ctx.rotate(((m.page?.rot ?? 0.8) * Math.PI) / 180); ctx.translate(-pw / 2, -ph / 2);
    shadowRect(ctx, 0, 0, pw, ph, 50, 0.85);
    ctx.drawImage(PAPER, 0, 0, pw, ph);
    // paper clip
    ctx.strokeStyle = "#9aa0a6"; ctx.lineWidth = 5 * U; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(pw * 0.12, -24 * U); ctx.lineTo(pw * 0.12, 70 * U); ctx.arc(pw * 0.12 + 14 * U, 70 * U, 14 * U, Math.PI, 0, true); ctx.lineTo(pw * 0.12 + 28 * U, -10 * U); ctx.stroke();
    const pad = pad0, fs = fs0;
    let y = ph * 0.1;
    if (m.kicker) { ctx.font = `${fs * 0.62}px ${F.type}`; ctx.fillStyle = "#6b645a"; ctx.textBaseline = "top"; ctx.fillText(m.kicker, pad, y); y += fs * 1.1; }
    if (m.title) { ctx.font = `700 ${fs * 1.15}px ${F.typeB}`; ctx.fillStyle = "#161412"; ctx.textBaseline = "top"; wrap(ctx, m.title, pad, y, pw - pad * 2, fs * 1.35).forEach((ln, i) => ctx.fillText(ln, pad, y + i * fs * 1.35)); y += fs * 1.35 * wrap(ctx, m.title, pad, y, pw - pad * 2, fs * 1.35).length + fs * 0.6;
      ctx.fillStyle = "#161412"; ctx.fillRect(pad, y, pw - pad * 2, 2 * U); y += fs * 0.9; }
    ctx.font = `${fs}px ${F.type}`; ctx.textBaseline = "top";
    const lines = wrap(ctx, m.text || "", pad, y, pw - pad * 2, fs * 1.5);
    const hl = (m.highlight || []).map((h) => ({ ...h }));
    lines.forEach((ln, i) => {
      const ly = y + i * fs * 1.5;
      // highlighter under matching phrase parts on this line
      for (const h of hl) {
        const idx = ln.toLowerCase().indexOf(h.text.toLowerCase().split(" ")[0]);
        const within = (m.text || "").toLowerCase().indexOf(h.text.toLowerCase());
        if (within < 0) continue;
        // find overlap of the phrase with this line
        const lineStart = lineOffset(lines, i, m.text || "");
        const s0 = Math.max(within, lineStart), s1 = Math.min(within + h.text.length, lineStart + ln.length);
        if (s1 <= s0) continue;
        const pre = ln.slice(0, s0 - lineStart), mid = ln.slice(s0 - lineStart, s1 - lineStart);
        const x0 = pad + ctx.measureText(pre).width, w = ctx.measureText(mid).width;
        // sweep: total phrase width revealed over dur, line by line
        const p = easeOut(prog(t, h.at ?? 1, h.dur ?? 0.9));
        const before = phraseWidthBefore(ctx, lines, i, within, m.text || "", lineStart);
        const total = phraseWidthTotal(ctx, lines, within, h.text.length, m.text || "");
        const reveal = clamp((p * total - before) / w);
        if (reveal <= 0) continue;
        ctx.save(); ctx.globalCompositeOperation = "multiply";
        ctx.fillStyle = h.color || "rgba(230,40,45,0.55)";
        ctx.fillRect(x0 - 3 * U, ly - fs * 0.05, (w + 6 * U) * reveal, fs * 1.1);
        ctx.restore();
        void idx;
      }
      ctx.fillStyle = "#1d1b18";
      const n = m.typeOn ? Math.floor(clamp((t - (m.typeAt ?? 0.3)) / (m.typeOn)) * (m.text || "").length) : 1e9;
      const ls = lineOffset(lines, i, m.text || "");
      ctx.fillText(ln.slice(0, Math.max(0, n - ls)), pad, ly);
    });
    if (m.stamp && life(m.stamp, t) > 0) {
      const a = life(m.stamp, t), sc = 1 + 0.6 * (1 - easeOut(prog(t, m.stamp.at, 0.25)));
      ctx.save(); ctx.translate(pw * (m.stamp.x ?? 0.68), ph * (m.stamp.y ?? 0.82)); ctx.rotate(-0.12); ctx.scale(sc, sc);
      ctx.globalAlpha = a * 0.85; ctx.strokeStyle = m.stamp.color || RED; ctx.fillStyle = m.stamp.color || RED; ctx.lineWidth = 5 * U;
      ctx.font = `700 ${fs * 1.3}px ${F.typeB}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      const w = ctx.measureText(m.stamp.text).width + fs; ctx.strokeRect(-w / 2, -fs * 0.95, w, fs * 1.9);
      ctx.fillText(m.stamp.text, 0, fs * 0.05); ctx.restore();
    }
    ctx.restore();
  }
  function wrap(ctx, text, x, y, maxW) {
    const out = []; for (const para of String(text).split("\n")) {
      let cur = ""; for (const w of para.split(" ")) { const tryL = cur ? cur + " " + w : w; if (ctx.measureText(tryL).width > maxW && cur) { out.push(cur); cur = w; } else cur = tryL; }
      out.push(cur);
    } return out;
  }
  function lineOffset(lines, i, text) { // char offset of line i in the original text (spaces/newlines between lines count 1)
    let off = 0; for (let k = 0; k < i; k++) off += lines[k].length + 1; void text; return off;
  }
  function phraseWidthBefore(ctx, lines, i, within, text, lineStart) {
    let w = 0; for (let k = 0; k < i; k++) { const ls = lineOffset(lines, k, text), le = ls + lines[k].length; const s0 = Math.max(within, ls), s1 = Math.min(within + 1e9, le); if (s1 > s0 && s0 < lineStart) w += ctx.measureText(lines[k].slice(s0 - ls, s1 - ls)).width; } return w;
  }
  function phraseWidthTotal(ctx, lines, within, len, text) {
    let w = 0; lines.forEach((ln, k) => { const ls = lineOffset(lines, k, text), le = ls + ln.length; const s0 = Math.max(within, ls), s1 = Math.min(within + len, le); if (s1 > s0) w += ctx.measureText(ln.slice(s0 - ls, s1 - ls)).width; }); return w || 1;
  }

  // ───────────── shot: timeline ─────────────
  function drawTimeline(ctx, t) {
    const m = S, y = (m.y ?? 0.56) * H;
    const x0 = 0.1 * W, x1 = 0.9 * W, a0 = m.from, a1 = m.to;
    const X = (v) => lerp(x0, x1, (v - a0) / (a1 - a0));
    const draw = easeOut(prog(t, 0.1, 0.9));
    ctx.strokeStyle = "rgba(235,235,235,0.85)"; ctx.lineWidth = 3 * U;
    ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(lerp(x0, x1, draw), y); ctx.stroke();
    ctx.font = `${30 * U}px ${F.type}`; ctx.fillStyle = "rgba(225,225,225,0.85)"; ctx.textAlign = "center"; ctx.textBaseline = "top";
    for (let v = a0; v <= a1; v += m.step ?? 1) {
      const x = X(v); if (x > lerp(x0, x1, draw) + 1) break;
      const major = (v - a0) % (m.major ?? 5) === 0;
      ctx.fillRect(x - 1 * U, y - (major ? 14 : 7) * U, 2 * U, (major ? 28 : 14) * U);
      if (major) ctx.fillText(String(v), x, y + 22 * U);
    }
    // marker travelling between values
    const mk = m.marker;
    if (mk) {
      const v = lerp(mk.from, mk.to, easeIO(prog(t, mk.at ?? 0.8, mk.dur ?? 2)));
      const x = X(v);
      ctx.strokeStyle = RED; ctx.lineWidth = 4 * U; ctx.shadowColor = RED; ctx.shadowBlur = 14 * U;
      ctx.beginPath(); ctx.moveTo(X(mk.from), y); ctx.lineTo(x, y); ctx.stroke();
      ctx.fillStyle = RED; ctx.beginPath(); ctx.arc(x, y, 9 * U, 0, Math.PI * 2); ctx.fill(); ctx.shadowBlur = 0;
    }
    for (const e of m.events || []) {
      const a = life(e, t); if (a <= 0) continue;
      const x = X(e.value), up = e.side !== "below";
      ctx.save(); ctx.globalAlpha = a;
      ctx.strokeStyle = "rgba(235,235,235,0.6)"; ctx.lineWidth = 1.5 * U;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + (up ? -100 : 100) * U); ctx.stroke();
      ctx.restore();
      typeTag(ctx, e.text, x, y + (up ? -130 : 130) * U, (e.size ?? 42) * U, a * easeOut(prog(t, e.at ?? 0, 0.3)), ((e.rot ?? (up ? -1.5 : 1.2)) * Math.PI) / 180, e.style || "light");
    }
    ctx.textAlign = "left";
  }

  // ───────────── shot: title / chapter card ─────────────
  function drawTitle(ctx, t) {
    const m = S;
    const flick = 1 - 0.04 * (rnd(Math.floor(t * 24) + 3)() > 0.85 ? 1 : 0);
    ctx.save(); ctx.globalAlpha = flick;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    const cy = (m.y ?? 0.5) * H;
    if (m.kicker) {
      const a = easeOut(prog(t, m.kickerAt ?? 0.2, 0.6));
      ctx.globalAlpha = a * flick; ctx.font = `600 ${(m.kickerSize ?? 30) * U}px ${F.tag}`; ctx.fillStyle = RED;
      ctx.letterSpacing = `${6 * U}px`; const nl = String(m.text).split("\n").length; ctx.fillText(m.kicker.toUpperCase(), W / 2, cy - (nl * (m.size ?? 110) * U * 1.05) / 2 - 40 * U); ctx.letterSpacing = "0px";
    }
    const lines = String(m.text).split("\n"), size = (m.size ?? 110) * U;
    lines.forEach((ln, i) => {
      const a = easeOut(prog(t, (m.at ?? 0.4) + i * 0.25, 0.9));
      ctx.globalAlpha = a * flick;
      ctx.font = `800 ${size}px ${m.font === "type" ? F.typeB : F.head}`; ctx.fillStyle = m.color || "#f2f2ef";
      ctx.letterSpacing = `${lerp(14, 0, a) * U}px`;
      ctx.fillText(ln, W / 2, cy + (i - (lines.length - 1) / 2) * size * 1.05 + (1 - a) * 10 * U);
      ctx.letterSpacing = "0px";
    });
    const ra = easeOut(prog(t, (m.at ?? 0.4) + 0.4, 0.8));
    ctx.globalAlpha = ra; ctx.fillStyle = RED;
    const rw = 220 * U * ra; ctx.fillRect(W / 2 - rw / 2, cy + (lines.length / 2) * size * 1.05 + 28 * U, rw, 4 * U);
    if (m.sub) { ctx.globalAlpha = ra * 0.85; ctx.font = `${(m.subSize ?? 30) * U}px ${F.type}`; ctx.fillStyle = "#cfcfcf"; ctx.fillText(m.sub, W / 2, cy + (lines.length / 2) * size * 1.05 + 80 * U); }
    ctx.restore();
  }

  // ───────────── shot: stat ─────────────
  function drawStat(ctx, t) {
    const m = S, u = easeOut(prog(t, m.at ?? 0.3, m.dur ?? 1.6));
    const v = lerp(m.from ?? 0, m.to, u);
    const txt = (m.prefix || "") + v.toLocaleString("en-US", { maximumFractionDigits: m.decimals ?? 0, minimumFractionDigits: m.decimals ?? 0 }) + (m.suffix || "");
    ctx.save(); ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.font = `800 ${(m.size ?? 260) * U}px ${F.head}`; ctx.fillStyle = m.color || "#f2f2ef";
    ctx.globalAlpha = easeOut(prog(t, 0, 0.5)); ctx.fillText(txt, W / 2, H * 0.46);
    if (m.label) { ctx.font = `600 ${(m.labelSize ?? 40) * U}px ${F.tag}`; ctx.fillStyle = RED; ctx.letterSpacing = `${5 * U}px`; ctx.globalAlpha = easeOut(prog(t, (m.at ?? 0.3) + 0.4, 0.6)); ctx.fillText(m.label.toUpperCase(), W / 2, H * 0.46 + (m.size ?? 260) * U * 0.62); ctx.letterSpacing = "0px"; }
    ctx.restore();
  }

  // ───────────── frame ─────────────
  const DRAW = { map: drawMap, screen: drawScreen, note: drawNote, timeline: drawTimeline, title: drawTitle, stat: drawStat };
  function drawFrame(ctx, t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over";
    const plain = S.type === "title" || S.type === "stat" || S.type === "timeline";
    if (plain) { ctx.fillStyle = S.bg || "#060606"; ctx.fillRect(0, 0, W, H); }
    else ctx.drawImage(wall(), 0, 0);
    ctx.save(); camera(ctx, t);
    (DRAW[S.type] || (() => {}))(ctx, t);
    ctx.restore();
    if (!plain) { // light falloff
      const v = ctx.createRadialGradient(W / 2, H * 0.48, H * 0.3, W / 2, H / 2, H * 0.95);
      v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,0.5)"); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
    }
    sourceNote(ctx, t);
  }

  async function load() {
    try { await Promise.all(["Head", "Body", "Type", "TypeBold", "Tag"].map((f) => document.fonts.load(`40px ${f}`))); await document.fonts.ready; } catch (e) {}
    wall(); rings();
    window.GFX_READY = true;
  }
  window.GFX = { W, H, drawFrame, load };
})();
