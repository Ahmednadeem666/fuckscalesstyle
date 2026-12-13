"""paperkit: paper-cutout explainer scenes in Blender (built on povkit).

    import sys, importlib; sys.path.insert(0, r"<K>/blender")
    import povkit as pk, paperkit as pp; pk = importlib.reload(pk); pp = importlib.reload(pp)

Flat 2D characters (sprites from cast.py) stand in rendered 3D sets as cutout cards. They swap
expressions/poses on given frames, flap their mouths while talking, walk, and turn to face each shot's
camera. Props carry real text that can be struck through and handwritten on, frame by frame.
"""
import bpy, math, os, random
from mathutils import Vector, Euler
import povkit as pk

SPRITE_W, SPRITE_H = 520, 1100
_ACTORS = {}

# ───────────────────────── actors ─────────────────────────

def _sprite_mat(path):
    key = "spr_" + os.path.relpath(path).replace(os.sep, "_")
    m = bpy.data.materials.get(key)
    if m:
        return m
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    tex = n.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    l.new(tex.outputs["Color"], b.inputs["Base Color"])
    l.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.85
    try:  # flat-shaded cartoon read: a little self-light so sprites never go muddy in shade
        l.new(tex.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.18
    except Exception:
        pass
    for k, v in (("blend_method", "HASHED"), ("surface_render_method", "DITHERED")):
        try:
            setattr(m, k, v)
        except Exception:
            pass
    return m


def actor(name, sprite_dir, loc=(0, 0, 0), height=1.9, default="neutral_down_stand_center", flip=False, rot_z=0.0):
    """A cutout character. sprite_dir = cast.py output folder for this character (sprites/<name>).
    height = height of the whole sprite card in metres (1.9 gives a ~1.75 m person). Returns the root empty."""
    files = sorted(f for f in os.listdir(sprite_dir) if f.endswith(".png"))
    if not files:
        raise RuntimeError("no sprites in " + sprite_dir)
    root = pk.empty(name, loc, pk.collection("cast"))
    root.rotation_euler.z = rot_z
    w = height * SPRITE_W / SPRITE_H
    cards = {}
    for f in files:
        key = f[:-4]
        import bmesh
        bm = bmesh.new()
        verts = [bm.verts.new(v) for v in ((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, height), (-w / 2, 0, height))]
        face = bm.faces.new(verts)
        uv = bm.loops.layers.uv.new()
        for lp, co in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = (1 - co[0], co[1]) if flip else co
        o = pk._mesh_obj(f"{name}:{key}", bm, pk.collection("cast"))
        o.data.materials.append(_sprite_mat(os.path.join(sprite_dir, f)))
        o.parent = root
        o.rotation_euler = (0, 0, 0)
        try:
            o.visible_shadow = True
        except Exception:
            pass
        cards[key] = o
    try:
        default = _find(cards, default)
    except KeyError:
        default = next(iter(cards))
    root["pp_cards"] = list(cards)
    root["pp_default"] = default
    _ACTORS[name] = (root, cards)
    show(root, 1, default)
    return root


def _find(cards, sprite):
    if sprite in cards:
        return sprite
    # allow partial keys: "shock" -> first card starting with shock_; "shock_point" -> shock_point_...
    cand = [k for k in cards if k.startswith(sprite + "_") or k == sprite]
    if not cand:
        raise KeyError(f"sprite '{sprite}' not found; have {list(cards)[:12]}...")
    return cand[0]


def show(act, frame, sprite):
    """From `frame` on, the actor shows `sprite` (full or partial name, e.g. 'shock' or 'smug_point')."""
    root, cards = _ACTORS[act.name if hasattr(act, "name") else act]
    key = _find(cards, sprite)
    for k, o in cards.items():
        v = k != key
        o.hide_render = v; o.hide_viewport = v
        o.keyframe_insert("hide_render", frame=frame); o.keyframe_insert("hide_viewport", frame=frame)
    return key


def talk(act, f0, f1, base="neutral", mouth="talk", rate=4, arms="down"):
    """Lip-flap between `base` and `mouth` expressions every `rate` frames (needs both sprites with these arms)."""
    a = f"{base}_{arms}"; b = f"{mouth}_{arms}"
    f, i = f0, 0
    while f < f1:
        show(act, f, b if i % 2 == 0 else a)
        f += rate + (1 if i % 3 == 2 else 0); i += 1
    show(act, f1, a)


def walk(act, f0, f1, to, cycle=6, bob=0.025, expr="neutral", arms="down"):
    """Walk from the current location to `to` (x, y) between f0 and f1, swapping walk1/walk2 sprites."""
    root, cards = _ACTORS[act.name]
    start = Vector(root.location)
    end = Vector((to[0], to[1], start.z))
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0)
        p = start.lerp(end, t)
        p.z = start.z + abs(math.sin((f - f0) / cycle * math.pi)) * bob
        root.location = p
        root.keyframe_insert("location", frame=f)
        if (f - f0) % cycle == 0:
            show(act, f, f"{expr}_{arms}_{'walk1' if ((f - f0) // cycle) % 2 == 0 else 'walk2'}")
    show(act, f1, f"{expr}_{arms}_stand")
    pk._linearize(root)


def pop(act, frame, amount=0.06, dur=6):
    """Little squash-and-stretch hop for emphasis (a reaction, a realisation)."""
    root, _ = _ACTORS[act.name]
    base = root.scale.copy()
    for df, s in ((0, 1.0), (dur // 3, 1 + amount), (dur, 1.0)):
        root.scale = (base.x * (1 - (s - 1) * 0.5), base.y, base.z * s)
        root.keyframe_insert("scale", frame=frame + df)


def face_camera(cam, frame, actors=None):
    """From `frame`, every actor (or the listed ones) turns its card to face `cam`. Call once per shot."""
    s = bpy.context.scene
    s.frame_set(frame)
    cp = cam.matrix_world.translation
    for name, (root, cards) in _ACTORS.items():
        if actors and name not in [a.name if hasattr(a, "name") else a for a in actors]:
            continue
        d = cp - root.matrix_world.translation
        root.rotation_euler.z = math.atan2(-d.x, d.y) + math.pi
        root.keyframe_insert("rotation_euler", index=2, frame=frame)
        _const(root)


def _const(obj):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in pk._fcurves(ad.action):
            if fc.data_path == "rotation_euler":
                for k in fc.keyframe_points:
                    k.interpolation = "CONSTANT"


def shot(cam, frames=None, name=None):
    """Register a shot and turn the cast toward its camera at its first frame."""
    fr = frames or tuple(cam["pk_frames"])
    face_camera(cam, fr[0])
    return fr


def crowd(name, sprite_dirs, area=((-3, 3), (0, 6)), n=12, seed=3, height=1.85):
    """A crowd of cutout people scattered in an area, each a random sprite of a random character folder."""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        d = rnd.choice(sprite_dirs)
        x = rnd.uniform(*area[0]); y = rnd.uniform(*area[1])
        out.append(actor(f"{name}{i}", d, (x, y, 0), height * rnd.uniform(0.9, 1.05), default=rnd.choice(sorted(os.listdir(d)))[:-4]))
    return out

# ───────────────────────── write-on and strike ─────────────────────────

def write_on(name, body, size, loc, rot=(math.pi / 2, 0, 0), color="#f2c51b", f0=1, cps=14, parent=None, font="Marker", extrude=0.0, outline=None):
    """Handwritten text that writes itself on: one character every 1/cps s from frame f0.
    Returns the list of text objects (only the current one is visible at a time)."""
    fps = bpy.context.scene.render.fps
    m = pk.mat(name + "_ink", color, 0.5, emit=color, emit_strength=0.25)
    objs = []
    step = max(1, round(fps / cps))
    n = len(body)
    shown = [i for i in range(1, n + 1) if body[i - 1] != " " or i == n]
    for j, i in enumerate(shown):
        t = pk.text(f"{name}_{i:03d}", body[:i], size, loc, rot, m, align="LEFT", fnt=font, extrude=extrude)
        if parent:
            t.parent = parent
        objs.append(t)
    for j, t in enumerate(objs):
        on = f0 + j * step
        off = f0 + (j + 1) * step if j + 1 < len(objs) else 10 ** 6
        for f, hide in ((1, True), (on, False), (off, True)):
            if f < 1:
                continue
            t.hide_render = hide; t.hide_viewport = hide
            t.keyframe_insert("hide_render", frame=f); t.keyframe_insert("hide_viewport", frame=f)
    return objs


def strike(name, width, loc, f0, dur=8, thick=None, color="#e0262b", rot=(math.pi / 2, 0, 0), angle=-6, parent=None):
    """Fat marker line drawn across something (left to right) from f0 over `dur` frames."""
    thick = thick or width * 0.09
    pivot = pk.empty(name, loc)
    if parent:
        pivot.parent = parent
    pivot.rotation_euler = rot
    bar = pk.box(name + "_bar", (width, thick, 0.004), (width / 2, 0, 0.004), pk.mat(name + "_m", color, 0.45, emit=color, emit_strength=0.2), bevel=thick * 0.45)
    bar.parent = pivot
    arm = pk.empty(name + "_scale")
    arm.parent = pivot
    bar.parent = arm
    arm.rotation_euler.z = math.radians(angle)
    pivot.location = Vector(loc) - Vector((width / 2, 0, 0)) if not parent else Vector(loc) - Vector((width / 2, 0, 0))
    for f, sx in ((max(1, f0 - 1), 0.0001), (f0, 0.0001), (f0 + dur, 1.0)):
        arm.scale = (sx, 1, 1); arm.keyframe_insert("scale", frame=f)
    return pivot


def circle_mark(name, r, loc, f0, dur=10, color="#e0262b", rot=(math.pi / 2, 0, 0), parent=None, segs=40):
    """Hand-drawn circle around something, drawn over `dur` frames (reveals segments in order)."""
    m = pk.mat(name + "_m", color, 0.45, emit=color, emit_strength=0.2)
    root = pk.empty(name, loc)
    if parent:
        root.parent = parent
    root.rotation_euler = rot
    rnd = random.Random(len(name))
    for i in range(segs):
        a0 = 2 * math.pi * i / segs * 1.08 + 0.4
        rr = r * (1 + 0.04 * math.sin(i * 0.7)) * (1.0 + 0.02 * rnd.random())
        x, y = math.cos(a0) * rr * 1.2, math.sin(a0) * rr
        seg = pk.box(f"{name}_{i:02d}", (2 * math.pi * r / segs * 1.25, r * 0.08, 0.003), (x, y, 0.003), m)
        seg.rotation_euler.z = a0 + math.pi / 2
        seg.parent = root
        on = f0 + int(i * dur / segs)
        for f, hide in ((1, True), (on, False)):
            seg.hide_render = hide; seg.hide_viewport = hide
            seg.keyframe_insert("hide_render", frame=f); seg.keyframe_insert("hide_viewport", frame=f)
    return root

# ───────────────────────── props ─────────────────────────

def price_sign(name="sign", header="HONEST PRICE", item="CRISP 2-SLICE TOASTER", price="$80", sku="SKU 40-77", date="10/03",
               loc=(0, 0, 0), rot_z=0.0, w=0.62, h=0.78, frame="#1c3b8f", card="#f3ecd6", stand=True, pole=1.0):
    """Shelf price sign on a pole: blue frame, cream card, header, item, big price, small print.
    Faces -Y. Returns the root; root['pp_price'] = name of the price text, root['pp_card_z'] = card centre height."""
    root = pk.empty(name, loc)
    root.rotation_euler.z = rot_z
    z0 = pole + h / 2 if stand else h / 2
    fr = pk.box(name + "_frame", (w, 0.03, h), (0, 0.016, z0), pk.mat(name + "_fr", frame, 0.4), bevel=0.01)
    cd = pk.box(name + "_card", (w * 0.9, 0.01, h * 0.62), (0, -0.004, z0 - h * 0.06), pk.mat(name + "_cd", card, 0.7))
    ink = pk.mat(name + "_ink", "#141414", 0.6)
    wht = pk.mat(name + "_wht", "#f4f4f0", 0.5)
    hd = pk.text(name + "_hdr", header, h * 0.075, (0, -0.002, z0 + h * 0.38), (math.pi / 2, 0, 0), wht)
    it = pk.text(name + "_item", item, h * 0.05, (0, -0.012, z0 + h * 0.17), (math.pi / 2, 0, 0), ink)
    pr = pk.text(name + "_price", price, h * 0.28, (0, -0.012, z0 - h * 0.04), (math.pi / 2, 0, 0), ink)
    sk = pk.text(name + "_sku", f"{sku}        {date}", h * 0.03, (0, -0.012, z0 - h * 0.31), (math.pi / 2, 0, 0), pk.mat(name + "_grey", "#555555", 0.6), fnt="Mono") if sku else None
    bpy.context.view_layer.update()
    for t, maxw in ((it, w * 0.85), (hd, w * 0.85), (pr, w * 0.85)):
        if t.dimensions.x > maxw:
            t.data.size *= maxw / t.dimensions.x
    parts = [p_ for p_ in (fr, cd, hd, it, pr, sk) if p_]
    if stand:
        parts.append(pk.cylinder(name + "_pole", 0.015, pole, (0, 0.02, pole / 2), (0, 0, 0), pk.M("steel")))
        parts.append(pk.cylinder(name + "_base", 0.12, 0.02, (0, 0.02, 0.01), (0, 0, 0), pk.M("steel")))
    for p in parts:
        p.parent = root
    root["pp_price"] = pr.name
    root["pp_card_z"] = z0
    root["pp_size"] = (w, h)
    return root


def sign_markup(sign, f0, new_price="$40", lines=("BLACK FRIDAY", "50% OFF"), color="#f2c51b", strike_color="#e0262b", cps=12):
    """The classic fake-discount markup on a price_sign: red line through the old price, then the new price and
    lines handwritten in marker. Returns the frame when writing ends."""
    w, h = sign["pp_size"]
    z0 = sign["pp_card_z"]
    fps = bpy.context.scene.render.fps
    strike(sign.name + "_strike", w * 0.7, (0, -0.03, z0 - h * 0.04), f0, dur=7, parent=sign)
    f = f0 + 12
    objs = write_on(sign.name + "_new", new_price, h * 0.22, (-w * 0.38, -0.035, z0 - h * 0.5), parent=sign, color=color, f0=f, cps=cps)
    f += len(new_price) * round(fps / cps) + 4
    for i, ln in enumerate(lines):
        write_on(f"{sign.name}_ln{i}", ln, h * 0.1, (-w * 0.42, -0.035, z0 - h * 0.66 - i * h * 0.12), parent=sign, color=color, f0=f, cps=cps)
        f += len(ln) * round(fps / cps) + 3
    return f


def product(name, color="#d4262b", size=(0.34, 0.24, 0.22), kind="box", label=None, loc=(0, 0, 0), rot_z=0.0):
    """Generic product: kind = box (shoebox/appliance), toaster, can, bottle, headphones-box. Optional front label text."""
    root = pk.empty(name, loc)
    root.rotation_euler.z = rot_z
    c = pk.mat(name + "_c", color, 0.35, coat=0.5)
    sx, sy, sz = size
    parts = []
    if kind == "toaster":
        parts.append(pk.box(name + "_body", (sx, sy, sz), (0, 0, sz / 2), c, bevel=min(sx, sz) * 0.22))
        for i in (-1, 1):
            parts.append(pk.box(f"{name}_slot{i}", (sx * 0.7, sy * 0.12, 0.01), (0, i * sy * 0.18, sz + 0.002), pk.M("black_matte")))
        parts.append(pk.box(name + "_lever", (0.02, 0.05, 0.04), (sx / 2 + 0.01, 0, sz * 0.6), pk.M("chrome"), bevel=0.008))
    elif kind == "can":
        parts.append(pk.cylinder(name + "_body", sx / 2, sz, (0, 0, sz / 2), (0, 0, 0), c))
    elif kind == "bottle":
        parts.append(pk.cylinder(name + "_body", sx / 2, sz * 0.7, (0, 0, sz * 0.35), (0, 0, 0), c))
        parts.append(pk.cylinder(name + "_neck", sx / 5, sz * 0.3, (0, 0, sz * 0.85), (0, 0, 0), c))
    else:
        parts.append(pk.box(name + "_body", (sx, sy, sz), (0, 0, sz / 2), c, bevel=0.006))
        parts.append(pk.box(name + "_band", (sx * 1.002, sy * 1.002, sz * 0.18), (0, 0, sz * 0.72), pk.mat(name + "_band", "#f2f2ee", 0.5)))
    if label:
        t = pk.text(name + "_lbl", label, sz * 0.16, (0, -sy / 2 - 0.003, sz * 0.4), (math.pi / 2, 0, 0), pk.mat(name + "_lb", "#ffffff", 0.5))
        parts.append(t)
    for p in parts:
        p.parent = root
    return root


def display_table(name="display", loc=(0, 0, 0), w=1.6, d=0.9, h=0.75, stock=True, rows=2, cols=4, color="#d4262b", kind="toaster", rot_z=0.0):
    """Wooden display table stacked with products (rows x cols on top, a second layer on half).
    stock=False gives an empty table: place your own pk/pp products on it (top surface at z = h + 0.03). Returns root."""
    root = pk.empty(name, loc)
    root.rotation_euler.z = rot_z
    wood = pk._noise_mix(pk.mat(name + "_wood", "#6b3f22", 0.55), 8, 0.2)
    parts = [pk.box(name + "_top", (w, d, 0.06), (0, 0, h), wood, bevel=0.01),
             pk.box(name + "_base", (w * 0.94, d * 0.9, h - 0.06), (0, 0, (h - 0.06) / 2), wood, bevel=0.01)]
    k = 0
    for layer in (range(2) if stock else []):
        for i in range(cols):
            for j in range(rows if layer == 0 else 1):
                if layer == 1 and i % 2:
                    continue
                x = -w / 2 + w / cols * (i + 0.5); y = -d / 2 + d / rows * (j + 0.5) if layer == 0 else 0
                p = product(f"{name}_p{k}", color, kind=kind, loc=(x, y, h + 0.03 + layer * 0.24), rot_z=random.Random(k).uniform(-0.08, 0.08))
                p.parent = root; k += 1
    for p in parts:
        p.parent = root
    return root


def shelves(name="shelf", loc=(0, 0, 0), length=6.0, height=2.0, depth=0.5, levels=4, rot_z=0.0, seed=1,
            palette=("#d4262b", "#2f6fa8", "#e0a526", "#3e8e5a", "#f2f2ee", "#8e4fb0", "#ef7b2b")):
    """A run of store shelving packed with colourful product boxes, facing -Y. Returns root."""
    rnd = random.Random(seed)
    root = pk.empty(name, loc)
    root.rotation_euler.z = rot_z
    metal = pk.mat(name + "_metal", "#d9dcde", 0.4, 0.6)
    parts = [pk.box(name + "_back", (length, 0.03, height), (0, depth / 2, height / 2), pk.mat(name + "_bk", "#c9ccce", 0.6))]
    for i in range(levels):
        z = 0.12 + i * (height - 0.15) / levels
        parts.append(pk.box(f"{name}_lv{i}", (length, depth, 0.025), (0, 0, z), metal))
        parts.append(pk.box(f"{name}_lip{i}", (length, 0.012, 0.05), (0, -depth / 2, z + 0.01), pk.mat(name + "_lipc", "#2b4fa3", 0.4)))
        x = -length / 2 + 0.05
        while x < length / 2 - 0.15:
            bw = rnd.uniform(0.12, 0.3); bh = rnd.uniform(0.15, (height - 0.15) / levels - 0.06)
            col = rnd.choice(palette)
            mats = bpy.data.materials.get(f"prod_{col}") or pk.mat(f"prod_{col}", col, 0.45)
            for k in range(rnd.randint(1, 3)):
                parts.append(pk.box(f"{name}_b{i}_{len(parts)}", (bw, depth * 0.7, bh), (x + bw / 2, -0.05 + k * 0.02, z + 0.0125 + bh / 2), mats))
            x += bw + rnd.uniform(0.01, 0.05)
    for s_ in (-1, 1):
        parts.append(pk.box(f"{name}_up{s_}", (0.04, depth, height), (s_ * length / 2, 0, height / 2), metal))
    for p in parts:
        p.parent = root
    return root


def store_aisle(length=14, width=6, height=3.6, sign_text="KITCHEN  ·  HOME", section="TOASTERS", seed=2):
    """Inside a big-box store: checker floor, shelving on both sides and at the back, a hanging section sign,
    pendant lamps and a blue wall banner. Origin = middle of the floor; camera space along +Y."""
    c = pk.collection("world")
    pk.interior_light(0.7, "#e9eef5")
    floor = bpy.data.materials.new("checker_floor"); floor.use_nodes = True
    n, l = floor.node_tree.nodes, floor.node_tree.links
    ck = n.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0
    ck.inputs["Color1"].default_value = (*pk.hex_rgb("#a39b8c"), 1); ck.inputs["Color2"].default_value = (*pk.hex_rgb("#6f685d"), 1)
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    l.new(tc.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], ck.inputs["Vector"])
    l.new(ck.outputs["Color"], n["Principled BSDF"].inputs["Base Color"]); n["Principled BSDF"].inputs["Roughness"].default_value = 0.25
    pk.box("floor", (width + 6, length + 6, 0.05), (0, length / 2 - 2, -0.025), floor, coll=c)
    pk.box("ceiling", (width + 6, length + 6, 0.05), (0, length / 2 - 2, height + 0.03), pk.mat("ceil", "#e8e6e0", 0.8), coll=c)
    wall = pk.mat("wall", "#2a4a9a", 0.6)
    pk.box("backwall", (width + 6, 0.1, height), (0, length + 0.5, height / 2), wall, coll=c)
    for sx in (-1, 1):
        pk.box(f"sidewall{sx}", (0.1, length + 6, height), (sx * (width / 2 + 2.5), length / 2 - 2, height / 2), pk.mat("wall2", "#d8d4cc", 0.8), coll=c)
        shelves(f"shelfL{sx}", (sx * (width / 2 + 0.3), length / 2, 0), length=length, rot_z=sx * math.pi / 2, seed=seed + sx)
    shelves("shelfBack", (0, length - 0.1, 0), length=width + 2, height=2.4, seed=seed + 9)
    # big wall banner with the department name
    pk.box("banner", (width + 2, 0.05, 0.9), (0, length + 0.42, height - 0.6), pk.mat("banner", "#1c3b8f", 0.5), coll=c)
    pk.text("banner_t", sign_text, 0.55, (0, length + 0.38, height - 0.62), (math.pi / 2, 0, 0), pk.mat("bannert", "#f0c419", 0.4, emit="#f0c419", emit_strength=0.3), coll=c)
    # hanging section sign
    hs = pk.box("section_sign", (2.2, 0.06, 0.55), (0, length * 0.55, height - 0.75), pk.mat("sect", "#1c3b8f", 0.5), bevel=0.02, coll=c)
    for sx in (-0.9, 0.9):
        pk.cylinder(f"wire{sx}", 0.006, 0.5, (sx, length * 0.55, height - 0.25), (0, 0, 0), pk.M("steel"), coll=c)
    for fy, ry in ((-0.035, 0), (0.035, math.pi)):
        pk.text(f"section_t{ry}", section, 0.3, (0, length * 0.55 + fy, height - 0.76), (math.pi / 2, 0, ry), pk.mat("sectt", "#ffffff", 0.4, emit="#ffffff", emit_strength=0.4), coll=c)
    # pendant lamps
    for i in range(4):
        for sx in (-1.4, 1.4):
            y = 1 + i * length / 4
            pk.cylinder(f"lampw{i}{sx}", 0.005, 0.6, (sx, y, height - 0.3), (0, 0, 0), pk.M("black_plastic"), coll=c)
            sh = pk.cylinder(f"lamp{i}{sx}", 0.28, 0.2, (sx, y, height - 0.68), (0, 0, 0), pk.mat("lampshade", "#2a4a9a", 0.4), coll=c, r2=0.06)
            lt = bpy.data.lights.new(f"pl{i}{sx}", "POINT"); lt.energy = 110; lt.color = (1.0, 0.95, 0.86); lt.shadow_soft_size = 0.2
            lo = pk._link(bpy.data.objects.new(f"pl{i}{sx}", lt), c); lo.location = (sx, y, height - 0.82)
    sun = bpy.data.lights.new("fill", "AREA"); sun.energy = 320; sun.size = 8; sun.color = (0.97, 0.98, 1.0)
    so = pk._link(bpy.data.objects.new("fill", sun), c); so.location = (0, length / 2, height - 0.1)
    return {"length": length, "width": width, "height": height}


def back_office(width=4.0, depth=3.6, height=2.8, chart=True, printer=True, wallpaper=("#e8d9c4", "#d8c3a8")):
    """Small manager's office: striped wallpaper, wainscot, desk with monitor and printer, a chalkboard chart
    going up. Origin = room centre floor; the desk is at the back (+Y) facing -Y."""
    c = pk.collection("world")
    pk.interior_light(1.0, "#f2e8da")
    wp = bpy.data.materials.new("wallpaper"); wp.use_nodes = True
    n, l = wp.node_tree.nodes, wp.node_tree.links
    wv = n.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.inputs["Scale"].default_value = 6
    wv.inputs["Distortion"].default_value = 0
    rp = n.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"
    rp.color_ramp.elements[0].color = (*pk.hex_rgb(wallpaper[0]), 1); rp.color_ramp.elements[1].position = 0.5; rp.color_ramp.elements[1].color = (*pk.hex_rgb(wallpaper[1]), 1)
    tc = n.new("ShaderNodeTexCoord"); l.new(tc.outputs["Object"], wv.inputs["Vector"])
    l.new(wv.outputs["Fac"], rp.inputs["Fac"]); l.new(rp.outputs["Color"], n["Principled BSDF"].inputs["Base Color"])
    wood = pk._noise_mix(pk.mat("officewood", "#7a4a2c", 0.5), 6, 0.2)
    pk.box("ofloor", (width, depth, 0.05), (0, 0, -0.025), pk._noise_mix(pk.mat("carpet", "#6e6a8a", 0.95), 30, 0.15), coll=c)
    pk.box("oback", (width, 0.08, height), (0, depth / 2, height / 2), wp, coll=c)
    for sx in (-1, 1):
        pk.box(f"oside{sx}", (0.08, depth, height), (sx * width / 2, 0, height / 2), wp, coll=c)
        pk.box(f"owain{sx}", (0.09, depth, 0.9), (sx * width / 2, 0, 0.45), wood, coll=c)
    pk.box("owainb", (width, 0.09, 0.9), (0, depth / 2, 0.45), wood, coll=c)
    desk = pk.box("desk", (1.6, 0.75, 0.06), (0, depth / 2 - 0.75, 0.76), wood, bevel=0.01, coll=c)
    pk.box("desk_front", (1.6, 0.04, 0.72), (0, depth / 2 - 1.1, 0.38), pk.mat("deskfront", "#5c5590", 0.6), coll=c)
    pk.box("monitor", (0.6, 0.04, 0.38), (-0.35, depth / 2 - 0.55, 1.08), pk.M("black_plastic"), bevel=0.01, coll=c)
    pk.box("monstand", (0.06, 0.06, 0.18), (-0.35, depth / 2 - 0.52, 0.86), pk.M("black_plastic"), coll=c)
    if printer:
        pk.box("printer", (0.5, 0.4, 0.22), (0.38, depth / 2 - 0.75, 0.9), pk.mat("printer", "#4a5866", 0.45), bevel=0.03, coll=c)
        pk.box("printer_slot", (0.36, 0.02, 0.02), (0.38, depth / 2 - 0.96, 0.95), pk.M("black_matte"), coll=c)
    if chart:
        board = pk.box("chalkboard", (1.3, 0.04, 0.85), (0, depth / 2 - 0.05, 1.85), pk.mat("chalk", "#244a36", 0.9), coll=c)
        pk.box("chalk_frame", (1.38, 0.03, 0.93), (0, depth / 2 - 0.035, 1.85), wood, coll=c)
        cm = pk.mat("chalkline", "#f2f2ea", 0.8, emit="#f2f2ea", emit_strength=0.4)
        pts = [(-0.5, 1.55), (-0.2, 1.62), (0.05, 1.6), (0.3, 1.9), (0.52, 2.18)]
        for i in range(len(pts) - 1):
            (x0, z0), (x1, z1) = pts[i], pts[i + 1]
            seg = pk.box(f"chart{i}", (math.hypot(x1 - x0, z1 - z0) + 0.02, 0.01, 0.018), ((x0 + x1) / 2, depth / 2 - 0.08, (z0 + z1) / 2), cm, coll=c)
            seg.rotation_euler.y = -math.atan2(z1 - z0, x1 - x0)
        pk.text("chart_t", "Q4 GOALS", 0.07, (-0.38, depth / 2 - 0.08, 2.18), (math.pi / 2, 0, 0), cm, coll=c)
    lamp = bpy.data.lights.new("officelamp", "AREA"); lamp.energy = 260; lamp.size = 1.5; lamp.color = (1.0, 0.92, 0.8)
    lo = pk._link(bpy.data.objects.new("officelamp", lamp), c); lo.location = (0, -0.3, height - 0.1)
    return {"width": width, "depth": depth, "height": height, "desk_y": depth / 2 - 0.75}


def back_room(width=6, depth=8, height=3.2, boxes=300, box_color="#c49a63", label="HEADPHONES", seed=5, center=True):
    """Stockroom: concrete floor, metal racking stacked to the ceiling with cardboard boxes, a door frame at the front (-Y)."""
    c = pk.collection("world")
    pk.interior_light(0.8, "#e6e2d8")
    rnd = random.Random(seed)
    pk.box("rfloor", (width, depth, 0.05), (0, depth / 2, -0.025), pk.M("concrete"), coll=c)
    pk.box("rback", (width, 0.1, height), (0, depth, height / 2), pk.mat("rwall", "#bdb6a8", 0.85), coll=c)
    for sx in (-1, 1):
        pk.box(f"rside{sx}", (0.1, depth, height), (sx * width / 2, depth / 2, height / 2), pk.mat("rwall", "#bdb6a8", 0.85), coll=c)
    card = pk._noise_mix(pk.mat("cardboard", box_color, 0.85), 20, 0.18)
    tape = pk.mat("tape", "#d8c49a", 0.4)
    n = 0
    for sx in (-1, 1):
        for row in range(int(depth / 0.55)):
            for lv in range(5):
                if n >= boxes:
                    break
                y = 0.8 + row * 0.55; z = lv * 0.52 + 0.26; x = sx * (width / 2 - 0.45)
                b = pk.box(f"cb{n}", (0.7, 0.5, 0.48), (x + rnd.uniform(-0.03, 0.03), y, z), card, bevel=0.01, coll=c)
                b.rotation_euler.z = rnd.uniform(-0.04, 0.04)
                pk.box(f"cbt{n}", (0.71, 0.06, 0.481), (x, y, z), tape, coll=c)
                n += 1
    for row in (range(3) if center else []):  # pallet stacks down the middle
        for lv in range(4):
            for k in (-0.4, 0.4):
                if n >= boxes:
                    break
                y = depth * 0.5 + row * 0.6; z = lv * 0.5 + 0.25 + 0.15
                pk.box(f"cb{n}", (0.7, 0.5, 0.48), (k, y, z), card, bevel=0.01, coll=c); n += 1
        pk.box(f"pallet{row}", (1.6, 0.55, 0.14), (0, depth * 0.5 + row * 0.6, 0.07), pk.mat("pallet", "#a2794d", 0.8), coll=c)
    if label:
        pk.text("stock_label", label, 0.08, (-(width / 2 - 0.45), 0.8 - 0.26, 0.5), (math.pi / 2, 0, 0), pk.M("black_matte"), coll=c)
    for i in range(3):
        lt = bpy.data.lights.new(f"rl{i}", "AREA"); lt.energy = 220; lt.size = 1.2
        lo = pk._link(bpy.data.objects.new(f"rl{i}", lt), c); lo.location = (0, 1.5 + i * 2.5, height - 0.05)
    fw = pk.mat("rfront", "#a9a296", 0.85)
    for sx in (-1, 1):  # front wall with a doorway in the middle
        pk.box(f"rfront{sx}", (width / 2 - 0.67, 0.12, height), (sx * (width / 4 + 0.335), 0, height / 2), fw, coll=c)
    pk.box("rlintel", (1.4, 0.12, height - 2.42), (0, 0, 2.42 + (height - 2.42) / 2), fw, coll=c)
    pk.box("door_l", (0.15, 0.2, 2.3), (-0.6, 0, 1.15), pk.mat("doorframe", "#5a5f66", 0.5), coll=c)
    pk.box("door_r", (0.15, 0.2, 2.3), (0.6, 0, 1.15), pk.mat("doorframe", "#5a5f66", 0.5), coll=c)
    pk.box("door_top", (1.35, 0.2, 0.15), (0, 0, 2.35), pk.mat("doorframe", "#5a5f66", 0.5), coll=c)
    return {"width": width, "depth": depth, "boxes": n}


def calendar(name="calendar", month="OCTOBER", days=31, start_weekday=3, loc=(0, 0, 1.5), rot_z=0.0, w=0.8, h=0.9,
             cross_from=1, cross_to=0, f0=1, per_day=2, note=None, note_color="#2f6fd6"):
    """Wall calendar. Days cross_from..cross_to get a marker X one after another from frame f0 (per_day frames each).
    note = handwritten line under the month (e.g. '$80 UP'). Faces -Y. Returns root."""
    root = pk.empty(name, loc)
    root.rotation_euler.z = rot_z
    paper = pk.box(name + "_paper", (w, 0.01, h), (0, 0, 0), pk.mat(name + "_pp", "#f2ead6", 0.8))
    paper.parent = root
    ink = pk.mat(name + "_ink", "#151515", 0.6)
    t = pk.text(name + "_m", month, h * 0.09, (0, -0.007, h * 0.4), (math.pi / 2, 0, 0), ink); t.parent = root
    cw, chh = w * 0.9 / 7, h * 0.66 / 6
    x0, z0 = -w * 0.45 + cw / 2, h * 0.22
    for i, d in enumerate("SMTWTFS"):
        tt = pk.text(f"{name}_wd{i}", d, h * 0.035, (x0 + i * cw, -0.007, z0 + chh * 0.45), (math.pi / 2, 0, 0), ink); tt.parent = root
    xm = pk.mat(name + "_x", "#111111", 0.5)
    k = 0
    for dday in range(1, days + 1):
        idx = start_weekday + dday - 1
        col, row = idx % 7, idx // 7
        cx_, cz_ = x0 + col * cw, z0 - row * chh
        num = pk.text(f"{name}_d{dday}", str(dday), h * 0.03, (cx_ + cw * 0.3, -0.007, cz_ + chh * 0.3), (math.pi / 2, 0, 0), ink, align="RIGHT"); num.parent = root
        if cross_from <= dday <= cross_to:
            on = f0 + k * per_day; k += 1
            for a in (1, -1):
                bar = pk.box(f"{name}_x{dday}{a}", (cw * 0.95, 0.004, chh * 0.12), (cx_, -0.009, cz_ - chh * 0.08), xm)
                bar.rotation_euler.y = a * math.atan2(chh * 0.8, cw * 0.9)
                bar.parent = root
                for f, hide in ((1, True), (on, False)):
                    bar.hide_render = hide; bar.hide_viewport = hide
                    bar.keyframe_insert("hide_render", frame=f); bar.keyframe_insert("hide_viewport", frame=f)
    if note:
        nt = pk.text(name + "_note", note, h * 0.06, (0, -0.008, h * 0.3), (math.pi / 2, 0, 0), pk.mat(name + "_nc", note_color, 0.5), fnt="Marker"); nt.parent = root
    return root


def led_board(name="ledboard", lines=("5:59 AM", "28°F"), loc=(0, 0, 3), rot_z=0.0, w=1.4, h=0.8, color="#ffb51e", switch=None):
    """Outdoor LED message board. switch = [(frame, ("6:00 AM", "28°F")), ...] swaps the text on those frames."""
    root = pk.empty(name, loc)
    root.rotation_euler.z = rot_z
    pk.box(name + "_case", (w, 0.12, h), (0, 0.06, 0), pk.M("black_plastic"), bevel=0.02).parent = root
    em = pk.mat(name + "_em", color, 0.3, emit=color, emit_strength=6)
    versions = [(1, lines)] + list(switch or [])
    for vi, (fr, txt) in enumerate(versions):
        objs = []
        for i, ln in enumerate(txt):
            t = pk.text(f"{name}_v{vi}_{i}", ln, h * 0.28, (0, -0.002, h * 0.18 - i * h * 0.38), (math.pi / 2, 0, 0), em, fnt="Mono")
            t.parent = root; objs.append(t)
        end = versions[vi + 1][0] if vi + 1 < len(versions) else 10 ** 6
        for o in objs:
            for f, hide in ((1, True), (fr, False), (end, True)):
                o.hide_render = hide; o.hide_viewport = hide
                o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    return root


def storefront(name="HONEST PRICE", sub="HOME & KITCHEN", banner="BLACK FRIDAY", banner_sub="DOORBUSTERS · TODAY ONLY", dawn=True, width=14):
    """Big-box store exterior at dawn: brick base, glass front, a big lit sign, a banner, parking lot. Front faces -Y at y=0."""
    c = pk.collection("world")
    if dawn:
        pk.sky(sun_elevation=4, sun_rotation=20, strength=0.55, clouds=0.4, zenith="#2b3a78", horizon="#e9b48a")
    else:
        pk.sky()
    pk.box("lot", (60, 40, 0.1), (0, -18, -0.05), pk.M("asphalt"), coll=c)
    for i in range(-6, 7):
        pk.box(f"bay{i}", (0.12, 5, 0.01), (i * 3, -12, 0.005), pk.M("paint_white"), coll=c)
    pk.box("walk", (width + 4, 4, 0.18), (0, -2, 0.09), pk.M("concrete"), coll=c)
    brick = pk._noise_mix(pk.mat("brick", "#8a4b38", 0.85), 25, 0.25)
    pk.box("facade", (width, 1.0, 7.5), (0, 0.5, 3.75), pk.mat("facade_top", "#2a3550", 0.6), coll=c)
    pk.box("brickbase", (width + 0.1, 1.05, 1.0), (0, 0.48, 0.5), brick, coll=c)
    glass = pk.mat("storeglass", "#9fc4dd", 0.05, emit="#f6e7c4", emit_strength=1.2)
    for i in range(-2, 3):
        pk.box(f"glass{i}", (2.3, 0.05, 2.6), (i * 2.6, -0.02, 2.3), glass, coll=c)
        pk.box(f"mull{i}", (0.12, 0.08, 2.7), (i * 2.6 + 1.3, -0.04, 2.3), pk.M("steel"), coll=c)
    sign_bg = pk.box("bigsign", (8, 0.2, 1.6), (0, -0.1, 5.6), pk.mat("bigsign", "#1c3b8f", 0.5), bevel=0.05, coll=c)
    pk.text("bigsign_t", name, 1.0, (0, -0.22, 5.75), (math.pi / 2, 0, 0), pk.mat("bigsignt", "#ffffff", 0.3, emit="#ffffff", emit_strength=3), coll=c)
    pk.text("bigsign_s", sub, 0.35, (0, -0.22, 5.05), (math.pi / 2, 0, 0), pk.mat("bigsigns", "#f0c419", 0.3, emit="#f0c419", emit_strength=2), coll=c)
    if banner:
        pk.box("bnr", (4.2, 0.03, 0.9), (0, -0.07, 4.0), pk.M("black_matte"), coll=c)
        pk.text("bnr_t", banner, 0.42, (0, -0.09, 4.12), (math.pi / 2, 0, 0), pk.mat("bnrt", "#f0c419", 0.3, emit="#f0c419", emit_strength=1.5), coll=c)
        pk.text("bnr_s", banner_sub, 0.15, (0, -0.09, 3.75), (math.pi / 2, 0, 0), pk.mat("bnrs", "#ffffff", 0.3, emit="#ffffff", emit_strength=1.2), coll=c)
    for i in (-1, 1):
        lt = bpy.data.lights.new(f"entry{i}", "AREA"); lt.energy = 400; lt.size = 3; lt.color = (1, 0.9, 0.75)
        lo = pk._link(bpy.data.objects.new(f"entry{i}", lt), c); lo.location = (i * 3, -2.5, 3.6)
        lo.rotation_euler = (math.radians(30), 0, 0)
    return {"width": width}
