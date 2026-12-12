"""povkit: build 3D POV story shots in Blender from Python.

Load it inside Blender (through the Blender MCP's run_python, or blender -b -P):

    import sys; sys.path.insert(0, "<skill>/blender"); import povkit as pk; pk = __import__("importlib").reload(pk)

Everything is built procedurally from primitives, so a scene needs no downloads.
Characters from a GLB (Meshy, Mixamo, Sketchfab...) come in with pk.character().

World axes: +Y is "forward" along roads and corridors, +Z up, metres. Frames start at 1.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "assets", "fonts")
_R = random.Random(7)
_STATE = {"tracks": {}, "shots": {}}

# ───────────────────────── basics ─────────────────────────

def new_scene(fps=24, frame=(1080, 1920), seed=7):
    """Empty the file and set 9:16 output, fps, AgX colour."""
    global _R
    _R = random.Random(seed)
    _STATE["tracks"].clear(); _STATE["shots"].clear(); _MATS.clear()
    s = bpy.context.scene
    # wipe data directly (read_factory_settings would also reset prefs and kill the MCP add-on)
    for o in list(s.collection.objects):
        s.collection.objects.unlink(o)
    for c in list(s.collection.children):
        s.collection.children.unlink(c)
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.curves,
                 bpy.data.actions, bpy.data.worlds, bpy.data.textures, bpy.data.node_groups, bpy.data.collections,
                 bpy.data.armatures, bpy.data.fonts):
        for x in list(coll):
            try:
                coll.remove(x)
            except Exception:
                pass
    for im in list(bpy.data.images):
        if im.type not in ("RENDER_RESULT", "COMPOSITING"):
            bpy.data.images.remove(im)
    s.render.fps = fps
    s.render.resolution_x, s.render.resolution_y = frame
    s.render.resolution_percentage = 100
    s.frame_start = 1
    try:
        s.view_settings.view_transform = "AgX"
        s.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    s.unit_settings.system = "METRIC"
    return s


def _link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def _mesh_obj(name, bm, coll=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return _link(bpy.data.objects.new(name, me), coll)


def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.0, coll=None, rot=(0, 0, 0), segments=3):
    """Box of size (x, y, z) centred at loc. bevel rounds the edges."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    o = _mesh_obj(name, bm, coll)
    o.location = loc; o.rotation_euler = rot
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL"); m.width = bevel; m.segments = segments
        m.limit_method = "ANGLE"
        for p in o.data.polygons:
            p.use_smooth = True
        try:
            o.data.set_sharp_from_angle(angle=math.radians(40))
        except Exception:
            pass
    if mat:
        o.data.materials.append(mat)
    return o


def cylinder(name, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, verts=32, coll=None, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    o = _mesh_obj(name, bm, coll, smooth=True)
    o.location = loc; o.rotation_euler = rot
    if mat:
        o.data.materials.append(mat)
    return o


def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, coll=None, seg=32):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    o = _mesh_obj(name, bm, coll, smooth=True)
    o.location = loc; o.scale = scale
    if mat:
        o.data.materials.append(mat)
    return o


def torus(name, R, r, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, coll=None):
    bm = bmesh.new()
    segs, rings = 48, 16
    verts = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ring = []
        for j in range(rings):
            b = 2 * math.pi * j / rings
            ring.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        verts.append(ring)
    for i in range(segs):
        for j in range(rings):
            bm.faces.new((verts[i][j], verts[(i + 1) % segs][j], verts[(i + 1) % segs][(j + 1) % rings], verts[i][(j + 1) % rings]))
    o = _mesh_obj(name, bm, coll, smooth=True)
    o.location = loc; o.rotation_euler = rot
    if mat:
        o.data.materials.append(mat)
    return o


def parent(child, par, keep=True):
    mw = child.matrix_world.copy()
    child.parent = par
    if keep:
        child.matrix_parent_inverse = par.matrix_world.inverted()
        child.matrix_world = mw
    return child


def empty(name, loc=(0, 0, 0), coll=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc; e.empty_display_size = 0.3
    return _link(e, coll)

# ───────────────────────── materials ─────────────────────────

def _nodes(mat):
    mat.use_nodes = True
    return mat.node_tree.nodes, mat.node_tree.links


def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, coat=0.0, emit=None, emit_strength=0.0, alpha=1.0, transmission=0.0):
    """Principled material. color is linear RGB 0-1 (or a hex string like '#c81e1e')."""
    if isinstance(color, str):
        color = hex_rgb(color)
    m = bpy.data.materials.new(name)
    n, _ = _nodes(m)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color[:3], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if emit is not None:
        if isinstance(emit, str):
            emit = hex_rgb(emit)
        b.inputs["Emission Color"].default_value = (*emit[:3], 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    m.diffuse_color = (*color[:3], 1)
    return m


def hex_rgb(h):
    """'#rrggbb' (sRGB) to linear RGB."""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def _noise_mix(m, scale=8.0, amount=0.25, rough_amount=0.2, detail=6.0):
    """Add grime: noise multiplies base colour and roughness."""
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    base = tuple(b.inputs["Base Color"].default_value)
    r0 = b.inputs["Roughness"].default_value
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = n.new("ShaderNodeMapRange")
    ramp.inputs["To Min"].default_value = 1 - amount; ramp.inputs["To Max"].default_value = 1 + amount * 0.4
    l.new(nz.outputs["Fac"], ramp.inputs["Value"])
    mul = n.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1
    mul.inputs["A"].default_value = base
    l.new(ramp.outputs["Result"], mul.inputs["B"])
    l.new(mul.outputs["Result"], b.inputs["Base Color"])
    rr = n.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = max(0, r0 - rough_amount); rr.inputs["To Max"].default_value = min(1, r0 + rough_amount)
    l.new(nz.outputs["Fac"], rr.inputs["Value"])
    l.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m


_MATS = {}


def M(key):
    """Shared stock materials by name."""
    m0 = _MATS.get(key)
    if m0 is not None:
        try:
            if bpy.data.materials.get(m0.name) == m0:
                return m0
        except ReferenceError:
            pass
    lib = {
        "asphalt": lambda: _noise_mix(mat("asphalt", "#4a4b4e", 0.78), 2.0, 0.3, 0.15),
        "asphalt_dark": lambda: _noise_mix(mat("asphalt_dark", "#2a2b2d", 0.75), 3.0, 0.2, 0.1),
        "paint_white": lambda: mat("paint_white", "#e8e8e2", 0.55),
        "paint_yellow": lambda: mat("paint_yellow", "#e0b020", 0.5),
        "concrete": lambda: _noise_mix(mat("concrete", "#a9a7a0", 0.85), 6, 0.18),
        "grass": lambda: _noise_mix(mat("grass", "#5d6b2f", 0.95), 0.6, 0.35, 0.05, 4),
        "dirt": lambda: _noise_mix(mat("dirt", "#6b5a43", 0.95), 2, 0.3),
        "steel": lambda: mat("steel", "#b9bcc0", 0.3, 1.0),
        "chrome": lambda: mat("chrome", "#e6e8ea", 0.08, 1.0),
        "black_plastic": lambda: mat("black_plastic", "#141416", 0.45),
        "black_matte": lambda: mat("black_matte", "#0c0c0d", 0.8),
        "rubber": lambda: mat("rubber", "#121212", 0.75),
        "glass": lambda: mat("glass", "#0b1014", 0.04, 0.0, 0.0),
        "glass_tint": lambda: mat("glass_tint", "#20262c", 0.03, 0.6),
        "headlight": lambda: mat("headlight", "#ffffff", 0.1, emit="#fff6e0", emit_strength=8.0),
        "taillight": lambda: mat("taillight", "#550000", 0.2, emit="#ff1a10", emit_strength=4.0),
        "bark": lambda: _noise_mix(mat("bark", "#3b3029", 0.9), 12, 0.35),
        "leaves": lambda: _noise_mix(mat("leaves", "#4d6a2a", 0.8), 3, 0.35),
        "building": lambda: _noise_mix(mat("building", "#8d6a58", 0.8), 1.5, 0.25),
        "screen_off": lambda: mat("screen_off", "#050607", 0.15),
        "skin": lambda: mat("skin", "#c99478", 0.55),
        "denim": lambda: _noise_mix(mat("denim", "#3c5475", 0.85), 40, 0.2),
        "shoe_yellow": lambda: mat("shoe_yellow", "#e2b318", 0.5),
        "tile": lambda: _noise_mix(mat("tile", "#c4c9cc", 0.25), 2, 0.08, 0.05),
        "wall_blue": lambda: mat("wall_blue", "#6f8798", 0.7),
        "wall_white": lambda: mat("wall_white", "#d7dadb", 0.75),
        "ceiling_light": lambda: mat("ceiling_light", "#ffffff", 0.3, emit="#f2f6ff", emit_strength=6.0),
    }
    _MATS[key] = lib[key]()
    return _MATS[key]

# ───────────────────────── sky and light ─────────────────────────

def sky(sun_elevation=35, sun_rotation=200, strength=1.0, clouds=0.55, zenith="#2a5fb8", horizon="#cfe1f0", cloud_scale=1.0):
    """Art-directed day sky: blue gradient + puffy clouds + matching sun lamp. Angles in degrees.
    sun_elevation 6-12 = golden hour, 30-60 = midday. sun_rotation = compass direction the sun sits in
    (0 = +X, 90 = +Y ahead along the road, 270 = behind). clouds 0-1 = cover."""
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    n, l = _nodes(w)
    n.clear()
    out = n.new("ShaderNodeOutputWorld")
    bg = n.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 0.9 * strength
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sep.inputs["Vector"])
    # Generated coords on the world: z goes -1..1 from nadir to zenith
    grad = n.new("ShaderNodeValToRGB")
    e0, e1 = grad.color_ramp.elements
    e0.position = 0.5; e0.color = (*hex_rgb(horizon), 1)
    e1.position = 0.78; e1.color = (*hex_rgb(zenith), 1)
    zr = n.new("ShaderNodeMapRange"); zr.inputs["From Min"].default_value = -1; zr.inputs["From Max"].default_value = 1
    l.new(sep.outputs["Z"], zr.inputs["Value"]); l.new(zr.outputs["Result"], grad.inputs["Fac"])
    col = grad.outputs["Color"]
    if clouds > 0:
        # project the dome onto a flat cloud layer: xy / z
        div = n.new("ShaderNodeVectorMath"); div.operation = "DIVIDE"
        l.new(tc.outputs["Generated"], div.inputs[0])
        zc = n.new("ShaderNodeCombineXYZ")
        zmax = n.new("ShaderNodeMath"); zmax.operation = "MAXIMUM"; zmax.inputs[1].default_value = 0.06
        l.new(sep.outputs["Z"], zmax.inputs[0])
        for k in ("X", "Y", "Z"):
            l.new(zmax.outputs[0], zc.inputs[k])
        l.new(zc.outputs[0], div.inputs[1])
        nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6 * cloud_scale
        nz.inputs["Detail"].default_value = 10; nz.inputs["Roughness"].default_value = 0.58
        l.new(div.outputs[0], nz.inputs["Vector"])
        cr = n.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.62 - clouds * 0.18; cr.color_ramp.elements[1].position = 0.7 - clouds * 0.12
        l.new(nz.outputs["Fac"], cr.inputs["Fac"])
        # shade cloud bottoms slightly grey with a second, offset noise
        nz2 = n.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 3.2 * cloud_scale; nz2.inputs["Detail"].default_value = 6
        l.new(div.outputs[0], nz2.inputs["Vector"])
        shade = n.new("ShaderNodeMix"); shade.data_type = "RGBA"
        shade.inputs["A"].default_value = (0.62, 0.66, 0.72, 1); shade.inputs["B"].default_value = (1.35, 1.35, 1.38, 1)
        l.new(nz2.outputs["Fac"], shade.inputs["Factor"])
        fade = n.new("ShaderNodeMapRange"); fade.inputs["From Min"].default_value = 0.0; fade.inputs["From Max"].default_value = 0.25
        l.new(sep.outputs["Z"], fade.inputs["Value"])
        m = n.new("ShaderNodeMath"); m.operation = "MULTIPLY"
        l.new(cr.outputs["Color"], m.inputs[0]); l.new(fade.outputs["Result"], m.inputs[1])
        mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"
        l.new(m.outputs[0], mix.inputs["Factor"]); l.new(col, mix.inputs["A"]); l.new(shade.outputs["Result"], mix.inputs["B"])
        col = mix.outputs["Result"]
    l.new(col, bg.inputs["Color"]); l.new(bg.outputs[0], out.inputs[0])
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 5.0 * strength; sun.angle = math.radians(1.5)
    warm = max(0, 1 - sun_elevation / 30)
    sun.color = (1.0, 0.96 - 0.14 * warm, 0.9 - 0.32 * warm)
    so = _link(bpy.data.objects.new("sun", sun))
    d = Vector((math.cos(math.radians(sun_elevation)) * math.cos(math.radians(sun_rotation)),
                math.cos(math.radians(sun_elevation)) * math.sin(math.radians(sun_rotation)),
                math.sin(math.radians(sun_elevation))))
    so.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return so


def interior_light(strength=1.0, color="#dfe8f2"):
    """Dim neutral world for interiors (the ceiling panels do the rest)."""
    w = bpy.data.worlds.new("interior"); bpy.context.scene.world = w
    n, l = _nodes(w)
    n["Background"].inputs["Color"].default_value = (*hex_rgb(color), 1)
    n["Background"].inputs["Strength"].default_value = 0.25 * strength
    return w

# ───────────────────────── text and labels ─────────────────────────

def font(name="ExtraBold"):
    files = {"ExtraBold": "Montserrat-ExtraBold.ttf", "Bold": "Montserrat-Bold.ttf", "Mono": "CourierPrime-Bold.ttf"}
    p = os.path.normpath(os.path.join(FONT_DIR, files.get(name, name)))
    key = "pk_" + name
    if key in bpy.data.fonts:
        return bpy.data.fonts[key]
    if not os.path.exists(p):
        return None  # Blender's default font
    f = bpy.data.fonts.load(p)
    f.name = key
    return f


def text(name, body, size=0.1, loc=(0, 0, 0), rot=(0, 0, 0), material=None, align="CENTER", fnt="ExtraBold", extrude=0.0, coll=None):
    """Real text geometry: always sharp, never garbled. Faces -Y (towards a camera behind it) unless rotated."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body; cu.size = size
    if font(fnt):
        cu.font = font(fnt)
    cu.align_x = align; cu.align_y = "CENTER"; cu.extrude = extrude
    o = _link(bpy.data.objects.new(name, cu), coll)
    o.location = loc; o.rotation_euler = rot
    if material:
        cu.materials.append(material)
    return o


def label(name, lines, w=0.4, h=0.3, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), paper="#f4f2ec", ink="#c0161c", border=True, coll=None):
    """Printed sticker: a paper card + lines of text. lines = [(text, rel_size)] or strings.
    Default rotation stands it up facing -Y. Returns the card (text is parented to it)."""
    card = box(name, (w, h, 0.002), loc, mat(name + "_paper", paper, 0.6), coll=coll, rot=rot)
    inkm = mat(name + "_ink", ink, 0.5)
    rows = [(l, 1.0) if isinstance(l, str) else l for l in lines]
    total = sum(s for _, s in rows)
    usable = h * (0.78 if border else 0.88)
    unit = usable / (total * 1.18)
    y = usable / 2
    for i, (t, s) in enumerate(rows):
        sz = unit * s
        y -= sz * 0.59
        to = text(f"{name}_t{i}", t, sz, (0, y, 0.0015), (0, 0, 0), inkm, coll=coll)
        # shrink to fit width
        bpy.context.view_layer.update()
        if to.dimensions.x > w * 0.9:
            to.data.size *= (w * 0.9) / to.dimensions.x
        to.parent = card
        y -= sz * 0.59 + unit * 0.18
    if border:
        bw = 0.006 * max(w, h) / 0.4
        for i, (bx, by, sx, sy) in enumerate(((0, h / 2 - bw * 2, w - bw * 4, bw), (0, -h / 2 + bw * 2, w - bw * 4, bw),
                                                (w / 2 - bw * 2, 0, bw, h - bw * 4), (-w / 2 + bw * 2, 0, bw, h - bw * 4))):
            b = box(f"{name}_b{i}", (sx, sy, 0.001), (bx, by, 0.0016), inkm, coll=coll)
            b.parent = card
    return card

# ───────────────────────── props ─────────────────────────

def cooler_box(name="cooler", lines=(("HUMAN ORGAN", 1.25), ("FOR", 0.6), ("TRANSPLANT", 1.15), ("HANDLE WITH EXTREME", 0.55), ("CARE AND KEEP COOL", 0.55), ("DO NOT FREEZE", 0.9)),
               lid="#1f2c8c", body="#f1f1ee", size=(0.42, 0.34, 0.36), coll=None):
    """Medical cooler with lid and labels on the back (-Y) and front (+Y). Returns the root empty."""
    root = empty(name, coll=coll)
    sx, sy, sz = size
    b = box(name + "_body", (sx, sy, sz * 0.78), (0, 0, sz * 0.39), mat(name + "_white", body, 0.35), bevel=0.02, coll=coll)
    li = box(name + "_lid", (sx * 1.04, sy * 1.04, sz * 0.24), (0, 0, sz * 0.86), mat(name + "_lid", lid, 0.3, coat=0.4), bevel=0.03, coll=coll)
    h = box(name + "_handle", (sx * 0.5, 0.04, 0.03), (0, 0, sz * 1.0), M("black_plastic"), bevel=0.012, coll=coll)
    for o in (b, li, h):
        o.parent = root
    for side, ry, yy in (("back", 0, -sy / 2 - 0.004), ("front", math.pi, sy / 2 + 0.004)):
        lb = label(f"{name}_label_{side}", list(lines), sx * 0.86, sz * 0.66, (0, yy, sz * 0.38), (math.pi / 2, 0, ry), coll=coll)
        lb.parent = root
    return root


def phone(name="phone", screen="map", dest="Hospital", eta="12 min", coll=None):
    """Phone in portrait with a navigation screen drawn in geometry. Faces -Y. Returns the body."""
    body = box(name, (0.075, 0.009, 0.155), (0, 0, 0), M("black_plastic"), bevel=0.008, coll=coll)
    scr = box(name + "_screen", (0.069, 0.001, 0.148), (0, -0.0046, 0), mat(name + "_bg", "#e9edf0", 0.2, emit="#e9edf0", emit_strength=1.4), coll=coll)
    scr.parent = body
    em = lambda n, c, s=2.0: mat(n, c, 0.3, emit=c, emit_strength=s)
    grey = em(name + "_road", "#ffffff", 1.6); blue = em(name + "_route", "#2d7cf6", 2.2); green = em(name + "_bar", "#1f8f4e", 1.8)
    # streets grid
    for i in range(6):
        r = box(f"{name}_st{i}", (0.069, 0.0005, 0.004), (0, -0.0052, -0.06 + i * 0.024), grey, coll=coll); r.parent = body
        r = box(f"{name}_av{i}", (0.004, 0.0005, 0.148), (-0.03 + i * 0.012, -0.0052, 0), grey, coll=coll); r.parent = body
    # route polyline
    pts = [(0.0, -0.06), (0.0, -0.02), (0.012, -0.02), (0.012, 0.02), (0.024, 0.02), (0.024, 0.045)]
    for i in range(len(pts) - 1):
        (x0, z0), (x1, z1) = pts[i], pts[i + 1]
        seg = box(f"{name}_rt{i}", (abs(x1 - x0) + 0.0035, 0.0006, abs(z1 - z0) + 0.0035), ((x0 + x1) / 2, -0.0056, (z0 + z1) / 2), blue, coll=coll)
        seg.parent = body
    dot = cylinder(name + "_me", 0.0045, 0.0008, (0, -0.0058, -0.06), (math.pi / 2, 0, 0), em(name + "_me", "#2d7cf6", 3), coll=coll); dot.parent = body
    bar = box(name + "_bar", (0.069, 0.0006, 0.026), (0, -0.0058, 0.061), green, coll=coll); bar.parent = body
    t = text(name + "_dest", dest, 0.0085, (0.006, -0.0062, 0.061), (math.pi / 2, 0, 0), em(name + "_w", "#ffffff", 3), coll=coll); t.parent = body
    bm = bmesh.new()  # turn arrow
    for vv in ((-0.006, 0.004), (0.0, 0.0105), (0.006, 0.004)):
        bm.verts.new((vv[0], 0, vv[1]))
    bm.faces.new(bm.verts)
    ar = _mesh_obj(name + "_arrow", bm, coll); ar.data.materials.append(em(name + "_w", "#ffffff", 3))
    ar.location = (-0.026, -0.0063, 0.054); ar.parent = body
    t2 = text(name + "_eta", eta, 0.009, (0, -0.0062, -0.068), (math.pi / 2, 0, 0), em(name + "_k", "#111111", 0.5), coll=coll); t2.parent = body
    return body


def speedo(name="speedo", value="100", unit="MPH", coll=None):
    """Digital bike dashboard, faces +Z/-Y like a rider sees it. Returns the housing."""
    house = box(name, (0.2, 0.05, 0.11), (0, 0, 0), M("black_plastic"), bevel=0.012, coll=coll)
    scr = box(name + "_scr", (0.17, 0.002, 0.082), (0, -0.026, 0.003), mat(name + "_bg", "#03060a", 0.2), coll=coll); scr.parent = house
    cyan = mat(name + "_c", "#55d9ff", 0.2, emit="#55d9ff", emit_strength=6)
    white = mat(name + "_w", "#ffffff", 0.2, emit="#ffffff", emit_strength=7)
    red = mat(name + "_r", "#ff2a2a", 0.2, emit="#ff2a2a", emit_strength=6)
    t = text(name + "_v", value, 0.042, (0.005, -0.0285, -0.004), (math.pi / 2, 0, 0), white, coll=coll); t.parent = house
    u = text(name + "_u", unit, 0.011, (0.062, -0.0285, -0.016), (math.pi / 2, 0, 0), cyan, coll=coll); u.parent = house
    for i in range(16):  # rev bar arc
        a = math.radians(160 - i * 9)
        seg = box(f"{name}_rev{i}", (0.012, 0.001, 0.004), (0.068 * math.cos(a) * 1.05, -0.028, 0.012 + 0.028 * math.sin(a)), red if i > 11 else cyan, coll=coll)
        seg.rotation_euler = (0, -a + math.pi / 2, 0); seg.parent = house
    g = text(name + "_g", "5", 0.016, (-0.066, -0.0285, -0.02), (math.pi / 2, 0, 0), cyan, coll=coll); g.parent = house
    return house

# ───────────────────────── vehicles ─────────────────────────

def _wheel(name, r=0.31, width=0.12, rim_color="#1a1a1c", coll=None):
    root = empty(name, coll=coll)
    t = torus(name + "_tire", r - width * 0.42, width * 0.45, (0, 0, 0), (0, math.pi / 2, 0), M("rubber"), coll=coll)
    t.scale = (1, 1, 1.15)
    rim = cylinder(name + "_rim", r - width * 0.75, width * 0.55, (0, 0, 0), (0, math.pi / 2, 0), mat(name + "_rimm", rim_color, 0.35, 0.8), coll=coll)
    hub = cylinder(name + "_hub", r * 0.18, width * 0.8, (0, 0, 0), (0, math.pi / 2, 0), M("chrome"), coll=coll)
    for i in range(5):
        a = i * 2 * math.pi / 5
        sp = box(f"{name}_sp{i}", (0.025, r * 0.62, 0.03), (0, 0.0, 0), mat(name + "_rimm2", rim_color, 0.35, 0.8), coll=coll)
        sp.rotation_euler = (a, 0, 0); sp.location = (0, math.sin(-a) * 0 + 0, 0)
        sp.data.transform(Matrix.Translation((0, r * 0.31, 0)))
        sp.parent = root
    for o in (t, rim, hub):
        o.parent = root
    return root


def motorbike(name="bike", color="#a3101a", accent="#f2f2f2", coll=None):
    """Naked sport bike, about 2 m long, faces +Y, ground at z=0. Returns the root empty.
    Children: <name>_wf / _wr (wheels to spin), <name>_bars (handlebar), <name>_seat_pt, <name>_rack_pt, <name>_dash_pt."""
    root = empty(name, coll=coll)
    paint = mat(name + "_paint", color, 0.22, coat=1.0)
    acc = mat(name + "_acc", accent, 0.3, coat=0.5)
    wb, r = 1.42, 0.31
    wf = _wheel(name + "_wf", r, coll=coll); wf.location = (0, wb / 2, r)
    wr = _wheel(name + "_wr", r, 0.17, coll=coll); wr.location = (0, -wb / 2, r)
    parts = [wf, wr]
    tank = sphere(name + "_tank", 0.24, (0, 0.18, 0.86), (0.62, 1.25, 0.55), paint, coll=coll)
    stripe = sphere(name + "_stripe", 0.241, (0, 0.18, 0.87), (0.2, 1.24, 0.555), acc, coll=coll)
    seat = box(name + "_seat", (0.26, 0.55, 0.07), (0, -0.28, 0.83), mat(name + "_leather", "#121212", 0.65), bevel=0.03, coll=coll)
    tail = box(name + "_tail", (0.2, 0.42, 0.12), (0, -0.58, 0.86), paint, bevel=0.04, coll=coll)
    tail.rotation_euler = (math.radians(-12), 0, 0)
    eng = box(name + "_engine", (0.3, 0.42, 0.34), (0, 0.06, 0.48), mat(name + "_eng", "#26272a", 0.35, 0.7), bevel=0.04, coll=coll)
    fins = [box(f"{name}_fin{i}", (0.32, 0.02, 0.2), (0, -0.06 + i * 0.05, 0.52), M("steel"), coll=coll) for i in range(5)]
    frame_l = cylinder(name + "_fr_l", 0.025, 0.9, (0.14, 0.05, 0.66), (math.radians(70), 0, 0), M("steel"), coll=coll)
    frame_r = cylinder(name + "_fr_r", 0.025, 0.9, (-0.14, 0.05, 0.66), (math.radians(70), 0, 0), M("steel"), coll=coll)
    swing = box(name + "_swing", (0.06, 0.62, 0.05), (0.1, -0.42, 0.38), M("steel"), bevel=0.01, coll=coll)
    swing.rotation_euler = (math.radians(-6), 0, 0)
    fork_l = cylinder(name + "_fork_l", 0.024, 0.78, (0.09, 0.6, 0.66), (math.radians(-24), 0, 0), M("chrome"), coll=coll)
    fork_r = cylinder(name + "_fork_r", 0.024, 0.78, (-0.09, 0.6, 0.66), (math.radians(-24), 0, 0), M("chrome"), coll=coll)
    tree = box(name + "_tree", (0.24, 0.06, 0.04), (0, 0.5, 0.99), M("steel"), bevel=0.01, coll=coll)
    bars = cylinder(name + "_bars", 0.014, 0.72, (0, 0.44, 1.05), (0, math.pi / 2, 0), M("black_plastic"), coll=coll)
    grips = [cylinder(f"{name}_grip{i}", 0.02, 0.12, (sx * 0.33, 0.44, 1.05), (0, math.pi / 2, 0), M("rubber"), coll=coll) for i, sx in enumerate((1, -1))]
    hl = cylinder(name + "_headlight", 0.085, 0.08, (0, 0.66, 0.9), (math.radians(90 - 10), 0, 0), M("chrome"), coll=coll)
    hlg = cylinder(name + "_hl_glass", 0.075, 0.01, (0, 0.705, 0.905), (math.radians(80), 0, 0), M("headlight"), coll=coll)
    tl = box(name + "_taillight", (0.12, 0.02, 0.03), (0, -0.79, 0.9), M("taillight"), bevel=0.008, coll=coll)
    exh = cylinder(name + "_exhaust", 0.05, 0.5, (-0.16, -0.36, 0.42), (math.radians(78), 0, 0), M("chrome"), coll=coll)
    exh_tip = cylinder(name + "_exh_tip", 0.055, 0.12, (-0.16, -0.6, 0.47), (math.radians(78), 0, 0), M("black_matte"), coll=coll)
    fender = box(name + "_fender", (0.14, 0.4, 0.02), (0, 0.66, 0.66), paint, bevel=0.008, coll=coll)
    fender.rotation_euler = (math.radians(14), 0, 0)
    pegs = [cylinder(f"{name}_peg{i}", 0.015, 0.1, (sx * 0.2, -0.12, 0.34), (0, math.pi / 2, 0), M("steel"), coll=coll) for i, sx in enumerate((1, -1))]
    mirrors = []
    for i, sx in enumerate((1, -1)):
        stem = cylinder(f"{name}_mst{i}", 0.008, 0.18, (sx * 0.27, 0.43, 1.13), (0, sx * 0.4, 0), M("black_plastic"), coll=coll)
        mm = sphere(f"{name}_mir{i}", 0.05, (sx * 0.3, 0.43, 1.22), (1.2, 0.3, 0.8), M("black_plastic"), coll=coll)
        mirrors += [stem, mm]
    parts += [tank, stripe, seat, tail, eng, frame_l, frame_r, swing, fork_l, fork_r, tree, bars, hl, hlg, tl, exh, exh_tip, fender] + fins + grips + pegs + mirrors
    for p in parts:
        p.parent = root
    for nm, loc in (("_seat_pt", (0, -0.2, 0.87)), ("_rack_pt", (0, -0.62, 0.93)), ("_dash_pt", (0, 0.52, 1.1)), ("_bars_pt", (0, 0.44, 1.05))):
        e = empty(name + nm, loc, coll=coll); e.parent = root
    root["pk_wheel_radius"] = r
    return root


def rider(name="rider", bike=None, suit="#b5121b", trim="#f0f0f0", helmet="#b5121b", visor="#0b0d12", jeans=True, shoes="#e2b318", coll=None):
    """Helmeted rider in a leaning riding pose, built with a Skin modifier. Sits on bike if given."""
    # skeleton (local, rider faces +Y, seat at origin)
    V = {
        "hip": (0, 0, 0.0), "chest": (0, 0.28, 0.42), "neck": (0, 0.36, 0.56), "head": (0, 0.42, 0.68),
        "sh_l": (0.2, 0.32, 0.5), "el_l": (0.27, 0.48, 0.32), "wr_l": (0.3, 0.62, 0.2),
        "sh_r": (-0.2, 0.32, 0.5), "el_r": (-0.27, 0.48, 0.32), "wr_r": (-0.3, 0.62, 0.2),
        "hp_l": (0.13, -0.02, 0.0), "kn_l": (0.2, 0.3, -0.08), "an_l": (0.2, 0.08, -0.5), "toe_l": (0.2, 0.2, -0.54),
        "hp_r": (-0.13, -0.02, 0.0), "kn_r": (-0.2, 0.3, -0.08), "an_r": (-0.2, 0.08, -0.5), "toe_r": (-0.2, 0.2, -0.54),
    }
    R = {"hip": 0.16, "chest": 0.19, "neck": 0.07, "head": 0.05, "sh_l": 0.085, "el_l": 0.065, "wr_l": 0.05, "sh_r": 0.085, "el_r": 0.065, "wr_r": 0.05,
         "hp_l": 0.11, "kn_l": 0.08, "an_l": 0.06, "toe_l": 0.05, "hp_r": 0.11, "kn_r": 0.08, "an_r": 0.06, "toe_r": 0.05}
    E = [("hip", "chest"), ("chest", "neck"), ("neck", "head"), ("chest", "sh_l"), ("sh_l", "el_l"), ("el_l", "wr_l"), ("chest", "sh_r"), ("sh_r", "el_r"), ("el_r", "wr_r"),
         ("hip", "hp_l"), ("hp_l", "kn_l"), ("kn_l", "an_l"), ("an_l", "toe_l"), ("hip", "hp_r"), ("hp_r", "kn_r"), ("kn_r", "an_r"), ("an_r", "toe_r")]
    keys = list(V)
    me = bpy.data.meshes.new(name)
    me.from_pydata([V[k] for k in keys], [(keys.index(a), keys.index(b)) for a, b in E], [])
    body = _link(bpy.data.objects.new(name + "_body", me), coll)
    sk = body.modifiers.new("skin", "SKIN")
    for i, k in enumerate(keys):
        body.data.skin_vertices[0].data[i].radius = (R[k], R[k] * (0.85 if k in ("chest", "hip") else 1.0))
    body.data.skin_vertices[0].data[0].use_root = True
    sub = body.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    for p in body.data.polygons:
        p.use_smooth = True
    # suit shader: red with a white centre/shoulder stripe, denim legs, shoes
    m = bpy.data.materials.new(name + "_suit")
    n, l = _nodes(m)
    b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.32; b.inputs["Coat Weight"].default_value = 0.35
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sep.inputs["Vector"])
    absx = n.new("ShaderNodeMath"); absx.operation = "ABSOLUTE"; l.new(sep.outputs["X"], absx.inputs[0])
    band = n.new("ShaderNodeMapRange"); band.interpolation_type = "STEPPED" if False else "LINEAR"
    band.inputs["From Min"].default_value = 0.075; band.inputs["From Max"].default_value = 0.065; band.clamp = True
    l.new(absx.outputs[0], band.inputs["Value"])
    band2 = n.new("ShaderNodeMapRange"); band2.inputs["From Min"].default_value = 0.17; band2.inputs["From Max"].default_value = 0.16; band2.clamp = True
    l.new(absx.outputs[0], band2.inputs["Value"])
    band2b = n.new("ShaderNodeMapRange"); band2b.inputs["From Min"].default_value = 0.13; band2b.inputs["From Max"].default_value = 0.14; band2b.clamp = True
    l.new(absx.outputs[0], band2b.inputs["Value"])
    stripe2 = n.new("ShaderNodeMath"); stripe2.operation = "MULTIPLY"; l.new(band2.outputs[0], stripe2.inputs[0]); l.new(band2b.outputs[0], stripe2.inputs[1])
    upper = n.new("ShaderNodeMapRange"); upper.inputs["From Min"].default_value = 0.1; upper.inputs["From Max"].default_value = 0.14; upper.clamp = True
    l.new(sep.outputs["Z"], upper.inputs["Value"])
    smax = n.new("ShaderNodeMath"); smax.operation = "MAXIMUM"; l.new(band.outputs[0], smax.inputs[0]); l.new(stripe2.outputs[0], smax.inputs[1])
    sm = n.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; l.new(smax.outputs[0], sm.inputs[0]); l.new(upper.outputs[0], sm.inputs[1])
    c1 = n.new("ShaderNodeMix"); c1.data_type = "RGBA"; c1.inputs["A"].default_value = (*hex_rgb(suit), 1); c1.inputs["B"].default_value = (*hex_rgb(trim), 1)
    l.new(sm.outputs[0], c1.inputs["Factor"])
    legs = n.new("ShaderNodeMapRange"); legs.inputs["From Min"].default_value = 0.06; legs.inputs["From Max"].default_value = 0.02; legs.clamp = True
    l.new(sep.outputs["Z"], legs.inputs["Value"])
    c2 = n.new("ShaderNodeMix"); c2.data_type = "RGBA"; c2.inputs["B"].default_value = (*hex_rgb("#3c5475" if jeans else suit), 1)
    l.new(c1.outputs["Result"], c2.inputs["A"]); l.new(legs.outputs[0], c2.inputs["Factor"])
    feet = n.new("ShaderNodeMapRange"); feet.inputs["From Min"].default_value = -0.46; feet.inputs["From Max"].default_value = -0.48; feet.clamp = True
    l.new(sep.outputs["Z"], feet.inputs["Value"])
    c3 = n.new("ShaderNodeMix"); c3.data_type = "RGBA"; c3.inputs["B"].default_value = (*hex_rgb(shoes), 1)
    l.new(c2.outputs["Result"], c3.inputs["A"]); l.new(feet.outputs[0], c3.inputs["Factor"])
    l.new(c3.outputs["Result"], b.inputs["Base Color"])
    body.data.materials.append(m)
    root = empty(name, coll=coll)
    body.parent = root
    hm = mat(name + "_helmet", helmet, 0.15, coat=1.0)
    hel = sphere(name + "_helmet", 0.155, (0, 0.44, 0.76), (0.92, 1.08, 1.0), hm, coll=coll)
    hs = sphere(name + "_hstripe", 0.156, (0, 0.44, 0.765), (0.25, 1.08, 1.0), mat(name + "_hstr", trim, 0.2, coat=1.0), coll=coll)
    vis = sphere(name + "_visor", 0.145, (0, 0.53, 0.74), (0.82, 0.8, 0.55), mat(name + "_visor", visor, 0.05, 0.6, coat=1.0), coll=coll)
    chin = sphere(name + "_chin", 0.11, (0, 0.53, 0.66), (0.9, 0.8, 0.6), hm, coll=coll)
    gloves = [sphere(f"{name}_glove{i}", 0.055, (sx * 0.3, 0.64, 0.2), (1, 1.3, 0.9), M("black_matte"), coll=coll) for i, sx in enumerate((1, -1))]
    for o in [hel, hs, vis, chin] + gloves:
        o.parent = root
    if bike:
        seat = bpy.data.objects.get(bike.name + "_seat_pt")
        root.parent = bike
        root.location = seat.location if seat else (0, -0.2, 0.87)
        root.location.z += 0.06
    return root


def _extrude(name, pts, width, material, coll=None, bevel=0.05, x0=None):
    """Extrude a side profile [(y, z), ...] across X (width). Gives real car/van silhouettes."""
    bm = bmesh.new()
    x0 = -width / 2 if x0 is None else x0
    vs = [bm.verts.new((x0, y, z)) for y, z in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(width, 0, 0), verts=nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _mesh_obj(name, bm, coll)
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL"); m.width = bevel; m.segments = 3; m.limit_method = "ANGLE"
        for poly in o.data.polygons:
            poly.use_smooth = True
        try:
            o.data.set_sharp_from_angle(angle=math.radians(35))
        except Exception:
            pass
        o.modifiers.new("wn", "WEIGHTED_NORMAL") if hasattr(bpy.types, "WeightedNormalModifier") else None
    o.data.materials.append(material)
    return o


def _bottom_with_arches(L, axles, r, clear=0.26, gap=0.07):
    """Bottom edge from front to rear with a wheel arch over each axle."""
    R = r + gap
    pts = [(L / 2 - 0.05, clear)]
    for ya in sorted(axles, reverse=True):
        pts.append((ya + R, clear))
        for i in range(13):
            a = math.pi * i / 12
            pts.append((ya + R * math.cos(a), r + R * math.sin(a) * 0.98 if i not in (0, 12) else clear + 0.0))
        pts.append((ya - R, clear))
    pts.append((-L / 2 + 0.05, clear))
    return pts


def car(name="car", color="#8a8f96", style="sedan", coll=None, lights=True):
    """Traffic vehicle facing +Y with a real side profile and wheel arches.
    style: sedan, suv, police, van, ambulance, truck. Returns the root empty."""
    root = empty(name, coll=coll)
    paint = mat(name + "_paint", color, 0.22, coat=0.9)
    parts = []
    spec = {"sedan": (1.82, 4.7, 0.34), "police": (1.86, 4.9, 0.35), "suv": (1.95, 4.8, 0.38),
            "van": (2.0, 5.4, 0.36), "ambulance": (2.1, 6.2, 0.4), "truck": (2.5, 9.5, 0.5)}
    w, L, r = spec[style]
    axles = [L * 0.31, -L * 0.3] if style != "truck" else [L / 2 - 1.2, -L / 2 + 2.3, -L / 2 + 1.0]
    bottom = _bottom_with_arches(L, axles, r)
    if style in ("sedan", "police", "suv"):
        belt, hood, trunk, top = (0.98, 0.86, 0.95, 1.45) if style != "suv" else (1.12, 1.02, 1.12, 1.78)
        rear = [(-L / 2, 0.42), (-L / 2, 0.78), (-L / 2 + 0.1, trunk), (-L / 2 + 0.95, belt)]
        front = [(L / 2 - 1.3, belt), (L / 2 - 0.25, hood), (L / 2, 0.74), (L / 2, 0.42)]
        if style == "suv":
            rear = [(-L / 2, 0.45), (-L / 2, 1.05), (-L / 2 + 0.06, belt)]
        body = _extrude(name + "_body", bottom + rear + front, w, paint, coll)
        g0, g1 = (-L / 2 + 0.95, L / 2 - 1.3) if style != "suv" else (-L / 2 + 0.1, L / 2 - 1.3)
        gh = [(g0, belt - 0.02), (g0 + (0.62 if style != "suv" else 0.12), top), (g1 - 0.72, top), (g1, belt - 0.02)]
        glass = _extrude(name + "_glass", gh, w * 0.86, M("glass_tint"), coll, bevel=0.06)
        roof = _extrude(name + "_roof", [(gh[1][0] + 0.04, top - 0.02), (gh[1][0] + 0.06, top + 0.04), (gh[2][0] - 0.06, top + 0.04), (gh[2][0] - 0.04, top - 0.02)], w * 0.88, paint, coll, bevel=0.03)
        bp = box(name + "_bpillar", (w * 0.875, 0.1, top - belt), (0, (g0 + g1) / 2 - 0.1, (top + belt) / 2), paint, coll=coll)
        parts += [body, glass, roof, bp]
        grille = box(name + "_grille", (w * 0.5, 0.03, 0.16), (0, L / 2 + 0.005, 0.58), M("black_plastic"), bevel=0.02, coll=coll)
        bumper = box(name + "_bumper", (w * 0.96, 0.1, 0.1), (0, L / 2 - 0.02, 0.38), M("black_plastic"), bevel=0.03, coll=coll)
        rbump = box(name + "_rbumper", (w * 0.96, 0.1, 0.1), (0, -L / 2 + 0.02, 0.4), M("black_plastic"), bevel=0.03, coll=coll)
        parts += [grille, bumper, rbump]
        hl_z, tl_z = 0.72, 0.82
        if style == "police":
            door = mat(name + "_white", "#eef0f2", 0.25, coat=0.8)
            for sx in (1, -1):
                parts.append(box(f"{name}_door{sx}", (0.008, L * 0.4, 0.42), (sx * (w / 2 + 0.003), 0.05, 0.66), door, coll=coll))
                parts.append(text(f"{name}_pol{sx}", "POLICE", 0.2, (sx * (w / 2 + 0.01), 0.05, 0.66), (math.pi / 2, 0, sx * math.pi / 2), mat(name + "_navy", "#16264f", 0.4), coll=coll))
            parts.append(box(name + "_bullbar", (w * 0.6, 0.08, 0.32), (0, L / 2 + 0.08, 0.55), M("black_matte"), bevel=0.02, coll=coll))
            bar_y = gh[1][0] + 0.55
            parts.append(box(name + "_lightbar", (w * 0.72, 0.26, 0.08), (0, bar_y, top + 0.09), M("black_plastic"), bevel=0.03, coll=coll))
            for i, (sx, c) in enumerate(((0.2, "#ff1a1a"), (-0.2, "#1a4dff"))):
                lm = mat(f"{name}_beacon{i}", c, 0.2, emit=c, emit_strength=0.0)
                parts.append(box(f"{name}_beacon{i}", (w * 0.3, 0.24, 0.1), (sx * w, bar_y, top + 0.11), lm, bevel=0.03, coll=coll))
                root[f"pk_beacon{i}"] = lm.name
    elif style in ("van", "ambulance"):
        H = 2.3 if style == "van" else 2.6
        prof = bottom + [(-L / 2, 0.42), (-L / 2, H), (L / 2 - 1.6, H), (L / 2 - 0.55, 1.2), (L / 2, 1.0), (L / 2, 0.42)]
        body = _extrude(name + "_body", prof, w, paint, coll, bevel=0.08)
        ws = _extrude(name + "_ws", [(L / 2 - 1.55, H - 0.12), (L / 2 - 0.62, 1.25), (L / 2 - 0.5, 1.25), (L / 2 - 1.45, H - 0.08)], w * 0.9, M("glass_tint"), coll, bevel=0.02)
        side = box(name + "_sidewin", (w + 0.01, 0.75, 0.5), (0, L / 2 - 1.25, H - 0.75), M("glass_tint"), coll=coll)
        parts += [body, ws, side, box(name + "_bumper", (w * 0.98, 0.12, 0.14), (0, L / 2, 0.42), M("black_plastic"), bevel=0.03, coll=coll)]
        hl_z, tl_z = 0.85, 1.0
        if style == "ambulance":
            redm = mat(name + "_red", "#c41a1f", 0.3)
            for sx in (1, -1):
                parts.append(box(f"{name}_band{sx}", (0.008, L - 0.4, 0.22), (sx * (w / 2 + 0.003), -0.1, 1.15), redm, coll=coll))
            parts.append(text(name + "_amb", "AMBULANCE", 0.24, (0, -L / 2 - 0.006, H - 0.45), (math.pi / 2, 0, math.pi), redm, coll=coll))
            for i, sx in enumerate((0.7, -0.7)):
                lm = mat(f"{name}_beacon{i}", "#ff2020", 0.2, emit="#ff2020", emit_strength=0.0)
                parts.append(box(f"{name}_beacon{i}", (0.32, 0.2, 0.12), (sx * w / 2, L / 2 - 1.7, H + 0.06), lm, bevel=0.03, coll=coll))
                root[f"pk_beacon{i}"] = lm.name
    else:  # truck: cab + box trailer
        cab_prof = [p for p in bottom if p[0] > L / 2 - 2.6] + [(L / 2 - 2.5, 0.45), (L / 2 - 2.5, 3.0), (L / 2 - 0.2, 3.0), (L / 2, 2.4), (L / 2, 0.45)]
        cab = _extrude(name + "_cab", cab_prof, w, paint, coll, bevel=0.1)
        tb = [p for p in bottom if p[0] <= L / 2 - 2.7]
        trailer = _extrude(name + "_trailer", [(L / 2 - 2.7, 0.9)] + [(y, max(z, 0.9)) for y, z in tb] + [(-L / 2, 0.9), (-L / 2, 3.7), (L / 2 - 2.7, 3.7)], w, mat(name + "_box", "#e4e4e1", 0.55), coll, bevel=0.04)
        ws = box(name + "_ws", (w * 0.9, 0.06, 0.9), (0, L / 2 - 0.01, 2.1), M("glass_tint"), coll=coll)
        parts += [cab, trailer, ws]
        hl_z, tl_z = 0.9, 1.1
    for i, y in enumerate(axles):
        for sx in (1, -1):
            wh = _wheel(f"{name}_w{i}{'l' if sx > 0 else 'r'}", r, 0.24, "#2a2b2e", coll=coll)
            wh.location = (sx * (w / 2 - 0.14), y, r)
            parts.append(wh)
    if lights:
        for sx in (1, -1):
            parts.append(box(f"{name}_hl{sx}", (0.34, 0.06, 0.11), (sx * (w / 2 - 0.3), L / 2 - 0.02, hl_z), M("headlight"), bevel=0.03, coll=coll))
            parts.append(box(f"{name}_tl{sx}", (0.36, 0.06, 0.12), (sx * (w / 2 - 0.26), -L / 2 + 0.01, tl_z), M("taillight"), bevel=0.03, coll=coll))
    for p_ in parts:
        p_.parent = root
    root["pk_wheel_radius"] = r
    root["pk_length"] = L
    return root


def beacons(vehicle, start=1, end=250, rate=6, strength=40.0):
    """Flash a police/ambulance light bar: alternating red/blue `rate` times a second."""
    fps = bpy.context.scene.render.fps
    period = fps / rate
    for i in range(2):
        mn = vehicle.get(f"pk_beacon{i}")
        if not mn:
            continue
        b = bpy.data.materials[mn].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        f = start
        while f <= end:
            on = (int((f - start) / period) % 2) == i
            b.default_value = strength if on else 0.0
            b.keyframe_insert("default_value", frame=f)
            f += period / 2
        _constant(bpy.data.materials[mn].node_tree)

# ───────────────────────── worlds ─────────────────────────

def _array(o, count, offset, axis=1):
    m = o.modifiers.new("arr", "ARRAY"); m.count = count; m.use_relative_offset = False; m.use_constant_offset = True
    v = [0, 0, 0]; v[axis] = offset; m.constant_offset_displace = v
    return m


def tree(name, loc, height=7.0, bare=True, coll=None, seed=0):
    """Stylised tree: a trunk with forking branches (bare winter tree) or a leafy crown."""
    rnd = random.Random(seed)
    root = empty(name, loc, coll)
    trunk = cylinder(name + "_trunk", height * 0.035, height * 0.55, (0, 0, height * 0.27), (0, 0, 0), M("bark"), 10, coll, r2=height * 0.022)
    trunk.parent = root; trunk.location = (0, 0, height * 0.27)
    def branch(base, direction, length, radius, depth):
        if depth == 0 or length < 0.3:
            return
        end = base + direction * length
        mid = (base + end) / 2
        c = cylinder(f"{name}_b{rnd.randint(0, 1 << 30)}", radius, length, mid, (0, 0, 0), M("bark"), 6, coll, r2=radius * 0.6)
        c.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
        c.parent = root; c.location = mid
        for _ in range(2 if depth > 1 else 3):
            d = (direction + Vector((rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), rnd.uniform(0.1, 0.6)))).normalized()
            branch(end, d, length * rnd.uniform(0.55, 0.72), radius * 0.62, depth - 1)
    top = Vector((0, 0, height * 0.52))
    for k in range(3):
        a = k * 2.1 + rnd.uniform(-0.3, 0.3)
        branch(top, Vector((math.cos(a) * 0.6, math.sin(a) * 0.6, 1)).normalized(), height * 0.3, height * 0.02, 3)
    if not bare:
        for k in range(5):
            s = sphere(f"{name}_crown{k}", height * rnd.uniform(0.14, 0.2), (rnd.uniform(-1, 1) * height * 0.12, rnd.uniform(-1, 1) * height * 0.12, height * rnd.uniform(0.62, 0.85)), (1, 1, 0.85), M("leaves"), coll, 16)
            s.parent = root; s.location = s.location
    return root


def highway(length=900, lanes=2, median=True, verge=6.0, hills=True, trees=40, lamps=True, start_y=-80, coll_name="world"):
    """Divided highway along +Y from start_y. Returns dict with lane centres (x) for both directions:
    w['lanes_fwd'] traffic going +Y (right side), w['lanes_back'] going -Y."""
    c = collection(coll_name)
    lw = 3.6
    half = lanes * lw + 0.8
    mid = 1.2 if median else 0.2
    width = 2 * half + mid
    cy = start_y + length / 2
    road = box("road", (width, length, 0.1), (0, cy, -0.05), M("asphalt"), coll=c)
    road["pk_world"] = True
    fwd = [mid / 2 + 0.4 + lw * (i + 0.5) for i in range(lanes)]
    back = [-x for x in fwd]
    # lane dashes
    for side in (1, -1):
        for i in range(1, lanes):
            x = side * (mid / 2 + 0.4 + lw * i)
            d = box(f"dash{side}{i}", (0.15, 3.0, 0.012), (x, start_y + 2, 0.005), M("paint_white"), coll=c)
            _array(d, int(length / 12), 12.0)
        edge = box(f"edge{side}", (0.18, length, 0.012), (side * (half + mid / 2 - 0.35), cy, 0.005), M("paint_white"), coll=c)
        yl = box(f"yellow{side}", (0.14, length, 0.012), (side * (mid / 2 + 0.25), cy, 0.005), M("paint_yellow"), coll=c)
    if median:
        # jersey barrier profile extruded along Y
        bm = bmesh.new()
        prof = [(-0.3, 0), (-0.28, 0.08), (-0.12, 0.33), (-0.08, 0.82), (0.08, 0.82), (0.12, 0.33), (0.28, 0.08), (0.3, 0)]
        vs0 = [bm.verts.new((x, start_y, z)) for x, z in prof]
        vs1 = [bm.verts.new((x, start_y + length, z)) for x, z in prof]
        for i in range(len(prof) - 1):
            bm.faces.new((vs0[i], vs0[i + 1], vs1[i + 1], vs1[i]))
        bar = _mesh_obj("median", bm, c); bar.data.materials.append(M("concrete"))
    # guard rails on the outside
    for side in (1, -1):
        x = side * (half + mid / 2 + 0.6)
        rail = box(f"rail{side}", (0.06, length, 0.32), (x, cy, 0.62), M("steel"), coll=c)
        post = box(f"post{side}", (0.12, 0.12, 0.75), (x + side * 0.08, start_y, 0.37), M("steel"), coll=c)
        _array(post, int(length / 4), 4.0)
        gr = box(f"verge{side}", (verge, length, 0.1), (side * (width / 2 + verge / 2), cy, -0.04), M("grass"), coll=c)
    if hills:
        for side in (1, -1):
            bm = bmesh.new()
            bmesh.ops.create_grid(bm, x_segments=40, y_segments=120, size=1)
            h = _mesh_obj(f"hills{side}", bm, c)
            h.scale = (120, length / 2, 1); h.location = (side * (width / 2 + verge + 110), cy, -0.3)
            tex = bpy.data.textures.new(f"hilltex{side}", "CLOUDS"); tex.noise_scale = 0.6
            dm = h.modifiers.new("disp", "DISPLACE"); dm.texture = tex; dm.strength = 26; dm.mid_level = 0.25; dm.texture_coords = "GLOBAL"
            # keep the near edge low
            vg = h.vertex_groups.new(name="falloff")
            for v in h.data.vertices:
                t = (v.co.x * side + 1) / 2  # 0 near road, 1 far
                vg.add([v.index], min(1, t * 1.6), "REPLACE")
            dm.vertex_group = vg.name
            sub = h.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
            for p in h.data.polygons:
                p.use_smooth = True
            h.data.materials.append(M("grass"))
    rnd = random.Random(3)
    for i in range(trees):
        side = 1 if i % 2 else -1
        x = side * (width / 2 + verge + rnd.uniform(4, 40))
        y = start_y + rnd.uniform(0, length)
        tree(f"tree{i}", (x, y, 0), rnd.uniform(6, 11), bare=rnd.random() < 0.7, coll=c, seed=i)
    if lamps and median:
        pole = cylinder("lamp_pole", 0.09, 10, (0, start_y + 15, 5), (0, 0, 0), M("steel"), 12, c, r2=0.06)
        arm = box("lamp_arm", (3.4, 0.12, 0.12), (0, start_y + 15, 9.9), M("steel"), coll=c)
        heads = [box(f"lamp_head{s}", (0.6, 0.25, 0.12), (s * 1.6, start_y + 15, 9.82), M("steel"), coll=c) for s in (1, -1)]
        for o in [pole, arm] + heads:
            _array(o, int(length / 50), 50.0)
    return {"lanes_fwd": fwd, "lanes_back": back, "width": width, "start_y": start_y, "length": length, "lane_width": lw,
            "cam_bounds": (-(half + mid / 2 + 0.25), half + mid / 2 + 0.25), "cam_bounds_fwd": (mid / 2 + 0.55, half + mid / 2 + 0.25)}


def city_street(length=500, lanes=2, start_y=-40, blocks=True, seed=4, coll_name="world"):
    """Two-way city street with sidewalks, crosswalks and blocks of buildings with lit windows."""
    c = collection(coll_name)
    rnd = random.Random(seed)
    lw = 3.4
    half = lanes * lw
    cy = start_y + length / 2
    box("street", (half * 2, length, 0.1), (0, cy, -0.05), M("asphalt_dark"), coll=c)
    for side in (1, -1):
        box(f"walk{side}", (4.5, length, 0.25), (side * (half + 2.25), cy, 0.075), M("concrete"), coll=c)
        box(f"curb{side}", (0.2, length, 0.27), (side * (half + 0.1), cy, 0.085), M("concrete"), coll=c)
        for i in range(1, lanes):
            d = box(f"cdash{side}{i}", (0.14, 3.0, 0.012), (side * lw * i, start_y, 0.005), M("paint_white"), coll=c)
            _array(d, int(length / 10), 10)
    box("cyellow1", (0.12, length, 0.012), (0.12, cy, 0.005), M("paint_yellow"), coll=c)
    box("cyellow2", (0.12, length, 0.012), (-0.12, cy, 0.005), M("paint_yellow"), coll=c)
    # crosswalks every 120 m
    y = start_y + 60
    while y < start_y + length:
        for i in range(int(half * 2 / 1.0)):
            box(f"zebra{int(y)}_{i}", (0.55, 3.2, 0.013), (-half + 0.5 + i * 1.0, y, 0.006), M("paint_white"), coll=c)
        y += 120
    if blocks:
        win = bpy.data.materials.new("windows"); n, l = _nodes(win)
        b = n["Principled BSDF"]
        tc = n.new("ShaderNodeTexCoord"); br = n.new("ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.16
        br.inputs["Color1"].default_value = (0.05, 0.07, 0.09, 1); br.inputs["Color2"].default_value = (0.12, 0.15, 0.18, 1)
        br.inputs["Mortar"].default_value = (*hex_rgb("#8b6f5c"), 1)
        mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.35, 0.35, 0.3)
        l.new(tc.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], br.inputs["Vector"])
        l.new(br.outputs["Color"], b.inputs["Base Color"])
        rf = n.new("ShaderNodeMapRange"); rf.inputs["To Min"].default_value = 0.85; rf.inputs["To Max"].default_value = 0.12
        l.new(br.outputs["Fac"], rf.inputs["Value"]); l.new(rf.outputs["Result"], b.inputs["Roughness"])
        palette = ["#8d6a58", "#a89a8a", "#6e7880", "#b4a48c", "#5d4a43", "#9aa3a8"]
        for side in (1, -1):
            y = start_y
            while y < start_y + length:
                d = rnd.uniform(14, 30); h = rnd.choice([12, 18, 24, 32, 45, 60])
                facade = mat(f"facade{side}{int(y)}", rnd.choice(palette), 0.8)
                bx = box(f"bld{side}{int(y)}", (16, d - 1.5, h), (side * (half + 4.5 + 8), y + d / 2, h / 2), facade, coll=c)
                wf = box(f"win{side}{int(y)}", (0.05, d - 3, h - 4), (side * (half + 4.5 + 0.02), y + d / 2, h / 2 + 1.5), win, coll=c)
                y += d
    return {"lanes_fwd": [lw * (i + 0.5) for i in range(lanes)], "lanes_back": [-lw * (i + 0.5) for i in range(lanes)], "start_y": start_y, "length": length, "lane_width": lw}


def hospital_corridor(length=40, width=3.2, height=2.9, start_y=-5, desk=True, beds=0, coll_name="world"):
    """Bright hospital corridor along +Y: tile floor, two-tone walls, ceiling panels, doors, handrails, a desk."""
    c = collection(coll_name)
    cy = start_y + length / 2
    interior_light()
    box("floor", (width, length, 0.05), (0, cy, -0.025), M("tile"), coll=c)
    box("ceiling", (width, length, 0.05), (0, cy, height + 0.025), M("wall_white"), coll=c)
    for side in (1, -1):
        box(f"wall_low{side}", (0.1, length, 1.1), (side * width / 2, cy, 0.55), M("wall_blue"), coll=c)
        box(f"wall_up{side}", (0.1, length, height - 1.1), (side * width / 2, cy, 1.1 + (height - 1.1) / 2), M("wall_white"), coll=c)
        rail = box(f"handrail{side}", (0.06, length, 0.05), (side * (width / 2 - 0.08), cy, 0.95), M("steel"), coll=c)
        for i in range(int(length / 8)):
            dy = start_y + 4 + i * 8
            box(f"door{side}{i}", (0.06, 1.2, 2.2), (side * (width / 2 - 0.02), dy, 1.1), mat(f"door{side}{i}", "#c9cfd3", 0.4), bevel=0.01, coll=c)
            box(f"doorwin{side}{i}", (0.07, 0.3, 0.5), (side * (width / 2 - 0.03), dy + 0.2, 1.5), M("glass_tint"), coll=c)
    for i in range(int(length / 3)):
        box(f"panel{i}", (1.2, 0.6, 0.02), (0, start_y + 1.5 + i * 3, height - 0.01), M("ceiling_light"), coll=c)
        lt = bpy.data.lights.new(f"pl{i}", "AREA"); lt.energy = 70; lt.size = 1.0; lt.color = (0.95, 0.97, 1.0)
        lo = _link(bpy.data.objects.new(f"pl{i}", lt), c); lo.location = (0, start_y + 1.5 + i * 3, height - 0.05)
    if desk:
        d = box("desk", (1.4, 3.0, 1.1), (width / 2 - 0.8, start_y + length * 0.6, 0.55), mat("desk", "#e4e1da", 0.5), bevel=0.03, coll=c)
        box("desktop", (1.5, 3.1, 0.05), (width / 2 - 0.78, start_y + length * 0.6, 1.12), mat("desktop", "#8e6f52", 0.4), coll=c)
        mon = box("monitor", (0.05, 0.55, 0.35), (width / 2 - 0.55, start_y + length * 0.6, 1.4), M("black_plastic"), bevel=0.01, coll=c)
    for i in range(beds):
        hospital_bed(f"bed{i}", (-width / 2 + 0.6, start_y + 6 + i * 4, 0), coll=c)
    return {"start_y": start_y, "length": length, "width": width, "height": height}


def hospital_bed(name="bed", loc=(0, 0, 0), rot_z=0.0, coll=None):
    root = empty(name, loc, coll)
    frame = box(name + "_frame", (0.95, 2.05, 0.12), (0, 0, 0.55), M("steel"), bevel=0.02, coll=coll)
    matt = box(name + "_mattress", (0.9, 1.95, 0.16), (0, 0, 0.69), mat(name + "_sheet", "#eef1f4", 0.8), bevel=0.06, coll=coll)
    pil = box(name + "_pillow", (0.6, 0.35, 0.12), (0, 0.78, 0.82), mat(name + "_pil", "#f6f7f8", 0.85), bevel=0.05, coll=coll)
    head = box(name + "_head", (0.95, 0.05, 0.55), (0, 1.02, 0.78), M("wall_white"), bevel=0.02, coll=coll)
    legs = [cylinder(f"{name}_leg{i}", 0.025, 0.5, (sx * 0.4, sy * 0.95, 0.25), (0, 0, 0), M("steel"), coll=coll) for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
    for o in [frame, matt, pil, head] + legs:
        o.parent = root; o.location = o.location
    root.rotation_euler.z = rot_z
    return root

# ───────────────────────── characters ─────────────────────────

def character(path, name=None, loc=(0, 0, 0), rot_z=0.0, height=None, action=None, loop=True, start=1, coll=None):
    """Import a rigged/animated character (GLB/GLTF/FBX, e.g. Meshy image-to-3D with rigging, or Mixamo).
    height: scale it to this many metres. action: name (or part of a name) of an animation in the file to play.
    Returns the top object (armature if there is one)."""
    before = set(bpy.data.objects)
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise ValueError("unsupported character file " + ext)
    new = [o for o in bpy.data.objects if o not in before]
    tops = [o for o in new if o.parent is None]
    arm = next((o for o in new if o.type == "ARMATURE"), None)
    root = empty(name or os.path.splitext(os.path.basename(path))[0], coll=coll)
    for t in tops:
        t.parent = root
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    if height and meshes:
        zs = [(o.matrix_world @ Vector(v)).z for o in meshes for v in o.bound_box]
        cur = max(zs) - min(zs)
        if cur > 0:
            root.scale = [height / cur] * 3
        bpy.context.view_layer.update()
        zs = [(o.matrix_world @ Vector(v)).z for o in meshes for v in o.bound_box]
        root.location.z -= min(zs)
    root.location = Vector(loc) + Vector((0, 0, root.location.z))
    root.rotation_euler.z = rot_z
    if arm and action:
        act = next((a for a in bpy.data.actions if action.lower() in a.name.lower()), None)
        if act:
            arm.animation_data_create()
            arm.animation_data.action = None
            tr = arm.animation_data.nla_tracks.new()
            st = tr.strips.new(act.name, int(start), act)
            if loop:
                st.repeat = 200
    return root


def figure(name="person", loc=(0, 0, 0), rot_z=0.0, top="#2c6e9e", bottom="#2b2f36", skin="#c99478", hair="#2a1d16", height=1.75, pose="stand", coll=None):
    """Stylised placeholder person (skin-modifier body, big head) for backgrounds and blocking.
    Swap for a real character with pk.character() for hero shots. pose: stand, sit, point."""
    s = height / 1.75
    V = {"hip": (0, 0, 0.95), "chest": (0, 0, 1.35), "neck": (0, 0, 1.5), "head": (0, 0, 1.56),
         "sh_l": (0.19, 0, 1.42), "el_l": (0.24, 0, 1.15), "wr_l": (0.26, 0.02, 0.9),
         "sh_r": (-0.19, 0, 1.42), "el_r": (-0.24, 0, 1.15), "wr_r": (-0.26, 0.02, 0.9),
         "hp_l": (0.1, 0, 0.92), "kn_l": (0.11, 0.02, 0.5), "an_l": (0.11, 0, 0.08), "toe_l": (0.11, 0.14, 0.04),
         "hp_r": (-0.1, 0, 0.92), "kn_r": (-0.11, 0.02, 0.5), "an_r": (-0.11, 0, 0.08), "toe_r": (-0.11, 0.14, 0.04)}
    if pose == "point":
        V["el_r"] = (-0.3, 0.2, 1.4); V["wr_r"] = (-0.38, 0.5, 1.45)
    if pose == "sit":
        V.update({"kn_l": (0.11, 0.42, 0.52), "an_l": (0.11, 0.45, 0.08), "toe_l": (0.11, 0.58, 0.04),
                  "kn_r": (-0.11, 0.42, 0.52), "an_r": (-0.11, 0.45, 0.08), "toe_r": (-0.11, 0.58, 0.04)})
        for k in ("hip", "chest", "neck", "head", "sh_l", "el_l", "wr_l", "sh_r", "el_r", "wr_r", "hp_l", "hp_r"):
            x, y, z = V[k]; V[k] = (x, y, z - 0.42)
    R = {"hip": 0.15, "chest": 0.17, "neck": 0.055, "head": 0.04, "sh_l": 0.07, "el_l": 0.05, "wr_l": 0.04, "sh_r": 0.07, "el_r": 0.05, "wr_r": 0.04,
         "hp_l": 0.09, "kn_l": 0.065, "an_l": 0.05, "toe_l": 0.045, "hp_r": 0.09, "kn_r": 0.065, "an_r": 0.05, "toe_r": 0.045}
    E = [("hip", "chest"), ("chest", "neck"), ("neck", "head"), ("chest", "sh_l"), ("sh_l", "el_l"), ("el_l", "wr_l"), ("chest", "sh_r"), ("sh_r", "el_r"), ("el_r", "wr_r"),
         ("hip", "hp_l"), ("hp_l", "kn_l"), ("kn_l", "an_l"), ("an_l", "toe_l"), ("hip", "hp_r"), ("hp_r", "kn_r"), ("kn_r", "an_r"), ("an_r", "toe_r")]
    keys = list(V)
    me = bpy.data.meshes.new(name)
    me.from_pydata([Vector(V[k]) * s for k in keys], [(keys.index(a), keys.index(b)) for a, b in E], [])
    body = _link(bpy.data.objects.new(name + "_body", me), coll)
    body.modifiers.new("skin", "SKIN")
    for i, k in enumerate(keys):
        body.data.skin_vertices[0].data[i].radius = (R[k] * s, R[k] * s * (0.8 if k in ("chest", "hip") else 1))
    body.data.skin_vertices[0].data[0].use_root = True
    body.modifiers.new("sub", "SUBSURF").levels = 2
    for p in body.data.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new(name + "_clothes"); n, l = _nodes(m)
    b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.7
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sep.inputs["Vector"])
    hips_z = (0.95 if pose != "sit" else 0.53) * s
    mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = hips_z - 0.02; mr.inputs["From Max"].default_value = hips_z + 0.02; mr.clamp = True
    l.new(sep.outputs["Z"], mr.inputs["Value"])
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (*hex_rgb(bottom), 1); mx.inputs["B"].default_value = (*hex_rgb(top), 1)
    l.new(mr.outputs[0], mx.inputs["Factor"]); l.new(mx.outputs["Result"], b.inputs["Base Color"])
    body.data.materials.append(m)
    root = empty(name, loc, coll)
    body.parent = root
    hz = V["head"][2] * s
    head = sphere(name + "_head", 0.12 * s, (0, 0.01, hz + 0.12 * s), (0.9, 1.0, 1.1), mat(name + "_skin", skin, 0.55), coll=coll)
    hr = sphere(name + "_hair", 0.125 * s, (0, -0.012, hz + 0.15 * s), (0.95, 1.02, 1.0), mat(name + "_hair", hair, 0.6), coll=coll)
    eyes = [sphere(f"{name}_eye{i}", 0.018 * s, (sx * 0.042 * s, 0.1 * s, hz + 0.13 * s), (1, 0.6, 1.2), M("black_plastic"), coll=coll) for i, sx in enumerate((1, -1))]
    for o in [head, hr] + eyes:
        o.parent = root; o.location = o.location
    root.rotation_euler.z = rot_z
    return root

# ───────────────────────── motion ─────────────────────────

def _constant(tree_or_obj):
    ad = getattr(tree_or_obj, "animation_data", None)
    if not ad or not ad.action:
        return
    for fc in _fcurves(ad.action):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"


def _fcurves(action):
    fcs = getattr(action, "fcurves", None)
    if fcs is not None:
        return list(fcs)
    out = []  # Blender 5 layered actions
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out += list(bag.fcurves)
    return out


def _linearize(obj):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def drive(obj, lane_x, y0, speed_kmh, frames=(1, 240), weave=(), lean=True, bump=0.006, name=None, heading=1):
    """Move a vehicle along +Y (heading=-1 for oncoming) at speed_kmh, keyframed every frame.
    weave: [(frame, lane_x)] lane changes, eased over ~1 s. lean: bikes bank into the lane change.
    Wheels named <obj>_w*/_wf/_wr spin to match. Stores the track for cameras."""
    s = bpy.context.scene
    fps = s.render.fps
    f0, f1 = frames
    v = speed_kmh / 3.6 / fps * heading
    targets = sorted(weave)
    def x_at(f):
        x = lane_x
        for (wf, wx) in targets:
            dur = fps * 1.1
            if f >= wf + dur:
                x = wx
            elif f > wf:
                t = (f - wf) / dur
                t = t * t * (3 - 2 * t)
                x = x + (wx - x) * t
                return x
        return x
    track = {}
    prev_x = x_at(f0)
    rnd = random.Random(hash(obj.name) & 0xffff)
    for f in range(f0, f1 + 1):
        x = x_at(f)
        y = y0 + v * (f - f0)
        dx = x - prev_x if f > f0 else 0.0
        prev_x = x
        yaw = math.atan2(-dx, abs(v) + 1e-6) * heading
        roll = 0.0
        if lean:
            roll = max(-0.3, min(0.3, dx * fps * 0.09))
        z = math.sin(f * 1.7 + rnd.random()) * bump
        obj.location = (x, y, z)
        obj.rotation_euler = (0, roll * heading, yaw + (0 if heading > 0 else math.pi))
        obj.keyframe_insert("location", frame=f); obj.keyframe_insert("rotation_euler", frame=f)
        track[f] = (x, y, z, yaw)
    _linearize(obj)
    r = obj.get("pk_wheel_radius", 0.31)
    spin = abs(v) / r
    for ch in obj.children_recursive:
        if ch.type == "EMPTY" and ("_w" in ch.name) and not ch.name.endswith("_pt"):
            base = ch.rotation_euler.x
            ch.rotation_euler.x = base; ch.keyframe_insert("rotation_euler", index=0, frame=f0)
            ch.rotation_euler.x = base - spin * (f1 - f0); ch.keyframe_insert("rotation_euler", index=0, frame=f1)
            _linearize(ch)
    _STATE["tracks"][name or obj.name] = track
    return track


def _clash(track_a, lane_x, y0, v_mps, fps, heading, f0, gap_y=12.0, gap_x=3.0):
    for f, (x, y, _, _) in track_a.items():
        cy = y0 + heading * v_mps / fps * (f - f0)
        if abs(cy - y) < gap_y and abs(lane_x - x) < gap_x:
            return True
    return False


def traffic(world, count=14, frames=(1, 240), y_range=(0, 400), speed=(70, 100), oncoming=6, seed=11,
            styles=("sedan", "sedan", "suv", "sedan", "van", "truck"), avoid=()):
    """Fill the lanes with moving cars. avoid=[objects already driven with pk.drive]: cars whose path would
    run through them are re-rolled, so the hero never drives through traffic. Returns the list of roots."""
    rnd = random.Random(seed)
    fps = bpy.context.scene.render.fps
    palette = ["#c8c9cc", "#2d3138", "#f2f2ef", "#5a6470", "#8a1b1b", "#1d3a66", "#9a9fa5", "#3b3f2f"]
    tracks = [_STATE["tracks"][o.name] for o in avoid if o.name in _STATE["tracks"]]
    out, placed = [], []
    for i in range(count + oncoming):
        back = i >= count
        lanes = world["lanes_back"] if back else world["lanes_fwd"]
        heading = -1 if back else 1
        st = rnd.choice(styles)
        half_len = {"sedan": 2.4, "police": 2.5, "suv": 2.4, "van": 2.7, "ambulance": 3.1, "truck": 4.8}[st]
        for _try in range(60):
            lane = rnd.choice(lanes); y0 = rnd.uniform(*y_range); kmh = rnd.uniform(*speed)
            v = kmh / 3.6
            # keep a bubble around the hero big enough for chase cams (cameras sit up to ~6 m off the hero)
            bad = (not back) and any(_clash(t, lane, y0, v, fps, heading, frames[0], gap_y=8.0 + half_len) for t in tracks)
            bad = bad or any(pl == lane and abs(py - y0) < 14 for pl, py in placed)
            if not bad:
                break
        placed.append((lane, y0))
        cv = car(f"traffic{i}", rnd.choice(palette), st, coll=collection("traffic"))
        drive(cv, lane, y0, kmh, frames, lean=False, bump=0.0, heading=heading)
        out.append(cv)
    return out


# ───────────────────────── cameras ─────────────────────────

def _cam(name, lens=18, sensor=36):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = sensor; cd.clip_start = 0.05; cd.clip_end = 3000
    return _link(bpy.data.objects.new(name, cd), collection("cameras"))


def _aim(cam, target, roll=0.0):
    q = (Vector(target) - cam.location).to_track_quat("-Z", "Y")
    if roll:
        q = q @ Euler((0, 0, roll)).to_quaternion()
    # stay continuous with the previous frame: a +180/-180 wrap makes motion blur spin the whole image
    cam.rotation_euler = q.to_euler("XYZ", cam.rotation_euler)


def chase_cam(target, frames, offset=(0.0, -3.2, 1.1), look=(0.0, 2.5, 0.9), lens=16, orbit=(0, 0), height=None,
              shake=0.012, lag=0.0, roll=0.0, dof=None, name="cam_chase", bounds=None, min_z=0.12):
    """Camera locked to a moving object. offset/look are in the target's frame (x right, y forward, z up).
    orbit=(start_deg, end_deg) swings the offset around the target over the shot (the viral 'swoop').
    lag 0-0.9 smooths it like a drone chasing. shake = handheld wobble in metres.
    bounds=(xmin, xmax) keeps the camera between rails/walls (highway() returns w["cam_bounds"]). Returns the camera."""
    cam = _cam(name, lens)
    s = bpy.context.scene
    f0, f1 = frames
    rnd = random.Random(len(name))
    ph = [rnd.uniform(0, 6) for _ in range(6)]
    pos = None
    for f in range(f0, f1 + 1):
        s.frame_set(f)
        M_ = target.matrix_world.copy()
        # ignore the target's roll for the camera frame
        loc, rot, _ = M_.decompose()
        yaw = rot.to_euler().z
        Mf = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, "Z")
        t = (f - f0) / max(1, f1 - f0)
        t2 = t * t * (3 - 2 * t)
        a = math.radians(orbit[0] + (orbit[1] - orbit[0]) * t2)
        off = Vector(offset)
        off = Matrix.Rotation(a, 3, "Z") @ off
        want = Mf @ off
        if pos is None or lag <= 0:
            pos = want
        else:
            pos = pos.lerp(want, 1 - lag)
        tt = f / s.render.fps
        wob = Vector((math.sin(tt * 2.3 + ph[0]) + 0.5 * math.sin(tt * 5.1 + ph[1]),
                      math.sin(tt * 1.9 + ph[2]) * 0.5,
                      math.sin(tt * 2.7 + ph[3]) + 0.5 * math.sin(tt * 6.3 + ph[4]))) * shake
        p_ = pos + wob
        if bounds:
            p_.x = max(bounds[0], min(bounds[1], p_.x))
        p_.z = max(min_z, p_.z)
        cam.location = p_
        _aim(cam, Mf @ Vector(look), math.radians(roll) * math.sin(tt * 0.9 + ph[5]) if roll else 0)
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    _linearize(cam)
    if dof:
        cam.data.dof.use_dof = True; cam.data.dof.focus_object = target; cam.data.dof.aperture_fstop = dof
    _STATE["shots"][name] = frames
    cam["pk_frames"] = list(frames)
    return cam


def fixed_cam(loc, look_at, frames, lens=24, push=0.0, name="cam_fixed", follow=None, shake=0.006, dof=None):
    """Static or slowly pushing camera. follow=object keeps it aimed at a moving object."""
    cam = _cam(name, lens)
    s = bpy.context.scene
    f0, f1 = frames
    L0 = Vector(loc)
    for f in range(f0, f1 + 1):
        s.frame_set(f)
        t = (f - f0) / max(1, f1 - f0)
        tgt = follow.matrix_world.translation + Vector(look_at) if follow else Vector(look_at)
        d = (tgt - L0).normalized()
        tt = f / s.render.fps
        cam.location = L0 + d * push * t + Vector((math.sin(tt * 2.1), 0, math.sin(tt * 2.9))) * shake
        _aim(cam, tgt)
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    _linearize(cam)
    if dof:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (Vector(look_at) - L0).length if not follow else 3
        if follow:
            cam.data.dof.focus_object = follow
        cam.data.dof.aperture_fstop = dof
    _STATE["shots"][name] = frames
    cam["pk_frames"] = list(frames)
    return cam


def insert_cam(obj, frames, dist=0.35, angle=(0, -1, 0.35), lens=50, drift=0.15, dof=2.0, name="cam_insert", look_offset=(0, 0, 0)):
    """Close-up on a small object (label, phone, speedo) that rides along with it.
    angle: direction from the object to the camera, in the object's frame."""
    cam = _cam(name, lens)
    cam.parent = obj
    d = Vector(angle).normalized()
    f0, f1 = frames
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0)
        cam.location = d * dist * (1 + drift * (0.5 - t)) + Vector((0.02 * math.sin(f * 0.21), 0, 0.01 * math.sin(f * 0.33)))
        q = (Vector(look_offset) - cam.location).to_track_quat("-Z", "Y")
        cam.rotation_euler = q.to_euler("XYZ", cam.rotation_euler)
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    _linearize(cam)
    if dof:
        cam.data.dof.use_dof = True; cam.data.dof.focus_object = obj; cam.data.dof.aperture_fstop = dof
    _STATE["shots"][name] = frames
    cam["pk_frames"] = list(frames)
    return cam

# ───────────────────────── look and render ─────────────────────────

def look(engine="EEVEE", samples=48, motion_blur=0.5, exposure=0.0, contrast="AgX - Punchy", bloom=True, mist=0.0, cycles_device="GPU"):
    """Render settings for the glossy game-cinematic look.
    engine: EEVEE (fast, default) or CYCLES (slower, nicer light). motion_blur = shutter (0 off)."""
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE" if engine.upper().startswith("EEVEE") else "CYCLES"
    if s.render.engine == "CYCLES":
        s.cycles.samples = samples
        s.cycles.use_denoising = True
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.get_devices()
            for t in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
                try:
                    prefs.compute_device_type = t
                    if any(d.use for d in prefs.devices):
                        s.cycles.device = "GPU"; break
                except Exception:
                    pass
        except Exception:
            pass
        s.cycles.max_bounces = 6
    else:
        e = s.eevee
        for k, v in (("taa_render_samples", samples), ("use_shadows", True), ("use_raytracing", True), ("ray_tracing_method", "SCREEN"),
                     ("use_fast_gi", True), ("shadow_ray_count", 2), ("shadow_step_count", 8)):
            try:
                setattr(e, k, v)
            except Exception:
                pass
    s.render.use_motion_blur = motion_blur > 0
    s.render.motion_blur_shutter = motion_blur or 0.5
    s.view_settings.exposure = exposure
    try:
        s.view_settings.look = contrast
    except Exception:
        pass
    if bloom:
        try:
            _glare(s)
        except Exception:
            pass
    return s


def _glare(s):
    """Soft bloom via the compositor (works in 4.x and 5.x)."""
    tree = None
    if hasattr(s, "compositing_node_group"):
        ng = bpy.data.node_groups.new("pk_comp", "CompositorNodeTree")
        s.compositing_node_group = ng; tree = ng
        rl = tree.nodes.new("CompositorNodeRLayers")
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    else:
        s.use_nodes = True; tree = s.node_tree
        rl = tree.nodes.get("Render Layers") or tree.nodes.new("CompositorNodeRLayers")
        out = tree.nodes.get("Composite") or tree.nodes.new("CompositorNodeComposite")
    g = tree.nodes.new("CompositorNodeGlare")
    if "Type" in g.inputs:  # Blender 5: settings are inputs
        for k, v in (("Type", "Bloom"), ("Quality", "Medium"), ("Threshold", 1.2), ("Strength", 0.35), ("Size", 0.6), ("Saturation", 1.0)):
            try:
                g.inputs[k].default_value = v
            except Exception:
                if k == "Type":
                    g.inputs[k].default_value = "Fog Glow"
    else:  # Blender 4.x
        for k, v in (("glare_type", "BLOOM"), ("threshold", 1.2), ("size", 7), ("mix", -0.7), ("quality", "MEDIUM")):
            try:
                setattr(g, k, v)
            except Exception:
                if k == "glare_type":
                    g.glare_type = "FOG_GLOW"
    tree.links.new(rl.outputs["Image"], g.inputs["Image"])
    tree.links.new(g.outputs["Image"], out.inputs[0])


def shot(cam, frames=None, name=None):
    """Make cam the active camera for a shot. Returns (start, end)."""
    s = bpy.context.scene
    fr = frames or (tuple(cam["pk_frames"]) if "pk_frames" in cam else _STATE["shots"].get(cam.name))
    s.camera = cam
    s.frame_start, s.frame_end = fr
    return fr


def render_shot(cam, out_dir, frames=None, fmt="JPEG", quality=92, percent=100, every=1):
    """Render a shot to an image sequence (blocking). For long renders prefer the MCP's render_animation,
    or render_shots.py in background Blender. every=N renders every Nth frame (fast preview)."""
    s = bpy.context.scene
    f0, f1 = shot(cam, frames)
    os.makedirs(out_dir, exist_ok=True)
    s.render.image_settings.file_format = fmt
    if fmt == "JPEG":
        s.render.image_settings.quality = quality
    s.render.resolution_percentage = percent
    for f in range(f0, f1 + 1, every):
        s.frame_set(f)
        s.render.filepath = os.path.join(out_dir, f"{f:04d}")
        bpy.ops.render.render(write_still=True)
    return out_dir


def contact(cam, path, frames=None, n=4, percent=25):
    """Quick stills of a shot (first/middle/last...) to check framing before a full render."""
    s = bpy.context.scene
    f0, f1 = shot(cam, frames)
    old = s.render.resolution_percentage
    s.render.resolution_percentage = percent
    outs = []
    for i in range(n):
        f = round(f0 + (f1 - f0) * i / max(1, n - 1))
        s.frame_set(f)
        p = f"{os.path.splitext(path)[0]}_{f:04d}.png"
        s.render.filepath = p
        bpy.ops.render.render(write_still=True)
        outs.append(p)
    s.render.resolution_percentage = old
    return outs


def shots():
    """All shot cameras and their frame ranges (read from the cameras, so it works after reopening a .blend)."""
    out = {o.name: tuple(o["pk_frames"]) for o in bpy.data.objects if o.type == "CAMERA" and "pk_frames" in o}
    return dict(sorted(out.items(), key=lambda kv: kv[1][0]))


def check_cams(names=None, margin=0.35, every=2, ignore=("road", "street", "floor", "hills", "verge", "walk", "ceiling")):
    """Step through every shot (or `names`) and report frames where a camera is inside or within `margin`
    metres of an object's box: the smeared 'camera inside a car' frames. Cheap: no rendering.
    Also reports ('spin') when a camera's rotation jumps more than ~30 degrees between frames
    (an Euler wrap or a whip that motion blur turns into a smear).
    Returns [(camera, frame, object)], empty when clean."""
    s = bpy.context.scene
    cams = [o for o in bpy.data.objects if o.type == "CAMERA" and "pk_frames" in o and (not names or o.name in names)]
    meshes = [o for o in bpy.data.objects if o.type in ("MESH", "FONT") and not any(k in o.name for k in ignore)]
    hits = []
    for cam in cams:
        f0, f1 = cam["pk_frames"]
        seen = set()
        prev = None
        for f in range(f0, f1 + 1):
            s.frame_set(f)
            e = Vector(cam.rotation_euler)
            if prev is not None and max(abs(a - b) for a, b in zip(e, prev)) > 0.5:
                hits.append((cam.name, f, "spin"))
            prev = e
        top = cam
        while top.parent:
            top = top.parent
        carrier = set(top.children_recursive) if top is not cam else set()
        for f in range(f0, f1 + 1, every):
            s.frame_set(f)
            p = cam.matrix_world.translation
            for o in meshes:
                if o.name in seen or o in carrier:  # inserts ride on their vehicle on purpose
                    continue
                mw = o.matrix_world
                pts = [mw @ Vector(c) for c in o.bound_box]
                lo = Vector((min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts))) - Vector((margin,) * 3)
                hi = Vector((max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts))) + Vector((margin,) * 3)
                if lo.x <= p.x <= hi.x and lo.y <= p.y <= hi.y and lo.z <= p.z <= hi.z:
                    hits.append((cam.name, f, o.name)); seen.add(o.name)
    return hits
