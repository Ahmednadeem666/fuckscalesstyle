"""cutkit: the Blender library for 3D "how X becomes Y" cutaway shorts.

The ground is a big block whose FRONT FACE is a clean cut through the soil, so the camera sees the surface world
(trees, bamboo, people) on top and everything underground (shafts, tunnels, rooms) in cross-section below.
Digging = cutter shapes (boolean) that grow over time. Lamps, smoke, water, arrows and labels explain it.

    import sys, importlib; sys.path.insert(0, r"K/blender")
    import scamkit as sk, cutkit as ck; sk = importlib.reload(sk); ck = importlib.reload(ck)
    sk.new_scene(fps=24)
    g = ck.ground(soil="laterite")              # the cut block + sky + sun
    ck.forest(g, density=1.0)                  # trees + bamboo behind the cut
    shaft = ck.dig(g, "shaft", (0, 1.2), depth=3.0, size=0.8, f0=30, f1=70)        # grows down
    tun = ck.dig(g, "tunnel", (0, 1.2, -3.0), to=(6, 1.2, -3.0), size=(0.9, 1.0), f0=80, f1=140)
    room = ck.dig(g, "room", (6.5, 1.4, -3.2), size=(2.4, 2.0, 1.6), f0=150, f1=190)
    ck.lamp((6.5, 1.0, -2.6), f_on=195)
    sk.shot("s01", 1, 60, *ck.cut_view(x=0, z=-1.0, dist=7, up=1.5), lens=35)

Coordinates: x along the cut, y INTO the ground away from the camera (front face at y=0), z up (surface at z=0).
API reference: references/blender.md
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
import scamkit as sk

SOILS = {  # face colour, darker strata, topsoil band, grass top
    "laterite": ("#A4482A", "#7E3420", "#6B4A2A", "#7B7A3A"),
    "loam":     ("#7A5636", "#5C3F27", "#4A3622", "#5E7A32"),
    "sand":     ("#C9A16B", "#A8834F", "#8B6E45", "#A9A05A"),
    "clay":     ("#9C6B4E", "#7C5139", "#5B4530", "#6E8A3C"),
    "chalk":    ("#D8D2C2", "#BDB5A2", "#6B5A3E", "#6F8F3E"),
}


def _nodes(m):
    m.use_nodes = True
    nt = m.node_tree
    return nt, nt.nodes, nt.links, nt.nodes["Principled BSDF"]


def soil_mat(name, base, dark, band, band_depth=0.6, grain=1.0, wall=False):
    """Procedural cut-soil: speckled grain, darker blotches, a topsoil band near z=0, slight bump."""
    m = bpy.data.materials.new(name)
    nt, n, L, b = _nodes(m)
    tc = n.new("ShaderNodeTexCoord")
    noi = n.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 1.4; noi.inputs["Detail"].default_value = 10
    vor = n.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 140 * grain
    L.new(tc.outputs["Object"], noi.inputs["Vector"]); L.new(tc.outputs["Object"], vor.inputs["Vector"])
    r1 = n.new("ShaderNodeValToRGB")
    r1.color_ramp.elements[0].position = 0.2; r1.color_ramp.elements[0].color = sk.hexrgb(dark)
    r1.color_ramp.elements[1].position = 0.62; r1.color_ramp.elements[1].color = sk.hexrgb(base)
    L.new(noi.outputs["Fac"], r1.inputs[0])
    # speckles
    sp = n.new("ShaderNodeMath"); sp.operation = "LESS_THAN"; sp.inputs[1].default_value = 0.14
    L.new(vor.outputs["Distance"], sp.inputs[0])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "DARKEN"
    mix.inputs["Factor"].default_value = 0.5
    L.new(r1.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = sk.hexrgb(dark)
    spf = n.new("ShaderNodeMath"); spf.operation = "MULTIPLY"; spf.inputs[1].default_value = 0.6
    L.new(sp.outputs[0], spf.inputs[0]); L.new(spf.outputs[0], mix.inputs["Factor"])
    col = mix.outputs[2]
    if not wall:  # topsoil band
        sep = n.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
        mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -band_depth; mr.inputs["From Max"].default_value = -band_depth * 0.6
        L.new(sep.outputs["Z"], mr.inputs[0])
        m2 = n.new("ShaderNodeMix"); m2.data_type = "RGBA"
        L.new(mr.outputs[0], m2.inputs["Factor"]); L.new(col, m2.inputs[6]); m2.inputs[7].default_value = sk.hexrgb(band)
        col = m2.outputs[2]
    else:
        dk = n.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"; dk.inputs["Factor"].default_value = 1.0
        L.new(col, dk.inputs[6]); dk.inputs[7].default_value = (0.62, 0.58, 0.55, 1); col = dk.outputs[2]
    L.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
    L.new(noi.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def grass_mat(name, color, litter="#8A6A3A"):
    m = bpy.data.materials.new(name)
    nt, n, L, b = _nodes(m)
    tc = n.new("ShaderNodeTexCoord")
    noi = n.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 0.6; noi.inputs["Detail"].default_value = 10
    L.new(tc.outputs["Object"], noi.inputs["Vector"])
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = sk.hexrgb(litter); r.color_ramp.elements[1].color = sk.hexrgb(color)
    r.color_ramp.elements[0].position = 0.4; r.color_ramp.elements[1].position = 0.62
    L.new(noi.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4
    n2 = n.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 40; L.new(tc.outputs["Object"], n2.inputs["Vector"])
    L.new(n2.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


class Ground:
    def __init__(self, block, cutters, wall, top, width, depth, height):
        self.block, self.cutters, self.wall, self.top = block, cutters, wall, top
        self.width, self.depth, self.height = width, depth, height


def ground(soil="laterite", width=80.0, depth=70.0, height=30.0, sky=("#5E86D6", "#EEF3F7"), sun=3.5, sun_dir=(-30, 48)):
    """Sky + sun + the cut ground block. Returns a Ground (pass it to dig/forest)."""
    s = bpy.context.scene
    base, dark, band, grass = SOILS.get(soil, SOILS["laterite"])
    # sky (reuse the stage sky, without its floor)
    sk.stage(sky_top=sky[0], sky_horizon=sky[1], sun=sun, sun_dir=sun_dir)
    fl = bpy.data.objects["floor"]; bpy.data.objects.remove(fl, do_unlink=True)
    bpy.ops.mesh.primitive_cube_add(size=1)
    blk = bpy.context.active_object; blk.name = "ground_block"
    blk.scale = (width, depth, height); blk.location = (0, depth / 2, -height / 2)
    bpy.ops.object.transform_apply(scale=True)
    face = soil_mat("soil_face", base, dark, band)
    top = grass_mat("ground_top", grass)
    wall = soil_mat("soil_wall", base, dark, band, wall=True)
    blk.data.materials.append(face); blk.data.materials.append(top)
    for p in blk.data.polygons:
        if p.normal.z > 0.9:
            p.material_index = 1
    # subdivide the top so a little displacement makes it feel like real ground
    coll = bpy.data.collections.new("cutters"); s.collection.children.link(coll)
    coll.hide_render = False
    bo = blk.modifiers.new("dig", "BOOLEAN"); bo.operation = "DIFFERENCE"; bo.operand_type = "COLLECTION"; bo.collection = coll
    bo.solver = "EXACT"
    # far ground so the horizon isn't the block edge
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, depth + 150, -0.02))
    far = bpy.context.active_object; far.name = "far_ground"; far.scale = (500, 300, 1); far.data.materials.append(top)
    return Ground(blk, coll, wall, top, width, depth, height)


def _cutter(g, name):
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    g.cutters.objects.link(o)
    o.display_type = "WIRE"; o.hide_render = True  # the boolean still uses it
    o.data.materials.append(g.wall)
    return o


def _box_mesh(o, sx, sy, sz, anchor):
    """Unit box sized sx, sy, sz with its origin at anchor: 'top' (grows down), 'start' (grows +x), 'center'."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    off = {"top": Vector((0, 0, -0.5)), "start": Vector((0.5, 0, 0)), "center": Vector((0, 0, 0)), "bottom": Vector((0, 0, 0.5))}[anchor]
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz)) + Vector((off.x * sx, off.y * sy, off.z * sz))
    bm.to_mesh(o.data); bm.free()


def dig(g, kind, at, to=None, depth=3.0, size=1.0, f0=1, f1=48, through_front=True, curve="ease"):
    """Carve a void that GROWS between f0 and f1.
    kind 'shaft': vertical from the surface at (x, y) down `depth` (size = width).
    kind 'tunnel': horizontal from at=(x, y, z) to to=(x2, y, z) (size = (height, width)); z is the floor height.
    kind 'room': box centred at (x, y, z_floor) with size (w, d, h); it opens up (scales from the middle).
    kind 'pit': like a room, for water traps (trapezoid feel by default).
    through_front=True extends the void through the cut face so the camera sees inside it."""
    o = _cutter(g, f"{kind}_{len(g.cutters.objects)}")
    front_pad = 1.0 if through_front else 0.0
    if kind == "shaft":
        x, y = at[0], at[1]
        w = size if not isinstance(size, (tuple, list)) else size[0]
        yd = y + w / 2 + front_pad if through_front else w
        _box_mesh(o, w, yd, depth + 0.4, "top")
        o.location = (x, (y + w / 2 - yd / 2) if through_front else y, 0.2)
        o.scale = (1, 1, 0.001); o.keyframe_insert("scale", frame=f0)
        o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f1)
    elif kind == "tunnel":
        a, b = Vector(at), Vector(to)
        h, w = (size, size) if not isinstance(size, (tuple, list)) else size
        L_ = (b - a).length
        yd = a.y + w / 2 + front_pad if through_front else w
        _box_mesh(o, L_, yd, h, "start")
        ang = math.atan2(b.y - a.y, b.x - a.x)
        o.rotation_euler = (0, 0, ang)
        o.location = (a.x, (a.y + w / 2 - yd / 2) if through_front else a.y, a.z + h / 2)
        o.scale = (0.001, 1, 1); o.keyframe_insert("scale", frame=f0)
        o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f1)
    elif kind in ("room", "pit"):
        x, y, z = at
        w, d, h = size
        yd = y + d / 2 + front_pad if through_front else d
        _box_mesh(o, w, yd, h, "bottom")
        if kind == "pit":
            bm = bmesh.new(); bm.from_mesh(o.data)
            for v in bm.verts:
                if v.co.z < 0.01:
                    v.co.x *= 0.6
            bm.to_mesh(o.data); bm.free()
        o.location = (x, (y + d / 2 - yd / 2) if through_front else y, z)
        o.scale = (0.001, 1, 0.001); o.keyframe_insert("scale", frame=f0)
        o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f1)
    else:
        raise ValueError(kind)
    if o.animation_data and o.animation_data.action:
        _ease(o, curve)
    return o


def _ease(o, curve):
    act = o.animation_data.action
    fcs = getattr(act, "fcurves", None)
    if fcs is None:  # Blender 5 layered actions
        try:
            fcs = [fc for layer in act.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
        except Exception:
            fcs = []
    for fc in fcs:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR" if curve == "linear" else "BEZIER"


def depth_cut(g, at, size):
    """A permanent void (no growth): a cave, an existing pipe. Same args as a room."""
    return dig(g, "room", at, size=size, f0=1, f1=2)

# ───────────────────────── the world on top ─────────────────────────

def _leaf_mat(color="#4E7A2E"):
    m = bpy.data.materials.get(f"leaf_{color}") or bpy.data.materials.new(f"leaf_{color}")
    nt, n, L, b = _nodes(m)
    tc = n.new("ShaderNodeTexCoord"); noi = n.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 9
    L.new(tc.outputs["Object"], noi.inputs["Vector"])
    r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = sk.hexrgb("#2F4F1B"); r.color_ramp.elements[1].color = sk.hexrgb(color)
    L.new(noi.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    b.inputs["Subsurface Weight"].default_value = 0.15
    return m


def tree_proto(name="tree", height=9.0, seed=1, leaf="#5A8A33", bark="#5B5148", spread=1.0):
    """One jungle tree (trunk + branches + clumpy canopy). Hidden prototype; place copies with forest()."""
    rnd = random.Random(seed)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    bm_ = sk.mat(f"bark_{name}", bark, rough=0.9)
    lm = _leaf_mat(leaf)

    def limb(p0, p1, r0, r1):
        cu = bpy.data.curves.new(f"{name}_limb", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.0; cu.bevel_resolution = 2
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(1)
        for i, (p, r) in enumerate(((p0, r0), (p1, r1))):
            bp = sp.bezier_points[i]; bp.co = p; bp.radius = r
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        o = bpy.data.objects.new(f"{name}_limb", cu); bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(bm_); o.parent = root
        return o

    lean = Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.4, 0.4), 0))
    top = Vector((0, 0, height)) + lean
    limb(Vector((0, 0, 0)), top, 0.28 * height / 9, 0.12)
    tips = [top]
    for i in range(rnd.randint(3, 5)):
        h = height * rnd.uniform(0.55, 0.85)
        a = rnd.uniform(0, 2 * math.pi)
        st = Vector((0, 0, h)) + lean * (h / height)
        en = st + Vector((math.cos(a) * 2.2 * spread, math.sin(a) * 2.2 * spread, rnd.uniform(0.8, 2.0)))
        limb(st, en, 0.1, 0.05)
        tips.append(en)
    for t in tips:
        for k in range(rnd.randint(2, 4)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rnd.uniform(0.9, 1.6) * spread,
                                                  location=t + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.6))))
            c = bpy.context.active_object; c.scale = (1, 1, 0.6); c.parent = root; c.data.materials.append(lm)
            for p in c.data.polygons:
                p.use_smooth = True
            d = c.modifiers.new("lumpy", "DISPLACE")
            tex = bpy.data.textures.get("lumps") or bpy.data.textures.new("lumps", "CLOUDS"); tex.noise_scale = 0.45
            d.texture = tex; d.strength = 0.5
    return root


def bamboo_proto(name="bamboo", height=8.0, stalks=9, seed=2):
    rnd = random.Random(seed)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    m = sk.mat("bamboo", "#8DB04A", rough=0.45); lm = _leaf_mat("#7DA640")
    for i in range(stalks):
        x, y = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6)
        h = height * rnd.uniform(0.75, 1.1); tilt = (rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), 0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.05, depth=h, location=(x, y, h / 2), rotation=tilt)
        c = bpy.context.active_object; c.parent = root; c.data.materials.append(m)
        for k in range(3):
            zz = h * (0.78 + 0.1 * k)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.45, location=(x + tilt[1] * zz + rnd.uniform(-0.3, 0.3), y - tilt[0] * zz + rnd.uniform(-0.3, 0.3), zz))
            l = bpy.context.active_object; l.scale = (1.3, 1.3, 0.45); l.parent = root; l.data.materials.append(lm)
    return root


def _instance(proto, loc, rot=0.0, scale=1.0):
    e = bpy.data.objects.new(f"{proto.name}_i", None)
    e.instance_type = "COLLECTION"
    coll = bpy.data.collections.get(f"P_{proto.name}")
    if coll is None:
        coll = bpy.data.collections.new(f"P_{proto.name}")
        for o in [proto] + list(proto.children_recursive):
            for c in o.users_collection:
                c.objects.unlink(o)
            coll.objects.link(o)
    e.instance_collection = coll
    bpy.context.scene.collection.objects.link(e)
    e.location = loc; e.rotation_euler[2] = rot; e.scale = (scale,) * 3
    return e


def forest(g, density=1.0, keep_clear=(), near=2.0, far=55.0, seed=5, bamboo=0.3):
    """Scatter trees and bamboo on the surface behind the cut. keep_clear = [(x, y, r), ...] spots to leave open
    (hole openings, where people stand)."""
    rnd = random.Random(seed)
    protos = [tree_proto(f"tree{i}", height=rnd.uniform(7, 11), seed=seed + i) for i in range(3)]
    bam = bamboo_proto("bamboo", seed=seed)
    n = int(70 * density)
    placed = []
    for i in range(n):
        for _ in range(20):
            y = near + (far - near) * (rnd.random() ** 1.6)
            x = rnd.uniform(-g.width / 2 + 2, g.width / 2 - 2) * (0.35 + 0.65 * y / far)
            if all((Vector((x, y)) - Vector((cx, cy))).length > cr for cx, cy, cr in keep_clear) and \
               all((Vector((x, y)) - p).length > 2.2 for p in placed):
                break
        placed.append(Vector((x, y)))
        if rnd.random() < bamboo:
            _instance(bam, (x, y, 0), rnd.uniform(0, 6.3), rnd.uniform(0.8, 1.2))
        else:
            _instance(rnd.choice(protos), (x, y, 0), rnd.uniform(0, 6.3), rnd.uniform(0.8, 1.25))
    return placed


def mound(at, r=0.6, h=0.9, color="#A0522D"):
    """A termite mound / dirt pile (spoil from digging)."""
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, depth=h, location=(at[0], at[1], h / 2))
    o = bpy.context.active_object; o.data.materials.append(sk.mat(f"mound_{color}", color, rough=0.95))
    d = o.modifiers.new("d", "DISPLACE"); tex = bpy.data.textures.get("lumps") or bpy.data.textures.new("lumps", "CLOUDS"); d.texture = tex; d.strength = 0.08
    return o


def pile(at, r=0.7, f0=1, f1=48):
    """A spoil pile that grows while digging."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(at[0], at[1], 0))
    o = bpy.context.active_object; o.data.materials.append(sk.mat("spoil", "#B5532E", rough=0.95)); o.scale = (1, 1, 0.45)
    for p in o.data.polygons:
        p.use_smooth = True
    o.scale = (0.01, 0.01, 0.01); o.keyframe_insert("scale", frame=f0)
    o.scale = (1, 1, 0.45); o.keyframe_insert("scale", frame=f1)
    return o

# ───────────────────────── the stuff underground ─────────────────────────

def lamp(at, f_on=1, color="#FFB35C", power=25, radius=0.06):
    """An oil lamp: tiny glowing bulb + warm point light, switches on at f_on (with a flicker)."""
    l = bpy.data.lights.new("lamp", "POINT"); l.energy = 0; l.color = sk.hexrgb(color)[:3]; l.shadow_soft_size = 0.1
    o = bpy.data.objects.new("lamp", l); bpy.context.scene.collection.objects.link(o); o.location = at
    for f, e in ((f_on - 1, 0), (f_on, power * 1.4), (f_on + 3, power * 0.8), (f_on + 6, power)):
        l.energy = e; l.keyframe_insert("energy", frame=max(1, f))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=at)
    b = bpy.context.active_object; b.data.materials.append(sk.mat(f"flame_{color}", color, emit=color, strength=30))
    sk.show(b, f_on, True)
    return o


def hatch(at, size=0.9, open_frames=None, f_in=None):
    """A wooden trapdoor with leaves on it, flush with the surface. open_frames=(f_open, f_close) to swing it."""
    pivot = bpy.data.objects.new("hatch", None); bpy.context.scene.collection.objects.link(pivot)
    pivot.location = (at[0] - size / 2, at[1], 0.02)
    bpy.ops.mesh.primitive_cube_add(size=1); d = bpy.context.active_object
    d.scale = (size, size, 0.05); d.location = (size / 2, 0, 0); d.parent = pivot
    d.data.materials.append(sk.mat("hatch_wood", "#7B5A36", rough=0.8))
    lm = _leaf_mat("#6E7A2E")
    rnd = random.Random(3)
    for i in range(14):
        bpy.ops.mesh.primitive_plane_add(size=0.14, location=(rnd.uniform(0.05, size - 0.05), rnd.uniform(-size / 2 + 0.05, size / 2 - 0.05), 0.03))
        lf = bpy.context.active_object; lf.rotation_euler[2] = rnd.uniform(0, 6.3); lf.scale = (1, 0.5, 1); lf.parent = pivot
        lf.data.materials.append(lm)
    if open_frames:
        fo, fc = open_frames
        for f, a in ((fo - 6, 0), (fo, -110), (fc, -110), (fc + 6, 0)):
            pivot.rotation_euler[1] = math.radians(a); pivot.keyframe_insert("rotation_euler", index=1, frame=max(1, f))
    if f_in:
        sk.show(pivot, f_in, True)
    return pivot


def crates(at, n=3, size=0.45, f_in=1):
    root = bpy.data.objects.new("crates", None); bpy.context.scene.collection.objects.link(root); root.location = at
    m = sk.mat("crate", "#C8B48A", rough=0.75)
    for i in range(n):
        bpy.ops.mesh.primitive_cube_add(size=size, location=(i * size * 1.08, 0, size / 2))
        c = bpy.context.active_object; c.parent = root; c.data.materials.append(m)
        b = c.modifiers.new("b", "BEVEL"); b.width = 0.02; b.segments = 2
    sk.show(root, f_in, True)
    return root


def hammock(a, b, sag=0.35, color="#B8A57A", f_in=1):
    cu = bpy.data.curves.new("hammock", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.02; cu.extrude = 0.0
    sp = cu.splines.new("POLY"); n = 16; sp.points.add(n - 1)
    A, B = Vector(a), Vector(b)
    for i in range(n):
        t = i / (n - 1)
        p = A.lerp(B, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new("hammock", cu); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(sk.mat("hammock", color, rough=0.85))
    # the cloth: a lofted strip under the cord
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=2, size=1)
    s = bpy.context.active_object; s.name = "hammock_cloth"
    for v in s.data.vertices:
        t = v.co.x + 0.5
        p = A.lerp(B, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        v.co = p + Vector((0, v.co.y * 0.55, 0))
    s.data.materials.append(sk.mat("hammock", color, rough=0.85))
    sk.show(o, f_in, True); sk.show(s, f_in, True)
    return o


def stove(at, f_on=1):
    """A clay stove with a pot and a fire glow (kitchen)."""
    bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.35, location=(at[0], at[1], at[2] + 0.175))
    c = bpy.context.active_object; c.data.materials.append(sk.mat("clay", "#8B5A3C", rough=0.9))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.22, location=(at[0], at[1], at[2] + 0.46))
    p = bpy.context.active_object; p.data.materials.append(sk.mat("pot", "#2B2B2B", rough=0.4, metal=0.6))
    fire = lamp((at[0], at[1] - 0.25, at[2] + 0.12), f_on=f_on, color="#FF7A2A", power=40, radius=0.09)
    return c


def water(at, size, f0=1, f1=48, color="#2F5D4A"):
    """Water filling a pit: a plane that rises from the bottom between f0 and f1. at = (x, y, z_bottom), size = (w, d, h)."""
    w, d, h = size
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object; o.name = "water"
    o.scale = (w * 0.98, d * 0.98 + 1.0, 1); o.location = (at[0], at[1] - 0.5, at[2])
    m = sk.mat(f"water_{color}", color, rough=0.08)
    m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.4
    o.data.materials.append(m)
    o.scale.z = 0.001; o.keyframe_insert("scale", frame=f0); o.keyframe_insert("location", frame=f0)
    o.scale.z = h; o.location.z = at[2] + h / 2; o.keyframe_insert("scale", frame=f1); o.keyframe_insert("location", frame=f1)
    sk.show(o, f0, True)
    return o


def _puff_mat(color, alpha):
    name = f"puff_{color}_{alpha:.2f}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; L = m.node_tree.links
    b = n["Principled BSDF"]; b.inputs["Base Color"].default_value = sk.hexrgb(color); b.inputs["Roughness"].default_value = 1.0
    tc = n.new("ShaderNodeTexCoord"); noi = n.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 2.2; noi.inputs["Detail"].default_value = 3
    L.new(tc.outputs["Object"], noi.inputs["Vector"])
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35   # soft edges: fade where the puff turns away
    inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(lw.outputs["Facing"], inv.inputs[1])
    mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; L.new(inv.outputs[0], mul.inputs[0]); L.new(noi.outputs["Fac"], mul.inputs[1])
    mul2 = n.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"; mul2.inputs[1].default_value = alpha * 1.6
    L.new(mul.outputs[0], mul2.inputs[0]); L.new(mul2.outputs[0], b.inputs["Alpha"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def smoke(at, size, f0=1, f1=48, density=1.0, color="#D8D8D8", f_out=None, rise=0.0, puffs=None, seed=1):
    """Cheap smoke: soft see-through puffs that bloom inside a box (centre at, size = (sx, sy, sz)) over f0..f1,
    drift upward by `rise` metres, and clear at f_out (optional). density 0..2 = how thick it looks.
    (Volumetric smoke looks similar but renders ~5x slower; use these.)"""
    rnd = random.Random(seed)
    sx, sy, sz = size
    n = puffs or max(4, int(sx * sz * 10))
    root = bpy.data.objects.new("smoke", None); bpy.context.scene.collection.objects.link(root); root.location = at
    m = _puff_mat(color, min(1.0, 0.35 * density))
    for i in range(n):
        r = min(sx, sz) * rnd.uniform(0.35, 0.6) + 0.08
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r,
                                              location=(rnd.uniform(-sx / 2, sx / 2) * 0.8, rnd.uniform(-sy / 2, sy / 2) * 0.6, rnd.uniform(-sz / 2, sz / 2) * 0.8))
        o = bpy.context.active_object; o.parent = root; o.data.materials.append(m); o.visible_shadow = False
        for p in o.data.polygons:
            p.use_smooth = True
        o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
        fi = f0 + int((f1 - f0) * i / n)
        o.scale = (0.05,) * 3; o.keyframe_insert("scale", frame=fi)
        o.scale = (1,) * 3; o.keyframe_insert("scale", frame=fi + 10)
        z0 = o.location.z; o.keyframe_insert("location", frame=fi)
        o.location.z = z0 + rise + rnd.uniform(0, 0.15); o.keyframe_insert("location", frame=(f_out or f1 + 48))
        if f_out:
            o.scale = (1,) * 3; o.keyframe_insert("scale", frame=f_out - 4)
            o.scale = (0.01,) * 3; o.keyframe_insert("scale", frame=f_out + 6)
    return root


def arrow(a, b, f0, f1, color="#FFFFFF", width=0.12, travel=True, f_off=None):
    """A flat white explainer arrow on the cut face from a to b (world points, y ~ -0.05), drawn on over f0..f1."""
    A, B = Vector(a), Vector(b)
    d = B - A; L_ = d.length
    bm = bmesh.new()
    hw, head = width / 2, width * 1.8
    pts = [(0, -hw), (L_ - head, -hw), (L_ - head, -head * 0.8), (L_, 0), (L_ - head, head * 0.8), (L_ - head, hw), (0, hw)]
    vs = [bm.verts.new((x, 0, y)) for x, y in pts]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("arrow"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("arrow", me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(sk.mat(f"arrow_{color}", color, emit=color, strength=1.5))
    ang = math.atan2(d.z, d.x)
    o.rotation_euler = (0, -ang, 0); o.location = A
    o.scale = (0.01, 1, 1); o.keyframe_insert("scale", frame=f0)
    o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f1)
    sk.show(o, f0, True)
    sk.show(o, f_off or f1 + 30, False)
    return o


def label(text, at, f0, f1=None, size=0.5, color="#FFD54A", face_cam=None):
    """Bold 3D text in the scene (e.g. '100+ KM'), pops in at f0."""
    cu = bpy.data.curves.new("label", "FONT"); cu.body = text; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.extrude = size * 0.04
    o = bpy.data.objects.new("label", cu); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(sk.mat(f"label_{color}", color, emit=color, strength=1.2))
    o.location = at; o.rotation_euler = (math.radians(90), 0, 0)
    if face_cam:
        c = o.constraints.new("TRACK_TO"); c.target = face_cam; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"
    o.scale = (0.01,) * 3; o.keyframe_insert("scale", frame=f0)
    o.scale = (1.15,) * 3; o.keyframe_insert("scale", frame=f0 + 4)
    o.scale = (1,) * 3; o.keyframe_insert("scale", frame=f0 + 7)
    sk.show(o, f0, True)
    if f1:
        sk.show(o, f1, False)
    return o


def shovel(name="shovel"):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=1.1, location=(0, 0, 0)); h = bpy.context.active_object; h.parent = root
    h.data.materials.append(sk.mat("handle", "#8B6B45", rough=0.7))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.65)); b = bpy.context.active_object; b.scale = (0.2, 0.02, 0.26); b.parent = root
    b.data.materials.append(sk.mat("steel", "#8A8F96", rough=0.35, metal=0.9))
    return root

# ───────────────────────── cameras ─────────────────────────

def cut_view(x=0.0, z=-1.5, dist=8.0, up=0.0, side=0.0):
    """The signature shot: straight at the cut face, a bit above so the surface world shows on top.
    Returns (pos, look) for sk.shot."""
    look = Vector((x, 0.5, z))
    pos = Vector((x + side, -dist, z + up))
    return pos, look


def surface_view(at, dist=5.0, height=1.7, angle=0.0):
    """Eye-level on the surface looking at a spot behind the cut (people, hatch)."""
    a = math.radians(angle)
    tgt = Vector((at[0], at[1], height * 0.6))
    return tgt + Vector((math.sin(a) * dist, -math.cos(a) * dist, height * 0.5)), tgt


def along(a, b, height=0.0):
    """Inside a tunnel looking along it (camera at a, looking at b). Points are tunnel-floor points."""
    A = Vector(a) + Vector((0, 0, 0.55 + height)); B = Vector(b) + Vector((0, 0, 0.55))
    return A, B


def aerial(x=0.0, height=35.0, back=-30.0, look_y=25.0):
    """Big pull-back over the whole cut (for the '100+ km' reveal)."""
    return Vector((x, back, height)), Vector((x, look_y, -3.0))
