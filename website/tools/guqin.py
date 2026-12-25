# SPDX-License-Identifier: GPL-3.0-only
"""The guqin of the website, built and rendered in Blender.

    pip install bpy                     (Blender 5.3 as a Python module, needs Python 3.13)
    python website/tools/guqin.py top   <folder>/top.png   3600 160
    python website/tools/guqin.py close <folder>/close.png 2560 110
    python website/tools/guqin.py book  <folder>/book.png  2400 90 <folder with the pages from pages.py>

The last two numbers are the width in pixels and the samples for each of them. Every picture takes a few minutes
on a processor with four cores. 300 pixels and 16 samples are enough for a look.
"""
import math
import os
import sys

import bpy
import mathutils
import numpy as np
from mathutils import Vector

view, out, W, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
PAGES = sys.argv[5] if len(sys.argv) > 5 else "."
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene


# units: 1 = 10 cm, x from the head end (0) to the tail (12), y>0 the side of the hui (far from the player)
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


BR, TAIL = 0.78, 11.92
LEN = TAIL - BR  # sounding length: bridge to dragon's gums
HUI = [1 / 8, 1 / 6, 1 / 5, 1 / 4, 1 / 3, 2 / 5, 1 / 2, 3 / 5, 2 / 3, 3 / 4, 4 / 5, 5 / 6, 7 / 8]


def hw(x):
    x = np.asarray(x, float)
    base = np.where(x < 3.0, 0.985, 0.985 - (x - 3.0) * (0.985 - 0.70) / 9.0)
    head = 0.885 + 0 * x
    w = head * (1 - ss(2.15, 3.0, x)) + base * ss(2.15, 3.0, x)
    w -= 0.135 * ss(1.02, 1.36, x) * (1 - ss(2.0, 2.75, x))  # neck
    a, b = BR + LEN * 0.592, BR + LEN * 0.792
    w -= 0.115 * ss(a, a + 0.26, x) * (1 - ss(b - 0.26, b, x))  # waist
    e = 0.10
    w = (
        w
        - e * (1 - np.sqrt(np.clip(1 - np.clip((e - x) / e, 0, 1) ** 2, 0, 1)))
        - e * (1 - np.sqrt(np.clip(1 - np.clip((x - (12 - e)) / e, 0, 1) ** 2, 0, 1)))
    )
    return w


def crown(x, y):
    "height of the lacquered top"
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    c = 0.185 - 0.03 * (x / 12)
    q = y
    return -c * q * q * 1.15 - 0.035 * (1 - ss(0, 1.2, x))


def mesh(name, co, faces, mat, smooth=True):
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(map(float, c)) for c in co], [], [tuple(map(int, f)) for f in faces])
    m.update()
    o = bpy.data.objects.new(name, m)
    S.collection.objects.link(o)
    m.materials.append(mat)
    if smooth:
        m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
    return o


def mat(name, color, rough=0.4, coat=0, coatr=0.06, metal=0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = coatr
    return m, m.node_tree, b


# ---- lacquer with the fine cross cracks of an old instrument
LAC, nt, b = mat("lacquer", (0.018, 0.008, 0.006), 0.32, 1, 0.07)
N = nt.nodes
L = nt.links


def node(t, **k):
    n = N.new(t)
    [setattr(n, a, v) for a, v in k.items()]
    return n


tc = node("ShaderNodeTexCoord")


def mapping(s, l=(0, 0, 0)):
    n = node("ShaderNodeMapping")
    n.inputs["Scale"].default_value = s
    n.inputs["Location"].default_value = l
    L.new(tc.outputs["Object"], n.inputs[0])
    return n


wob = node("ShaderNodeTexNoise")
wob.inputs["Scale"].default_value = 2.2
wob.inputs["Detail"].default_value = 5
L.new(tc.outputs["Object"], wob.inputs["Vector"])
mp = mapping((6.2, 0.42, 1))
mix = node("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
L.new(wob.outputs["Color"], mix.inputs[0])
mix.inputs[1].default_value = (1.1, 0.35, 0)
L.new(mp.outputs[0], mix.inputs[2])
vo = node("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
vo.inputs["Scale"].default_value = 1
L.new(mix.outputs[0], vo.inputs["Vector"])
cr = node("ShaderNodeMapRange")
cr.inputs["From Min"].default_value = 0
cr.inputs["From Max"].default_value = 0.014
L.new(vo.outputs["Distance"], cr.inputs[0])
grain = node("ShaderNodeTexNoise")
grain.inputs["Scale"].default_value = 1
grain.inputs["Detail"].default_value = 8
mg = mapping((1.2, 14, 1))
L.new(mg.outputs[0], grain.inputs["Vector"])
bump = node("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.09
bump.inputs["Distance"].default_value = 0.005
L.new(cr.outputs[0], bump.inputs["Height"])
bump2 = node("ShaderNodeBump")
bump2.inputs["Strength"].default_value = 0.05
bump2.inputs["Distance"].default_value = 0.02
L.new(grain.outputs["Fac"], bump2.inputs["Height"])
L.new(bump.outputs[0], bump2.inputs["Normal"])
L.new(bump2.outputs[0], b.inputs["Normal"])
L.new(bump2.outputs[0], b.inputs["Coat Normal"])
ramp = node("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.36
ramp.color_ramp.elements[0].color = (0.0105, 0.0062, 0.0055, 1)
ramp.color_ramp.elements[1].position = 0.72
ramp.color_ramp.elements[1].color = (0.060, 0.0155, 0.0085, 1)
big = node("ShaderNodeTexNoise")
big.inputs["Scale"].default_value = 0.55
big.inputs["Detail"].default_value = 7
big.inputs["Roughness"].default_value = 0.62
L.new(tc.outputs["Object"], big.inputs["Vector"])
L.new(big.outputs["Fac"], ramp.inputs[0])
L.new(ramp.outputs[0], b.inputs["Base Color"])
rr = node("ShaderNodeMapRange")
rr.inputs["To Min"].default_value = 0.05
rr.inputs["To Max"].default_value = 0.17
L.new(big.outputs["Fac"], rr.inputs[0])
L.new(rr.outputs[0], b.inputs["Coat Roughness"])
WOOD, wt, wb = mat("rosewood", (0.030, 0.010, 0.006), 0.38, 0.6, 0.18)
w1 = wt.nodes.new("ShaderNodeTexNoise")
w1.inputs["Scale"].default_value = 3
w1.inputs["Detail"].default_value = 9
wm = wt.nodes.new("ShaderNodeMapping")
wm.inputs["Scale"].default_value = (9, 1.2, 4)
wc = wt.nodes.new("ShaderNodeTexCoord")
wr = wt.nodes.new("ShaderNodeValToRGB")
wr.color_ramp.elements[0].position = 0.35
wr.color_ramp.elements[0].color = (0.010, 0.0035, 0.0025, 1)
wr.color_ramp.elements[1].position = 0.7
wr.color_ramp.elements[1].color = (0.085, 0.026, 0.012, 1)
wt.links.new(wc.outputs["Object"], wm.inputs[0])
wt.links.new(wm.outputs[0], w1.inputs["Vector"])
wt.links.new(w1.outputs["Fac"], wr.inputs[0])
wt.links.new(wr.outputs[0], wb.inputs["Base Color"])
PEARL, pt, pb = mat("pearl", (0.8, 0.82, 0.78), 0.18, 1, 0.03)
pb.inputs["Metallic"].default_value = 0.25
p1 = pt.nodes.new("ShaderNodeTexNoise")
p1.inputs["Scale"].default_value = 9
p1.inputs["Detail"].default_value = 3
p1.inputs["Distortion"].default_value = 1.4
pr = pt.nodes.new("ShaderNodeValToRGB")
pc = pt.nodes.new("ShaderNodeTexCoord")
pt.links.new(pc.outputs["Object"], p1.inputs["Vector"])
e = pr.color_ramp.elements
e[0].position = 0.3
e[0].color = (0.62, 0.80, 0.78, 1)
e[1].position = 0.72
e[1].color = (0.93, 0.80, 0.80, 1)
q = pr.color_ramp.elements.new(0.5)
q.color = (0.93, 0.95, 0.90, 1)
pt.links.new(p1.outputs["Fac"], pr.inputs[0])
pt.links.new(pr.outputs[0], pb.inputs["Base Color"])
SILK, st, sb = mat("silk", (0.74, 0.60, 0.38), 0.42, 0.25, 0.3)
CORD, ct, cb = mat("cord", (0.42, 0.020, 0.012), 0.75)
cb.inputs["Sheen Weight"].default_value = 0.5
# ---- body
nx, ny = 1500, 72
xs = np.unique(np.r_[np.linspace(0, 12, nx), np.linspace(0, 0.12, 24), np.linspace(11.88, 12, 24)])
vs = np.linspace(-1, 1, ny)
E = 0.045
co = []
faces = []
rows = []
HW = hw(xs)
prof = []  # y as part of the half width, and height under the crown: a rounded edge, then the wall
for v in vs:
    prof.append((v, 0, 0))
R = np.linspace(0, math.pi / 2, 9)[1:]
right = [(1, E * math.sin(a), E * (1 - math.cos(a))) for a in R] + [(1, E, 0.44)]
P = [(-1, -dx, dz) for _, dx, dz in right[::-1]] + prof + right
n = len(P)
for x, h in zip(xs, HW):
    for s, dx, dz in P:
        y = s * (h - E) + dx
        co.append((x, y, float(crown(x, s * (h - E))) - dz))
for i in range(len(xs) - 1):
    for j in range(n - 1):
        a = i * n + j
        faces.append((a, a + 1, a + n + 1, a + n))
faces.append(tuple(range(n)))
faces.append(tuple(range((len(xs) - 1) * n + n - 1, (len(xs) - 1) * n - 1, -1)))
mesh("body", co, faces, LAC)


# raised pieces that follow the top
def slab(name, poly, h, m, bev=0.015, lift=0):
    "a flat piece with this outline (x,y), h high, on the top"
    import bmesh

    bm = bmesh.new()
    lo = [bm.verts.new((x, y, float(crown(x, y)) - 0.02)) for x, y in poly]
    f = bm.faces.new(lo)
    ret = bmesh.ops.extrude_face_region(bm, geom=[f])
    up = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in up:
        v.co.z += h + 0.02 + lift
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    o = bpy.data.objects.new(name, me)
    S.collection.objects.link(o)
    me.materials.append(m)
    k = o.modifiers.new("b", "BEVEL")
    k.width = bev
    k.segments = 4
    k.limit_method = "ANGLE"
    k.angle_limit = 0.9
    k.harden_normals = False
    for p in me.polygons:
        p.use_smooth = False
    return o


def bar(name, x0, x1, w, h, m, bev):
    yy = np.linspace(-w, w, 41)
    xx = np.linspace(x0, x1, 3)
    co = []
    fa = []
    for k in (0, 1):
        for x in xx:
            for y in yy:
                co.append((x, y, float(crown(x, y)) + (h if k else -0.03)))
    a = lambda k, i, j: k * 3 * 41 + i * 41 + j
    for i in range(2):
        for j in range(40):
            fa.append((a(1, i, j), a(1, i + 1, j), a(1, i + 1, j + 1), a(1, i, j + 1)))
            fa.append((a(0, i, j), a(0, i, j + 1), a(0, i + 1, j + 1), a(0, i + 1, j)))
    for j in range(40):
        fa.append((a(0, 0, j), a(1, 0, j), a(1, 0, j + 1), a(0, 0, j + 1)))
        fa.append((a(0, 2, j), a(0, 2, j + 1), a(1, 2, j + 1), a(1, 2, j)))
    for i in range(2):
        fa.append((a(0, i, 0), a(0, i + 1, 0), a(1, i + 1, 0), a(1, i, 0)))
        fa.append((a(0, i, 40), a(1, i, 40), a(1, i + 1, 40), a(0, i + 1, 40)))
    o = mesh(name, co, fa, m, False)
    k = o.modifiers.new("b", "BEVEL")
    k.width = bev
    k.segments = 4
    k.limit_method = "ANGLE"
    k.angle_limit = 0.9
    return o


bar("bridge", BR - 0.13, BR, 0.80, 0.165, WOOD, 0.03)
bar("chenglu", 0.36, BR - 0.14, 0.80, 0.022, WOOD, 0.006)
def tailpiece(sg):
    h = lambda x: float(hw(x))
    outer = [(x, sg * (h(x) - 0.012)) for x in np.linspace(10.92, 11.985, 60)]
    inner = [(11.985, sg * 0.27), (11.55, sg * 0.27)]
    a = [(11.55 - 0.17 * math.sin(t), sg * (0.27 + 0.17 - 0.17 * math.cos(t))) for t in np.linspace(0, math.pi / 2, 10)]
    c = [(11.38 - 0.10 * (1 - math.cos(t)), sg * (0.44 + 0.10 * math.sin(t))) for t in np.linspace(0, math.pi / 2, 8)]
    poly = outer + inner + a + c + [(11.10, sg * 0.545), (10.98, sg * 0.60)]
    return poly if sg > 0 else poly[::-1]


for sg in (1, -1):
    slab(f"crown{sg}", tailpiece(sg), 0.035, WOOD, 0.012)
slab(
    "gums",
    [(11.86, y) for y in np.linspace(-0.25, 0.25, 15)] + [(12.0, y) for y in np.linspace(0.25, -0.25, 15)],
    0.052,
    WOOD,
    0.02,
)


# ---- strings
def ys(i, x):
    "string i (0 is the first and farthest) across, at x"
    a = 0.575 - i * 1.15 / 6
    c = 0.195 - i * 0.39 / 6
    t = (x - BR) / LEN
    return a + (c - a) * t


def zs(i, x):
    z0 = float(crown(BR, ys(i, BR))) + 0.165
    z1 = float(crown(TAIL, ys(i, TAIL))) + 0.058
    t = (x - BR) / LEN
    return z0 + (z1 - z0) * t


RAD = [0.0092, 0.0086, 0.0080, 0.0074, 0.0068, 0.0060, 0.0054]


def tube(name, pts, r, m, res=6):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*map(float, q), 1)
    cu.bevel_depth = r
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu)
    S.collection.objects.link(o)
    cu.materials.append(m)
    return o


def ball(p, r, m, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=24, ring_count=16)
    o = bpy.context.object
    o.scale = sc
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


for i in range(7):
    y0 = ys(i, BR)
    r = RAD[i]
    zt = zs(i, BR) + r
    pts = (
        [(BR - 0.115, y0, zt - 0.004), (BR - 0.05, y0, zt)]
        + [(x, ys(i, x), zs(i, x) + r) for x in np.linspace(BR, TAIL + 0.03, 40)]
        + [(12.0, ys(i, 12.0), zs(i, TAIL) - 0.004), (12.03, ys(i, 12.03), zs(i, TAIL) - 0.06)]
    )
    tube(f"s{i}", pts, r, SILK)
    # the knot on the bridge, and the twisted cord from its hole
    ball((BR - 0.135, y0, zt + 0.004), 0.027, SILK, (1, 0.9, 0.85))
    hx = 0.50
    hz = float(crown(hx, y0)) + 0.024
    for k in (0, 1):
        P = []
        for t in np.linspace(0, 1, 40):
            x = hx + (BR - 0.135 - hx) * t
            z = hz - 0.02 + (zt - hz + 0.02) * (t**0.8)
            a = t * math.pi * 9 + k * math.pi
            P.append((x, y0 + 0.011 * math.cos(a), z + 0.011 * math.sin(a)))
        tube(f"c{i}{k}", P, 0.0125, CORD, 4)
    bpy.ops.mesh.primitive_torus_add(location=(hx, y0, hz), major_radius=0.026, minor_radius=0.007)
    o = bpy.context.object
    o.data.materials.append(WOOD)
    bpy.ops.object.shade_smooth()
# ---- hui
SZ = [0.026, 0.029, 0.032, 0.036, 0.040, 0.044, 0.056, 0.044, 0.040, 0.036, 0.032, 0.029, 0.026]
for h, r in zip(HUI, SZ):
    x = BR + LEN * h
    y = ys(0, x) + 0.155
    z = float(crown(x, y))
    r *= 1.12
    ny_ = -2 * (0.185 - 0.03 * (x / 12)) * 1.15 * y
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.008, location=(x, y, z + 0.0005), vertices=64)
    o = bpy.context.object
    o.rotation_euler = (math.atan(ny_), 0, 0)
    o.data.materials.append(PEARL)
    k = o.modifiers.new("b", "BEVEL")
    k.width = 0.0025
    k.segments = 3
# ---- the head belongs on the right of the player: mirror the whole instrument
root = bpy.data.objects.new("root", None)
S.collection.objects.link(root)
for o in list(S.collection.objects):
    if o is not root and o.parent is None:
        o.parent = root
root.scale = (-1, 1, 1)
root.location = (12, 0, 0)


# ---- light and camera
def area(loc, rot, size, power, color=(1, 1, 1), sy=None):
    l = bpy.data.lights.new("a", "AREA")
    l.shape = "RECTANGLE"
    l.size = size
    l.size_y = sy or size
    l.energy = power
    l.color = color
    o = bpy.data.objects.new("a", l)
    o.location = loc
    o.rotation_euler = rot
    S.collection.objects.link(o)
    return o


def aim(o, t):
    o.rotation_euler = (Vector(t) - o.location).to_track_quat("-Z", "Y").to_euler()


world = bpy.data.worlds.new("w")
S.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
cam = bpy.data.cameras.new("c")
co_ = bpy.data.objects.new("c", cam)
S.collection.objects.link(co_)
S.camera = co_
S.render.engine = "CYCLES"
C = S.cycles
C.device = "CPU"
C.samples = SPP
C.use_denoising = True
C.denoiser = "OPENIMAGEDENOISE"
C.max_bounces = 6
C.use_adaptive_sampling = True
C.adaptive_threshold = 0.02
S.view_settings.view_transform = "AgX"
S.render.image_settings.file_format = "PNG"
S.render.image_settings.color_depth = "8"
if view == "top":
    # as the player sees it: head on the right, first string at the top. Camera above, x mirrored by turning it round
    cam.type = "ORTHO"
    H = 2.36
    cam.ortho_scale = 12.5
    co_.location = (6, 0, 20)
    co_.rotation_euler = (0, 0, 0)
    # after a half turn the hui would be at the bottom: so turn the instrument, not the page
    S.render.resolution_x = W
    S.render.resolution_y = round(W * H / 12.5)
    S.render.film_transparent = True
    bg.inputs[0].default_value = (0.8, 0.86, 1, 1)
    bg.inputs[1].default_value = 0.35
    a = area((6, 5.0, 5.8), (0, 0, 0), 15, 1150, (1, 0.97, 0.93), 1.4)
    aim(a, (6, 0.2, 0))
    a = area((6, -6, 3.6), (0, 0, 0), 14, 380, (0.86, 0.92, 1), 1.2)
    aim(a, (6, 0, 0))
    a = area((-4, 2, 5), (0, 0, 0), 3, 260, (1, 0.95, 0.88))
    aim(a, (3, 0, 0))
elif view == "close":
    cam.lens = 58
    co_.location = (2.9, -2.75, 1.75)
    t = Vector((6.35, 0.16, -0.05))
    aim(co_, t)
    cam.dof.use_dof = True
    cam.dof.focus_distance = (Vector((5.65, 0.5, 0)) - co_.location).length
    cam.dof.aperture_fstop = 1.1
    S.render.resolution_x = W
    S.render.resolution_y = round(W * 0.5625)
    bg.inputs[0].default_value = (0.5, 0.6, 0.8, 1)
    bg.inputs[1].default_value = 0.05
    a = area((11, 6.0, 4.6), (0, 0, 0), 9, 330, (1, 0.92, 0.82), 1.0)
    aim(a, (6.5, 0, 0))
    a.visible_camera = False
    a = area((5.5, 0.5, 5), (0, 0, 0), 7, 190, (1, 0.95, 0.9), 0.5)
    aim(a, (6, 0, 0))
    a = area((-1, -5, 3), (0, 0, 0), 3, 120, (0.78, 0.87, 1))
    aim(a, (5, 0, 0))
    bpy.ops.mesh.primitive_plane_add(size=80, location=(6, 0, -0.62))
    g, _, gb = mat("table", (0.006, 0.0055, 0.0055), 0.8)
    bpy.context.object.data.materials.append(g)
elif view == "book":
    T = -0.62

    def tex(name, file):
        m, t, p = mat(name, (1, 1, 1), 0.92)
        i = t.nodes.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(file)
        u = t.nodes.new("ShaderNodeUVMap")
        t.links.new(u.outputs[0], i.inputs[0])
        t.links.new(i.outputs[0], p.inputs["Base Color"])
        return m

    EDGE, et, eb = mat("edges", (0.66, 0.57, 0.42), 0.95)
    wv = et.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 38
    wv.inputs["Distortion"].default_value = 0.6
    er = et.nodes.new("ShaderNodeValToRGB")
    er.color_ramp.elements[0].color = (0.34, 0.27, 0.18, 1)
    er.color_ramp.elements[1].color = (0.74, 0.65, 0.49, 1)
    ec = et.nodes.new("ShaderNodeTexCoord")
    et.links.new(ec.outputs["Object"], wv.inputs["Vector"])
    et.links.new(wv.outputs["Fac"], er.inputs[0])
    et.links.new(er.outputs[0], eb.inputs["Base Color"])
    COVER, _, _ = mat("cover", (0.012, 0.026, 0.060), 0.85)
    PW_, PH = 1.18, 1.77

    M = mathutils.Matrix.Translation((6.12, -2.32, T)) @ mathutils.Matrix.Rotation(math.radians(5), 4, "Z")
    for sg, f in ((-1, "leafL"), (1, "leafR")):
        thick = 0.085 if sg < 0 else 0.15
        ux = np.linspace(0, 1, 90) ** 1.4
        zz = (
            thick * (1 - np.exp(-ux * PW_ / 0.055))
            + 0.055 * np.exp(-(((ux * PW_ - 0.26) / 0.20) ** 2)) * (1 - np.exp(-ux * PW_ / 0.05))
            - 0.012 * ux
        )
        arc = np.r_[0, np.cumsum(np.hypot(np.diff(ux * PW_), np.diff(zz)))]
        arc /= arc[-1]
        yy = np.linspace(-PH / 2, PH / 2, 40)
        co = []
        fa = []
        for i, u in enumerate(ux):
            for y in yy:
                co.append((sg * u * PW_, y, zz[i] + 0.02))
        for i in range(89):
            for j in range(39):
                a = i * 40 + j
                fa.append((a, a + 40, a + 41, a + 1) if sg > 0 else (a, a + 1, a + 41, a + 40))
        m = tex(f, os.path.join(os.path.abspath(PAGES), f"{f}.jpg"))
        o = mesh(f, co, fa, m)
        o.matrix_world = M
        uv = o.data.uv_layers.new(name="UVMap")
        for l in o.data.loops:
            k = l.vertex_index
            uu = arc[k // 40]
            uv.data[l.index].uv = (uu if sg > 0 else 1 - uu, (k % 40) / 39)
        co = []
        fa = []  # the cut edges of the pages below
        rim = (
            [(sg * u * PW_, -PH / 2, z) for u, z in zip(ux, zz)]
            + [(sg * PW_, y, zz[-1]) for y in yy]
            + [(sg * u * PW_, PH / 2, z) for u, z in list(zip(ux, zz))[::-1]]
        )
        for x, y, z in rim:
            co += [(x, y, z + 0.02), (x, y, 0.012)]
        for i in range(len(rim) - 1):
            a = 2 * i
            fa.append((a, a + 1, a + 3, a + 2))
        o = mesh("rim", co, fa, EDGE, False)
        o.matrix_world = M
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.matrix_world = (
            M
            @ mathutils.Matrix.Translation((sg * (PW_ + 0.02) / 2, 0, 0.006))
            @ mathutils.Matrix.Diagonal((PW_ + 0.03, PH + 0.05, 0.012, 1))
        )
        o.data.materials.append(COVER)
    # a brush beside it
    BAM, bt, bb = mat("bamboo", (0.30, 0.13, 0.045), 0.35, 0.4, 0.2)
    HAIR, _, _ = mat("hair", (0.012, 0.010, 0.009), 0.55)
    HORN, _, _ = mat("horn", (0.02, 0.014, 0.01), 0.25, 0.6)

    def lathe(prof, m, M2):
        co = []
        fa = []
        n = 40
        for x, r in prof:
            for k in range(n):
                a = 2 * math.pi * k / n
                co.append((x, r * math.cos(a), r * math.sin(a)))
        for i in range(len(prof) - 1):
            for k in range(n):
                fa.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
        o = mesh("l", co, fa, m)
        o.matrix_world = M2

    B = mathutils.Matrix.Translation((7.78, -3.25, T + 0.062)) @ mathutils.Matrix.Rotation(math.radians(74), 4, "Z")
    lathe([(0, 0), (0, 0.044), (0.02, 0.05), (1.75, 0.05), (1.77, 0.044), (1.77, 0)], BAM, B)
    lathe([(1.74, 0.052), (1.76, 0.060), (1.86, 0.060), (1.88, 0.055)], HORN, B)
    lathe([(1.86, 0.050), (1.93, 0.060), (2.02, 0.058), (2.14, 0.043), (2.24, 0.022), (2.31, 0.006), (2.33, 0)], HAIR, B)
    # the table
    bpy.ops.mesh.primitive_plane_add(size=60, location=(6, 0, T))
    TB, tt, tb = mat("desk", (0.05, 0.02, 0.01), 0.55, 0.12, 0.35)
    bpy.context.object.data.materials.append(TB)
    q1 = tt.nodes.new("ShaderNodeTexNoise")
    q1.inputs["Scale"].default_value = 1
    q1.inputs["Detail"].default_value = 9
    q1.inputs["Distortion"].default_value = 0.5
    q2 = tt.nodes.new("ShaderNodeMapping")
    q2.inputs["Scale"].default_value = (0.35, 7, 1)
    q3 = tt.nodes.new("ShaderNodeTexCoord")
    q4 = tt.nodes.new("ShaderNodeValToRGB")
    q4.color_ramp.elements[0].position = 0.32
    q4.color_ramp.elements[0].color = (0.022, 0.0095, 0.0055, 1)
    q4.color_ramp.elements[1].position = 0.74
    q4.color_ramp.elements[1].color = (0.115, 0.049, 0.024, 1)
    tt.links.new(q3.outputs["Object"], q2.inputs[0])
    tt.links.new(q2.outputs[0], q1.inputs["Vector"])
    tt.links.new(q1.outputs["Fac"], q4.inputs[0])
    tt.links.new(q4.outputs[0], tb.inputs["Base Color"])
    cam.lens = 47
    co_.location = (6.45, -6.1, 4.9)
    aim(co_, Vector((6.42, -1.52, -0.40)))
    cam.dof.use_dof = True
    cam.dof.focus_distance = (Vector((6.1, -2.4, T + 0.1)) - co_.location).length
    cam.dof.aperture_fstop = 1.6
    S.render.resolution_x = W
    S.render.resolution_y = round(W * 0.6)
    bg.inputs[0].default_value = (0.7, 0.8, 1, 1)
    bg.inputs[1].default_value = 0.12
    a = area((0.4, -1.2, 5.0), (0, 0, 0), 3.0, 900, (1, 0.92, 0.80), 2.4)
    aim(a, (6, -2, -0.5))
    a = area((9, 5.5, 5), (0, 0, 0), 7, 300, (0.86, 0.92, 1), 1.2)
    aim(a, (6, -0.5, 0))
S.render.filepath = out
bpy.ops.render.render(write_still=True)
