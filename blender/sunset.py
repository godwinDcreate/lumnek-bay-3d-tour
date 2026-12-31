# Lumnek Bay concept render. Fictional building.
# Usage: blender -b --factory-startup -P sunset.py -- <assets> <out.png> <width> <samples>
import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix, noise

ASSETS, OUT, WIDTH, SAMPLES = sys.argv[sys.argv.index('--') + 1:][:4]
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
root = scene.collection

# ---------------- materials ----------------
def material(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m

def textured(name, key, scale, tint=(1, 1, 1), bump=0.6):
    m = material(name)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    co = nt.nodes.new('ShaderNodeNewGeometry')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(co.outputs['Position'], mp.inputs['Vector'])
    def img(tag, data):
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(f'{ASSETS}/{key}_{tag}.jpg', check_existing=True)
        if data:
            n.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
        return n
    mix = nt.nodes.new('ShaderNodeVectorMath')
    mix.operation = 'MULTIPLY'
    mix.inputs[1].default_value = tint
    nt.links.new(img('color', False).outputs['Color'], mix.inputs[0])
    nt.links.new(mix.outputs['Vector'], b.inputs['Base Color'])
    nt.links.new(img('rough', True).outputs['Color'], b.inputs['Roughness'])
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nm.inputs['Strength'].default_value = bump
    nt.links.new(img('normal', True).outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m

def thin_glass(name, tint, reflect=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = (*tint, 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = 0.015
    fr = nt.nodes.new('ShaderNodeFresnel')
    fr.inputs['IOR'].default_value = 1.5
    add = nt.nodes.new('ShaderNodeMath')
    add.operation = 'MULTIPLY_ADD'
    add.inputs[1].default_value = reflect
    add.inputs[2].default_value = 0.06
    add.use_clamp = True
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fr.outputs[0], add.inputs[0])
    nt.links.new(add.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m

def leaf(name, color):
    m = material(name, color, 0.55)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    out = nt.nodes['Material Output']
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent')  # light glows through the leaf
    tl.inputs['Color'].default_value = (color[0] * 3, color[1] * 2.6, color[2], 1)
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = 0.35
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(tl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m

stucco = material('stucco', (0.80, 0.75, 0.66), 0.62)
soffit = material('soffit', (0.33, 0.17, 0.075), 0.45)
timber = material('timber', (0.27, 0.13, 0.05), 0.5)
bronze = material('bronze', (0.12, 0.085, 0.05), 0.28, 1.0)
glass = thin_glass('glass', (0.62, 0.76, 0.78), 1.6)
rail = thin_glass('rail', (0.9, 0.97, 0.97), 0.8)
dark = material('core', (0.035, 0.03, 0.028), 0.8)
curtain = material('curtain', (0.75, 0.66, 0.52), 0.9, emit=(1.0, 0.62, 0.3), strength=0.8)
rooms = [material(f'room{i}', (0.45, 0.3, 0.18), 0.8, emit=(1.0, 0.55 + i * 0.04, 0.24 + i * 0.05), strength=s)
         for i, s in enumerate([4.5, 2.4, 1.1, 0.35, 0.03])]
lamp = material('lamp', (1, 0.8, 0.5), 0.5, emit=(1, 0.62, 0.3), strength=14)
sand = textured('sand', 'sand', 0.14, (1.05, 0.97, 0.85), 0.8)
grass = textured('grass', 'grass', 0.11, (0.42, 0.85, 0.3), 0.8)
deck = textured('deck', 'deck', 0.35, (1, 0.92, 0.82))
road = textured('road', 'road', 0.16, (0.8, 0.8, 0.82))
paving = material('paving', (0.55, 0.48, 0.38), 0.55)
white = material('white', (0.85, 0.83, 0.78), 0.35)
trunk = material('trunk', (0.16, 0.11, 0.065), 0.9)
leaves = [leaf('leaf_a', (0.05, 0.13, 0.025)), leaf('leaf_b', (0.09, 0.17, 0.03)), leaf('leaf_c', (0.03, 0.09, 0.022))]

# ---------------- geometry helpers ----------------
def obj(name, verts, faces, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    root.objects.link(o)
    return o

def bevel(o, w, seg=2):
    md = o.modifiers.new('bevel', 'BEVEL')
    md.width = w
    md.segments = seg
    md.limit_method = 'ANGLE'
    return o

def box(cx, cy, cz, sx, sy, sz, mat, rz=0.0, bev=0.0):
    x, y, z = sx / 2, sy / 2, sz / 2
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = obj('box', v, f, mat)
    o.location = (cx, cy, cz)
    o.rotation_euler.z = rz
    return bevel(o, bev) if bev else o

def cylinder(cx, cy, z0, r, h, mat, n=48, r2=None):
    r2 = r if r2 is None else r2
    v = [(math.cos(a) * r, math.sin(a) * r, 0) for a in (i / n * math.tau for i in range(n))]
    v += [(math.cos(a) * r2, math.sin(a) * r2, h) for a in (i / n * math.tau for i in range(n))]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    o = obj('cyl', v, f, mat)
    o.location = (cx, cy, z0)
    return o

# Outline of a rounded floor plate; `wave` ripples the edge so balconies swell in and out.
def outline(w, d, wave=0.0, phase=0.0, n=220):
    r = d / 2
    x = w / 2 - r
    total = 4 * x + math.tau * r
    pts = []
    for i in range(n):
        s = i / n * total
        if s < 2 * x:
            p, nm = (-x + s, -r), (0, -1)
        elif s < 2 * x + math.pi * r:
            a = (s - 2 * x) / r - math.pi / 2
            p, nm = (x + math.cos(a) * r, math.sin(a) * r), (math.cos(a), math.sin(a))
        elif s < 4 * x + math.pi * r:
            p, nm = (x - (s - 2 * x - math.pi * r), r), (0, 1)
        else:
            a = (s - 4 * x - math.pi * r) / r + math.pi / 2
            p, nm = (-x + math.cos(a) * r, math.sin(a) * r), (math.cos(a), math.sin(a))
        k = wave * math.sin(i / n * math.tau * 3 + phase)
        pts.append((p[0] + nm[0] * k, p[1] + nm[1] * k))
    return pts

def plate(pts, z0, h, mat, bev=0.05):
    n = len(pts)
    v = [(x, y, z0) for x, y in pts] + [(x, y, z0 + h) for x, y in pts]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    o = obj('plate', v, f, mat)
    return bevel(o, bev) if bev else o

def wall(pts, z0, h, mat):
    n = len(pts)
    v = [(x, y, z0) for x, y in pts] + [(x, y, z0 + h) for x, y in pts]
    return obj('wall', v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, True)

def tube(path, r, mat, closed=True, res=3):
    cu = bpy.data.curves.new('tube', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = res
    sp = cu.splines.new('POLY')
    sp.points.add(len(path) - 1)
    for p, co in zip(sp.points, path):
        p.co = (*co, 1)
    sp.use_cyclic_u = closed
    cu.materials.append(mat)
    o = bpy.data.objects.new('tube', cu)
    root.objects.link(o)
    return o

def instance(src, loc, rz=0.0, s=1.0):
    o = bpy.data.objects.new(src.name + '_i', src.data)
    root.objects.link(o)
    o.location = loc
    o.rotation_euler.z = rz
    o.scale = (s, s, s)
    return o

# ---------------- planting ----------------
def make_palm(name, height, lean):
    parts_v, parts_f, mats = [], [], []
    def add(verts, faces, mi):
        base = len(parts_v)
        parts_v.extend(verts)
        for f in faces:
            parts_f.append(tuple(base + i for i in f))
            mats.append(mi)
    # ringed, slightly curved trunk
    n, rows = 12, 40
    top = Vector((0, 0, 0))
    for r in range(rows + 1):
        t = r / rows
        c = Vector((lean * t * t, 0, height * t))
        rad = (0.2 - 0.09 * t) * (1.14 if r % 2 else 1.0)
        add([tuple(c + Vector((math.cos(i / n * math.tau) * rad, math.sin(i / n * math.tau) * rad, 0))) for i in range(n)], [], 0)
        top = c
    for r in range(rows):
        for i in range(n):
            a, b = r * n + i, r * n + (i + 1) % n
            parts_f.append((a, b, b + n, a + n))
            mats.append(0)
    # fronds: a drooping spine with many narrow leaflets
    for k in range(17):
        ang = k / 17 * math.tau + random.uniform(-0.2, 0.2)
        rise = random.uniform(-0.1, 1.05)
        length = random.uniform(2.8, 3.8)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        side = Vector((-d.y, d.x, 0))
        mi = 1 + k % 3
        prev = top
        for s in range(1, 33):
            t = s / 32
            p = top + d * (length * t) + Vector((0, 0, length * (rise * t - 0.85 * t * t)))
            add([tuple(prev + side * 0.02), tuple(prev - side * 0.02), tuple(p - side * 0.02), tuple(p + side * 0.02)], [(0, 1, 2, 3)], mi)
            ll = 0.95 * math.sin(math.pi * min(0.97, t * 0.85 + 0.1))
            tang = (p - prev).normalized()
            for sgn in (-1, 1):
                tip = p + side * sgn * ll * 0.75 + tang * ll * 0.55 + Vector((0, 0, -ll * random.uniform(0.25, 0.55)))
                mid = p.lerp(tip, 0.5) + Vector((0, 0, 0.07))
                add([tuple(p), tuple(mid + tang * 0.055), tuple(tip), tuple(mid - tang * 0.055)], [(0, 1, 2, 3)], mi)
            prev = p
    me = bpy.data.meshes.new(name)
    me.from_pydata(parts_v, [], parts_f)
    for m in [trunk] + leaves:
        me.materials.append(m)
    for p, mi in zip(me.polygons, mats):
        p.material_index = mi
    return bpy.data.objects.new(name, me)

def make_bush(name, mi, count=900):
    v, f = [], []
    for i in range(count):
        z = random.uniform(0.0, 1.0)
        a = random.uniform(0, math.tau)
        rr = math.sqrt(max(0, 1 - z * z)) * random.uniform(0.55, 1.05)
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, z * 0.8 * random.uniform(0.7, 1.1)))
        u = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
        w = u.orthogonal().normalized()
        b = len(v)
        v += [tuple(c + u * 0.12), tuple(c + w * 0.055), tuple(c - u * 0.12), tuple(c - w * 0.055)]
        f.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(leaves[mi])
    return bpy.data.objects.new(name, me)

palms = [make_palm(f'palm{i}', h, l) for i, (h, l) in enumerate([(7.5, 0.9), (9.0, -0.6), (6.2, 1.3), (8.2, 0.3)])]
bushes = [make_bush(f'bush{i}', i) for i in range(3)]
def palm(x, y, s=1.0):
    instance(random.choice(palms), (x, y, 0), random.uniform(0, math.tau), s * random.uniform(0.85, 1.1))
def bush(x, y, s=0.8, z=0.0):
    instance(random.choice(bushes), (x, y, z), random.uniform(0, math.tau), s * random.uniform(0.75, 1.2))

# ---------------- tower ----------------
FLOORS, FH, BASE = 12, 3.2, 6.0

# podium
plate(outline(46, 28), 0.0, 0.45, paving, 0.1)
wall(outline(36, 20, n=150), 0.45, 4.6, glass)
plate(outline(31, 15), 0.45, 0.04, deck, 0)
plate(outline(22, 8), 0.45, 4.6, rooms[1], 0)
for x, y in outline(36.1, 20.1, n=44):
    cylinder(x, y, 0.45, 0.09, 4.6, bronze, 10)
for x, y in outline(39, 23, n=22):
    cylinder(x, y, 0.45, 0.28, 4.6, stucco, 24)
plate(outline(41, 25, 0.5), 5.05, 0.75, stucco, 0.2)
plate(outline(40.2, 24.2, 0.5), 4.98, 0.07, soffit, 0)
for x, y in outline(38, 22, n=60):
    cylinder(x, y, 4.94, 0.09, 0.04, lamp, 10)
for x, y in outline(39.2, 23.2, n=130):
    bush(x, y, 0.6, 5.8)

for i in range(FLOORS):
    z = BASE + i * FH
    ph = i * 0.55
    slab = outline(30, 17, 1.0, ph)
    plate(slab, z, 0.34, stucco, 0.11)
    plate(outline(29.7, 16.7, 1.0, ph), z - 0.04, 0.04, soffit, 0)
    edge = outline(29.6, 16.6, 1.0, ph)
    wall(edge, z + 0.34, 1.05, rail)
    tube([(x, y, z + 1.42) for x, y in edge], 0.035, bronze)
    for x, y in edge[::5]:
        cylinder(x, y, z + 0.34, 0.022, 1.05, bronze, 6)
    # set-back glazing with frames
    pane = outline(25.6, 12.8, n=96)
    wall(pane, z + 0.34, FH - 0.38, glass)
    for x, y in pane[::2]:
        cylinder(x, y, z + 0.34, 0.035, FH - 0.38, bronze, 6)
    for zz in (z + 0.36, z + FH - 0.1):
        tube([(x, y, zz) for x, y in pane], 0.05, bronze)
    # rooms behind the glass: a back wall segment with its own light level, plus curtains
    core = outline(21.5, 8.8, n=72)
    for k in range(72):
        a, b = core[k], core[(k + 1) % 72]
        if k % 3 == 0:
            lvl = random.choices(rooms, weights=[1.5, 2.5, 3, 4, 4])[0]
        obj('back', [(*a, z + 0.34), (*b, z + 0.34), (*b, z + FH), (*a, z + FH)], [(0, 1, 2, 3)], lvl)
        if k % 6 == 0:  # partition wall
            o = pane[int(k / 72 * 96)]
            mx, my = (a[0] + o[0]) / 2, (a[1] + o[1]) / 2
            box(mx, my, z + 0.34 + (FH - 0.34) / 2, math.dist(a, o), 0.14, FH - 0.34, stucco, math.atan2(o[1] - a[1], o[0] - a[0]))
    for k in range(0, 96, 3):
        if random.random() < 0.45:
            a, b = pane[k], pane[(k + 1) % 96]
            a = (a[0] * 0.975, a[1] * 0.965)
            b = (b[0] * 0.975, b[1] * 0.965)
            obj('curtain', [(*a, z + 0.36), (*b, z + 0.36), (*b, z + FH - 0.1), (*a, z + FH - 0.1)], [(0, 1, 2, 3)], curtain)
    # balcony planters and furniture
    for x, y in edge[(i * 17) % 40::44]:
        bush(x * 0.955, y * 0.94, 0.55, z + 0.34)
    # timber fins
    for k in range(9):
        box(-8.6 + k * 0.34, -8.25, z + FH / 2 + 0.17, 0.11, 0.55, FH - 0.34, timber, bev=0.015)
        box(6.4 + k * 0.34, -8.25, z + FH / 2 + 0.17, 0.11, 0.55, FH - 0.34, timber, bev=0.015)

ztop = BASE + FLOORS * FH
plate(outline(30, 17, 1.0, FLOORS * 0.55), ztop, 0.45, stucco, 0.15)
wall(outline(21, 10, n=96), ztop + 0.45, 3.0, glass)
plate(outline(14, 5), ztop + 0.45, 3.0, rooms[1], 0)
for x, y in outline(21.05, 10.05, n=40):
    cylinder(x, y, ztop + 0.45, 0.05, 3.0, bronze, 8)
plate(outline(26, 14, 0.6, 1.0), ztop + 3.45, 0.4, stucco, 0.14)
for k in range(58):
    x = -11.4 + k * 0.4
    half = 6.4 if abs(x) < 7 else math.sqrt(max(0.5, 41 - (abs(x) - 7) ** 2 * 1.9))
    box(x, 0, ztop + 4.75, 0.14, half * 2, 0.34, timber, bev=0.02)
for x in (-9, -3, 3, 9):
    for y in (-4.5, 4.5):
        cylinder(x, y, ztop + 3.85, 0.1, 0.75, bronze, 10)
for x, y in outline(28, 15, n=34):
    bush(x, y, 0.7, ztop + 0.45)

# ---------------- grounds ----------------
def ground(name, x0, x1, y0, y1, nx, ny, mat, height):
    v = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0) for j in range(ny + 1) for i in range(nx + 1)]
    v = [(x, y, height(x, y)) for x, y, _ in v]
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
         for j in range(ny) for i in range(nx)]
    return obj(name, v, f, mat, True)

def fbm(x, y, s):
    return noise.fractal(Vector((x * s, y * s, 0.3)), 1.0, 2.0, 5)

ground('lawn', -62, 420, -200, 420, 240, 310, grass, lambda x, y: -0.06)
# beach slopes into the sea on the left, with rippled displacement
def beach_h(x, y):
    t = min(1, max(0, (-62 - x) / 36))
    return -0.06 - t * 1.6 + 0.12 * fbm(x, y, 0.22) * (1 - t * 0.5)
ground('beach', -110, -62, -200, 420, 96, 620, sand, beach_h)
water = material('water', (0.012, 0.055, 0.07), 0.04)
def sea_h(x, y):
    return -0.75 + 0.16 * noise.fractal(Vector((x * 0.09, y * 0.2, 0)), 1.0, 2.0, 4) + 0.1 * math.sin(x * 0.55 + 2 * fbm(x, y, 0.03))
ground('sea_near', -330, -80, -200, 300, 500, 700, water, sea_h)
ground('sea_far', -3000, -329, -1500, 2000, 60, 60, water, lambda x, y: -0.75)
ground('lawn_far', -62, 1600, -1500, -200, 60, 60, grass, lambda x, y: -0.1)
ground('lawn_east', 420, 1600, -200, 1200, 40, 40, grass, lambda x, y: -0.1)
ground('beach_far', -110, -62, -1500, -200, 40, 200, sand, lambda x, y: beach_h(x, y) - 0.03)
ground('sea_south', -330, -80, -1500, -200, 200, 500, water, sea_h)
# foam where the waves break
foam = material('foam', (0.8, 0.82, 0.82), 0.6)
for row, off in enumerate((-85.5, -92.0)):
    pts = [(off + 2.2 * fbm(row * 9.0, y, 0.05), y, -0.64) for y in range(-160, 300, 2)]
    tube(pts, 0.14 - row * 0.05, foam, closed=False, res=2)

# mountains inland
rock = material('mountain', (0.045, 0.075, 0.055), 0.95)
ground('mountains', -250, 800, 420, 760, 200, 90, rock,
       lambda x, y: max(-0.1, math.sin(math.pi * min(1, max(0, (y - 420) / 340))) * (42 + 62 * fbm(x, y, 0.006)) * min(1, max(0, (x + 250) / 260)) ** 1.5))

ground('hills_east', 420, 900, -900, 520, 90, 200, rock,
       lambda x, y: max(-0.2, math.sin(math.pi * min(1, max(0, (x - 420) / 480))) * (34 + 52 * fbm(x, y, 0.006)) * min(1, max(0, (y + 900) / 500))))
# road, lane marks, arrival court
box(270, -47, 0.0, 660, 8, 0.1, road)
for i in range(-12, 60):
    box(i * 4.6, -47, 0.06, 2.0, 0.16, 0.01, white)
cylinder(0, -27, -0.02, 12.5, 0.12, road, 96)
box(0, -40, 0.04, 8, 10, 0.1, road)
tube([(math.cos(a) * 12.6, -27 + math.sin(a) * 12.6, 0.12) for a in (i / 120 * math.tau for i in range(120))], 0.17, white)

# fountain
cylinder(0, -27, 0.1, 5.2, 0.6, white, 96)
pool_water = material('pool', (0.03, 0.34, 0.4), 0.03, emit=(0.02, 0.45, 0.55), strength=0.35)
cylinder(0, -27, 0.7, 4.75, 0.03, pool_water, 96)
tube([(math.cos(a) * 4.95, -27 + math.sin(a) * 4.95, 0.74) for a in (i / 96 * math.tau for i in range(96))], 0.22, white)
cylinder(0, -27, 0.7, 1.1, 0.8, white, 48, 0.8)
cylinder(0, -27, 1.5, 1.9, 0.16, white, 64)
drops = material('spray', (0.9, 0.95, 1.0), 0.2, emit=(1.0, 0.85, 0.65), strength=0.5)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.045)
dm = bpy.data.meshes.new('drop')
bm.to_mesh(dm)
bm.free()
dm.materials.append(drops)
drop = bpy.data.objects.new('drop', dm)
spray = []
for j in range(17):
    centre = j == 16
    a = j / 16 * math.tau
    for k in range(260 if centre else 90):
        t = random.random()
        if centre:
            p = (random.gauss(0, 0.03 + 0.35 * t * t), -27 + random.gauss(0, 0.03 + 0.35 * t * t), 1.6 + 3.4 * t)
        else:
            r = 3.9 - 2.4 * t
            p = (math.cos(a) * r + random.gauss(0, 0.04), -27 + math.sin(a) * r + random.gauss(0, 0.04), 0.75 + 5.6 * t * (1 - t) + 0.7 * t)
        spray.append((instance(drop, p, 0, random.uniform(0.5, 1.3)), centre, a, t, random.gauss(0, 1), random.gauss(0, 1)))

# resort pool and loungers, on the sea side
box(-40, -10, 0.05, 24, 36, 0.14, deck)
box(-40, -10, 0.14, 15, 26, 0.06, pool_water, bev=0.02)
for dx, dy, sx, sy in ((-7.7, 0, 0.5, 26.6), (7.7, 0, 0.5, 26.6), (0, 13.2, 15.9, 0.5), (0, -13.2, 15.9, 0.5)):
    box(-40 + dx, -10 + dy, 0.2, sx, sy, 0.14, white, bev=0.04)
cushion = material('cushion', (0.75, 0.68, 0.55), 0.85)
canopy = material('canopy', (0.55, 0.16, 0.07), 0.8)
for y in range(-21, 3, 4):
    for x in (-50.2, -29.8):
        box(x, y, 0.42, 2.3, 0.85, 0.18, timber, bev=0.04)
        box(x, y, 0.56, 2.2, 0.8, 0.14, cushion, bev=0.06)
    if (y + 21) % 8 == 0:
        cylinder(-52.5, y + 1.5, 0.1, 0.05, 2.6, bronze, 8)
        cylinder(-52.5, y + 1.5, 2.45, 1.8, 0.55, canopy, 10, 0.04)

# cars
paint = [material(f'paint{i}', c, 0.16, 0.7) for i, c in enumerate([(0.6, 0.6, 0.62), (0.015, 0.018, 0.025), (0.25, 0.02, 0.02)])]
tyre = material('tyre', (0.01, 0.01, 0.01), 0.7)
def car(x, y, rz, m):
    group = bpy.data.objects.new('car', None)
    root.objects.link(group)
    def side(profile, width, mat, bev):
        n = len(profile)
        v = [(px, -width / 2, pz) for px, pz in profile] + [(px, width / 2, pz) for px, pz in profile]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        f += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        o = bevel(obj('carpart', v, f, mat, True), bev, 4)
        o.parent = group
    side([(-2.3, 0.45), (2.25, 0.45), (2.35, 0.78), (1.95, 0.98), (0.95, 1.08), (-1.7, 1.12), (-2.3, 0.95)], 1.95, m, 0.16)
    side([(-1.55, 1.08), (0.95, 1.04), (0.25, 1.68), (-1.0, 1.7)], 1.72, dark, 0.12)
    side([(-1.02, 1.66), (0.27, 1.64), (0.1, 1.77), (-0.9, 1.78)], 1.66, m, 0.05)
    for wx in (-1.45, 1.45):
        for wy in (-0.93, 0.93):
            for r, th, mat in ((0.42, 0.28, tyre), (0.24, 0.3, white)):
                c = cylinder(0, 0, 0, r, th, mat, 32)
                c.rotation_euler.x = math.pi / 2
                c.location = (wx, wy + th / 2, 0.42)
                c.parent = group
    for wy in (-0.65, 0.65):
        hl = box(2.34, wy, 0.74, 0.05, 0.36, 0.1, lamp)
        hl.parent = group
    group.location = (x, y, 0.06)
    group.rotation_euler.z = rz
car(-8.6, -27.5, math.radians(96), paint[0])
car(8.8, -25.5, math.radians(-78), paint[1])
car(31, -45.2, math.radians(180), paint[2])

# planting
for x in (-21, -16, -11, 11, 16, 21):
    palm(x, -19 - abs(x) * 0.12)
for x in (-30, -18, -6.5, 7, 19, 32, 45, 58):
    palm(x + random.uniform(-1, 1), -41, 0.95)
for y in range(-34, 40, 7):
    palm(-56 + random.uniform(-2, 2), y, 1.05)
for x, y in [(-30, 10), (-27, -1), (28, -14), (33, 2), (30, 18), (-26, 24), (38, -24), (45, -8)]:
    palm(x, y)
for i in range(170):
    a = i / 170 * math.tau
    if abs(math.sin(a) + 1) > 0.09:
        bush(math.cos(a) * 14.2 + random.uniform(-0.4, 0.4), -27 + math.sin(a) * 14.2, 0.75)
for i in range(110):
    bush(random.uniform(14, 34), random.uniform(-36, -14), 1.0)
    bush(random.uniform(-27, -14), random.uniform(-38, -18), 0.9)
for x, y in outline(48, 30, n=130):
    bush(x, y, 0.9)
for i in range(520):
    x, y = random.uniform(-55, 260), random.uniform(-20, 400)
    if abs(x) < 30 and y < 30:
        continue
    if i % 3:
        bush(x, y, random.uniform(2.0, 4.5))
    else:
        palm(x, y, random.uniform(0.8, 1.3))
for i in range(260):
    bush(random.uniform(-58, 150), random.uniform(-90, -55), random.uniform(1.0, 2.6))
for i in range(1500):
    x, y = random.uniform(-55, 380), random.uniform(-520, -128)
    if i % 3:
        bush(x, y, random.uniform(2.0, 4.8))
    else:
        palm(x, y, random.uniform(0.8, 1.3))
for i in range(260):
    x, y = random.uniform(150, 400), random.uniform(-120, 60)
    if not -56 < y < -38:
        bush(x, y, random.uniform(2.0, 4.5)) if i % 3 else palm(x, y)

tufts = [make_bush(f'tuft{i}', i, 160) for i in range(3)]
for i in range(5200):
    x, y = random.uniform(-60, 90), random.uniform(-95, 70)
    if math.hypot(x, y + 27) < 15 or -52 < y < -42 or (-54 < x < -26 and -30 < y < 10) or (x / 25) ** 2 + (y / 16) ** 2 < 1:
        continue
    instance(random.choice(tufts), (x, y, -0.05), random.uniform(0, math.tau), random.uniform(0.25, 0.75))

# path lights
for i in range(40):
    a = i / 40 * math.tau
    x, y = math.cos(a) * 13.3, -27 + math.sin(a) * 13.3
    if y > -39:
        cylinder(x, y, 0, 0.06, 0.55, bronze, 8)
        cylinder(x, y, 0.55, 0.11, 0.12, lamp, 10)

# a flock of birds over the sea
bird = material('bird', (0.02, 0.02, 0.025), 0.9)
for i in range(46):
    c = Vector((-95 + random.gauss(0, 14), 110 + random.gauss(0, 22), 46 + random.gauss(0, 6)))
    s = random.uniform(0.6, 1.0)
    obj('bird', [tuple(c), tuple(c + Vector((-s, 0.25, random.uniform(0.1, 0.5)))), tuple(c + Vector((0, 0.3, 0))), tuple(c + Vector((s, 0.25, random.uniform(0.1, 0.5))))],
        [(0, 1, 2), (0, 2, 3)], bird)

# ---------------- sky, sun, camera ----------------
world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
nt = world.node_tree
env = nt.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(f'{ASSETS}/sky.hdr')
# find the sun in the sky photo so the lamp and the sky agree
W, H = env.image.size
px = env.image.pixels[:]
best = max(range(0, W * H, 3), key=lambda i: px[i * 4] + px[i * 4 + 1] + px[i * 4 + 2])
u = (best % W) / W
sun_az = math.pi - u * math.tau          # Blender's equirectangular convention
want_az = math.radians(205)              # low in the west, over the sea, slightly toward the camera
tc = nt.nodes.new('ShaderNodeTexCoord')
mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Rotation'].default_value.z = sun_az - want_az
bg = nt.nodes['Background']
bg.inputs['Strength'].default_value = 0.75
nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Generated'], sep.inputs[0])
ramp = nt.nodes.new('ShaderNodeValToRGB')
cr = ramp.color_ramp
cr.elements[0].position = 0.0
cr.elements[0].color = (1.25, 0.66, 0.42, 1)
cr.elements[1].position = 0.45
cr.elements[1].color = (0.22, 0.34, 0.68, 1)
mid = cr.elements.new(0.13)
mid.color = (0.95, 0.66, 0.66, 1)
nt.links.new(sep.outputs['Z'], ramp.inputs[0])
tint = nt.nodes.new('ShaderNodeVectorMath')
tint.operation = 'MULTIPLY'
nt.links.new(env.outputs['Color'], tint.inputs[0])
nt.links.new(ramp.outputs['Color'], tint.inputs[1])
stretch = nt.nodes.new('ShaderNodeMapping')
stretch.inputs['Scale'].default_value = (1.4, 1.4, 9.0)
nt.links.new(tc.outputs['Generated'], stretch.inputs['Vector'])
clouds = nt.nodes.new('ShaderNodeTexNoise')
clouds.inputs['Scale'].default_value = 2.2
clouds.inputs['Detail'].default_value = 9.0
clouds.inputs['Roughness'].default_value = 0.62
nt.links.new(stretch.outputs['Vector'], clouds.inputs['Vector'])
cover = nt.nodes.new('ShaderNodeMapRange')
cover.inputs['From Min'].default_value = 0.5
cover.inputs['From Max'].default_value = 0.72
nt.links.new(clouds.outputs['Fac'], cover.inputs['Value'])
sky = nt.nodes.new('ShaderNodeMix')
sky.data_type = 'RGBA'
sky.inputs['B'].default_value = (1.7, 0.72, 0.45, 1)
nt.links.new(cover.outputs['Result'], sky.inputs['Factor'])
nt.links.new(tint.outputs['Vector'], sky.inputs['A'])
nt.links.new(sky.outputs['Result'], bg.inputs['Color'])

sun = bpy.data.lights.new('sun', 'SUN')
sun.energy = 4.6
sun.color = (1.0, 0.5, 0.22)
sun.angle = math.radians(1.2)
so = bpy.data.objects.new('sun', sun)
root.objects.link(so)
el = math.radians(10)
to_sun = Vector((math.cos(el) * math.cos(want_az), math.cos(el) * math.sin(want_az), math.sin(el)))
so.rotation_euler = to_sun.to_track_quat('Z', 'Y').to_euler()

cam = bpy.data.cameras.new('cam')
cam.lens = 41
cam.sensor_width = 36
co = bpy.data.objects.new('cam', cam)
root.objects.link(co)
co.location = (42, -106, 20)
target = Vector((-5, -4, 23))
direction = target - co.location
flat = Vector((direction.x, direction.y, 0))
co.rotation_euler = flat.to_track_quat('-Z', 'Y').to_euler()  # level camera keeps verticals straight
cam.shift_y = (target.z - co.location.z) / flat.length * cam.lens / cam.sensor_width
scene.camera = co

scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'METAL'
prefs.get_devices()
for d in prefs.devices:
    d.use = True
scene.cycles.device = 'GPU'
scene.cycles.samples = int(SAMPLES)
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 24
scene.render.resolution_x = int(WIDTH)
scene.render.resolution_y = int(int(WIDTH) * 10 / 16)
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = 0.15
extra = sys.argv[sys.argv.index('--') + 5:]
if extra and extra[0] == 'loop':
    # seamless loop: every motion completes a whole number of cycles in N frames
    import os
    import numpy as np
    view, N = extra[1], int(extra[2])
    only = [int(n) for n in extra[3].split(',')] if len(extra) > 3 else range(N)
    os.makedirs(OUT, exist_ok=True)
    TAU = math.tau

    # palms: fronds bend more toward their tips, trunks lean slightly
    rest = []
    for k, o in enumerate(palms):
        me = o.data
        co0 = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co0)
        co0 = co0.reshape(-1, 3)
        top = co0[12 * 40:12 * 41].mean(axis=0)
        reach = np.hypot(co0[:, 0] - top[0], co0[:, 1] - top[1])
        frond = np.arange(len(co0)) >= 12 * 41
        rest.append((me, co0, top, np.where(frond, reach, 0), np.arctan2(co0[:, 1] - top[1], co0[:, 0] - top[0])))
    trees = [o for o in root.objects if o.data and o.data in [p.data for p in palms]]
    lean = [(o, o.location.x * 0.05 + o.location.y * 0.03) for o in trees]

    def sway(t):
        for k, (me, co0, top, reach, ang) in enumerate(rest):
            c = co0.copy()
            ph = k * 1.7
            gust = 0.6 * math.sin(TAU * t + ph) + 0.4 * math.sin(TAU * 2 * t + ph * 2)
            flutter = np.sin(TAU * 3 * t + ang * 5 + reach * 1.1 + ph)
            bend = (reach / 3.4) ** 1.7
            c[:, 0] += bend * (0.20 * gust + 0.05 * flutter)
            c[:, 1] += bend * (0.10 * gust * np.cos(ang) + 0.04 * flutter)
            c[:, 2] += bend * (0.24 * np.sin(TAU * t + ang * 2 + ph) + 0.10 * flutter)
            me.vertices.foreach_set('co', c.ravel())
            me.update()
        for o, ph in lean:
            o.rotation_euler.x = 0.010 * math.sin(TAU * t + ph)
            o.rotation_euler.y = 0.013 * math.sin(TAU * t + ph + 0.8)

    def fountain(t):
        for o, centre, a, t0, g1, g2 in spray:
            q = (t0 + t * (3 if centre else 4)) % 1
            if centre:  # up, then falling back in a wider ring
                r = 0.03 + 0.42 * q * q
                o.location = (g1 * r, -27 + g2 * r, 1.6 + 3.6 * (1 - (2 * q - 1) ** 2))
            else:
                r = 3.9 - 2.4 * q
                o.location = (math.cos(a) * r + g1 * 0.04, -27 + math.sin(a) * r + g2 * 0.04, 0.75 + 5.6 * q * (1 - q) + 0.7 * q)

    # sea: a finer sheet that runs right up the sand, with breaking crests
    for o in list(root.objects):
        if o.name.startswith('sea_near') or (o.type == 'CURVE' and foam.name in [m.name for m in o.data.materials]):
            bpy.data.objects.remove(o)
    xs = -69 - np.concatenate([np.linspace(0, 40, 190, endpoint=False), 40 + 222 * np.linspace(0, 1, 150) ** 1.6])
    near = np.linspace(-75, 60, 430)
    ys = np.concatenate([np.linspace(-200, -75, 90, endpoint=False), near, 60 + 240 * np.linspace(0, 1, 150)[1:] ** 1.4])
    X, Y = np.meshgrid(xs, ys)
    nx, ny = len(xs), len(ys)
    idx = np.arange(nx * ny).reshape(ny, nx)
    quads = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    smooth = lambda f1, f2, p: np.sin(X * f1 + 1.3 * np.sin(Y * f2 + p)) * np.sin(Y * f2 * 1.7 - X * f1 * 0.6 + p * 2)
    warp = 1.5 * np.sin(Y * 0.045 + 1) + 0.9 * np.sin(Y * 0.11 + 2.4) + 0.35 * np.sin(Y * 0.31)
    patch = 0.5 + 0.28 * smooth(0.5, 0.21, 0.3) + 0.22 * smooth(1.3, 0.57, 1.9)
    fleck = 0.5 + 0.3 * smooth(2.6, 1.9, 0.7) + 0.2 * smooth(4.4, 3.1, 2.2)
    shoal = np.clip((X + 150) / 66, 0, 1) * np.clip((-73 - X) / 9, 0.12, 1)
    ripples = [(random.uniform(0.25, 1.5), random.uniform(-0.9, 0.9), random.choice((1, 2, 3)), random.uniform(0, TAU)) for _ in range(18)]
    T = np.clip((-62 - X) / 36, 0, 1)
    bed = -0.06 - T * 1.6

    water_loop = water.copy()
    nt2 = water_loop.node_tree
    pb = nt2.nodes['Principled BSDF']
    at = nt2.nodes.new('ShaderNodeAttribute')
    at.attribute_name = 'foam'
    white_foam = nt2.nodes.new('ShaderNodeBsdfPrincipled')
    white_foam.inputs['Base Color'].default_value = (0.82, 0.83, 0.82, 1)
    white_foam.inputs['Roughness'].default_value = 0.7
    fm = nt2.nodes.new('ShaderNodeMixShader')
    nt2.links.new(at.outputs['Fac'], fm.inputs[0])
    nt2.links.new(pb.outputs[0], fm.inputs[1])
    nt2.links.new(white_foam.outputs[0], fm.inputs[2])
    nt2.links.new(fm.outputs[0], nt2.nodes['Material Output'].inputs['Surface'])

    sea = bpy.data.meshes.new('sea_loop')
    sea.from_pydata(np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], -1).tolist(), [], quads.tolist())
    sea.materials.append(water_loop)
    sea.polygons.foreach_set('use_smooth', np.ones(len(sea.polygons), bool))
    sea.attributes.new('foam', 'FLOAT', 'POINT')
    root.objects.link(bpy.data.objects.new('sea_loop', sea))

    def waves(t):
        ph = (X + warp) * TAU / 15 - TAU * t       # crests roll toward the beach
        sn = np.sin(ph + 0.45 * np.cos(ph))         # steeper front than back
        h = 0.10 * sn + 0.34 * shoal * (np.maximum(sn, 0) ** 2 - 0.25)
        for kx, ky, m, p in ripples:
            h += 0.011 / (0.4 + kx) * np.sin(X * kx + Y * ky - TAU * m * t + p)
        z = -0.72 + h
        depth = z - bed
        crest = np.clip((sn - 0.55) / 0.35, 0, 1) * np.clip((X + 106) / 12, 0, 1) * np.clip(patch * 1.7 - 0.35, 0, 1)
        trail = np.clip(np.sin(ph - 1.0) * 0.9, 0, 1) * np.clip((X + 97) / 14, 0, 1) * np.clip(fleck * 1.8 - 0.85, 0, 1) * 0.8
        edge = np.clip(1 - np.abs(depth - 0.03) / 0.05, 0, 1) * np.clip(fleck + 0.25, 0, 1)
        f = np.clip(np.maximum(np.maximum(crest, trail), edge), 0, 1)
        sea.vertices.foreach_set('co', np.stack([X.ravel(), Y.ravel(), z.ravel()], -1).astype(np.float32).ravel())
        sea.attributes['foam'].data.foreach_set('value', f.astype(np.float32).ravel())
        sea.update()

    # damp sand near the waterline
    sn_t = sand.node_tree
    b2 = sn_t.nodes['Principled BSDF']
    geo = sn_t.nodes.new('ShaderNodeNewGeometry')
    sepz = sn_t.nodes.new('ShaderNodeSeparateXYZ')
    sn_t.links.new(geo.outputs['Position'], sepz.inputs[0])
    wet = sn_t.nodes.new('ShaderNodeMapRange')
    wet.inputs['From Min'].default_value = -0.62
    wet.inputs['From Max'].default_value = -0.42
    wet.inputs['To Min'].default_value = 0.42
    wet.inputs['To Max'].default_value = 1.0
    sn_t.links.new(sepz.outputs['Z'], wet.inputs['Value'])
    for name in ('Base Color', 'Roughness'):
        src = b2.inputs[name].links[0].from_socket
        mul = sn_t.nodes.new('ShaderNodeVectorMath')
        mul.operation = 'MULTIPLY'
        sn_t.links.new(src, mul.inputs[0])
        sn_t.links.new(wet.outputs['Result'], mul.inputs[1])
        sn_t.links.new(mul.outputs['Vector'], b2.inputs[name])

    if view == 'arrival':
        co.location, look, cam.lens, cam.shift_y = (17, -51.5, 3.4), Vector((-1.5, -14, 0)), 26, 0.17
    else:  # beach: along the shoreline with the tower behind the palms
        co.location, look, cam.lens, cam.shift_y = (-74, -78, 3.6), Vector((-50, 10, 0)), 24, 0.13
    d = Vector((look.x - co.location.x, look.y - co.location.y, 0))
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if os.environ.get('RENDER_ON') == 'CPU':
        scene.cycles.device = 'CPU'
    scene.render.use_persistent_data = True
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 94
    for n in only:
        path = f'{OUT}/{n:03d}.jpg'
        if os.path.exists(path):
            continue
        t = n / N
        sway(t)
        fountain(t)
        waves(t)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print('FRAME', view, n, flush=True)
    sys.exit(0)
if extra == ['arrival']:
    co.location = (17, -51.5, 3.4)
    look = Vector((-1.5, -14, 0))
    d = Vector((look.x - co.location.x, look.y - co.location.y, 0))
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.lens = 26
    cam.shift_y = 0.17
    extra = []
if not extra:
    scene.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
else:  # ring of angles; OUT is a folder. Finished frames are skipped so it can resume.
    import os
    frames = int(extra[0])
    scene.render.use_persistent_data = True
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 90
    pivot = Vector((0, -2, 0))
    start = (co.location - pivot) * 1.08
    for n in range(frames):
        path = f'{OUT}/{n:02d}.jpg'
        if os.path.exists(path):
            continue
        p = pivot + Matrix.Rotation(n / frames * math.tau, 3, 'Z') @ Vector((start.x, start.y, 0))
        co.location = (p.x, p.y, 20)
        d = Vector((pivot.x - p.x, pivot.y - p.y, 0))
        co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam.lens = 35
        cam.shift_y = (24 - co.location.z) / d.length * cam.lens / cam.sensor_width
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print('FRAME', n, flush=True)
print('DONE', OUT, 'sun_u', round(u, 3))
