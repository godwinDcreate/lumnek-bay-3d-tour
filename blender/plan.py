# Lumnek Bay interiors, rendered as 360 panoramas. Invented design.
# Usage: blender -b --factory-startup -P rooms.py -- <assets> <outdir> <width> <samples> <room,...>
import bpy, math, random, sys
from mathutils import Vector

ASSETS, OUT, WIDTH, SAMPLES, ROOMS = sys.argv[sys.argv.index('--') + 1:]

def build(room):
    random.seed(11)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    root = scene.collection

    def material(name, color, rough=0.5, metal=0.0, emit=None, strength=0.0, bumps=0.0, scale=60):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*color, 1)
        b.inputs['Roughness'].default_value = rough
        b.inputs['Metallic'].default_value = metal
        if emit:
            b.inputs['Emission Color'].default_value = (*emit, 1)
            b.inputs['Emission Strength'].default_value = strength
        if bumps:  # weave / grain so surfaces are not perfectly flat
            co = nt.nodes.new('ShaderNodeNewGeometry')
            nz = nt.nodes.new('ShaderNodeTexNoise')
            nz.inputs['Scale'].default_value = scale
            nz.inputs['Detail'].default_value = 3
            nt.links.new(co.outputs['Position'], nz.inputs['Vector'])
            bp = nt.nodes.new('ShaderNodeBump')
            bp.inputs['Strength'].default_value = bumps
            bp.inputs['Distance'].default_value = 0.02
            nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
            nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        return m

    def textured(name, key, scale, tint=(1, 1, 1), rough=None, sat=1.0, val=1.0):
        m = material(name, (1, 1, 1))
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        co = nt.nodes.new('ShaderNodeNewGeometry')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale,) * 3
        nt.links.new(co.outputs['Position'], mp.inputs['Vector'])
        def img(tag, data):
            n = nt.nodes.new('ShaderNodeTexImage')
            n.image = bpy.data.images.load(f'{ASSETS}/{key}_{tag}.jpg', check_existing=True)
            if data:
                n.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
            return n
        mul = nt.nodes.new('ShaderNodeVectorMath')
        mul.operation = 'MULTIPLY'
        mul.inputs[1].default_value = tint
        hsv = nt.nodes.new('ShaderNodeHueSaturation')
        hsv.inputs['Saturation'].default_value = sat
        hsv.inputs['Value'].default_value = val
        nt.links.new(img('color', False).outputs['Color'], hsv.inputs['Color'])
        nt.links.new(hsv.outputs['Color'], mul.inputs[0])
        nt.links.new(mul.outputs['Vector'], b.inputs['Base Color'])
        if rough is None:
            nt.links.new(img('rough', True).outputs['Color'], b.inputs['Roughness'])
        else:
            b.inputs['Roughness'].default_value = rough
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = 0.5
        nt.links.new(img('normal', True).outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
        return m

    plaster = material('plaster', (0.78, 0.73, 0.65), 0.85, bumps=0.25, scale=35)
    oak = textured('oak', 'deck', 0.8, (1.0, 0.93, 0.82), 0.35, 0.42, 1.7)
    walnut = material('walnut', (0.1, 0.05, 0.026), 0.4, bumps=0.15, scale=25)
    linen = material('linen', (0.82, 0.79, 0.72), 0.95, bumps=0.5, scale=220)
    sofa = material('sofa', (0.62, 0.54, 0.43), 0.95, bumps=0.7, scale=160)
    teal = material('teal', (0.015, 0.14, 0.15), 0.9, bumps=0.6, scale=190)
    rug = material('rug', (0.5, 0.43, 0.32), 1.0, bumps=1.0, scale=90)
    brass = material('brass', (0.55, 0.36, 0.14), 0.25, 1.0)
    black = material('black', (0.02, 0.018, 0.016), 0.35, 0.8)
    marble = material('marble', (0.82, 0.8, 0.76), 0.08)
    ceramic = material('ceramic', (0.86, 0.85, 0.82), 0.06)
    mirror = material('mirror', (0.9, 0.92, 0.92), 0.01, 1.0)
    shade = material('shade', (0.9, 0.75, 0.55), 0.7, emit=(1, 0.66, 0.34), strength=4.5)
    cove = material('cove', (1, 0.8, 0.55), 0.5, emit=(1, 0.64, 0.32), strength=7)
    leafm = material('leaf', (0.035, 0.12, 0.02), 0.5)
    sand = textured('sand', 'sand', 0.14, (1.05, 0.95, 0.8))
    water = material('sea', (0.012, 0.055, 0.07), 0.08, bumps=1.0, scale=0.35)
    water_tub = material('tubwater', (0.25, 0.55, 0.58), 0.02)
    # marble veining
    nt = marble.node_tree
    co = nt.nodes.new('ShaderNodeNewGeometry')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.1
    nz.inputs['Detail'].default_value = 8
    nz.inputs['Distortion'].default_value = 1.8
    nt.links.new(co.outputs['Position'], nz.inputs['Vector'])
    rp = nt.nodes.new('ShaderNodeValToRGB')
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.47, (0.84, 0.82, 0.78, 1)
    el[1].position, el[1].color = 0.53, (0.84, 0.82, 0.78, 1)
    vein = rp.color_ramp.elements.new(0.5)
    vein.color = (0.6, 0.57, 0.53, 1)
    nt.links.new(nz.outputs['Fac'], rp.inputs[0])
    nt.links.new(rp.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])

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

    def box(c, s, mat, bev=0.012, rz=0.0, soft=False):
        x, y, z = (v / 2 for v in s)
        v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        o = obj('box', v, f, mat, smooth=bool(bev))
        o.location = c
        o.rotation_euler.z = rz
        if bev:
            md = o.modifiers.new('bevel', 'BEVEL')
            md.width = min(bev, min(s) * 0.48)
            md.segments = 6 if soft else 3
            md.harden_normals = False
        return o

    def lathe(c, profile, mat, n=64, sx=1.0, sy=1.0):
        v, f = [], []
        for r, z in profile:
            v += [(math.cos(i / n * math.tau) * r * sx, math.sin(i / n * math.tau) * r * sy, z) for i in range(n)]
        for k in range(len(profile) - 1):
            for i in range(n):
                a, b = k * n + i, k * n + (i + 1) % n
                f.append((a, b, b + n, a + n))
        o = obj('lathe', v, f, mat, True)
        o.location = c
        return o

    def cyl(c, r, h, mat, n=48):
        return lathe(c, [(0.001, 0), (r * 0.97, 0), (r, h * 0.04), (r, h * 0.96), (r * 0.97, h), (0.001, h)], mat, n)

    def light(c, power, size, color=(1, 0.72, 0.45)):
        l = bpy.data.lights.new('area', 'AREA')
        l.energy, l.size, l.color = power, size, color
        o = bpy.data.objects.new('area', l)
        root.objects.link(o)
        o.location = c
        return o

    def lamp(x, y, z):
        lathe((x, y, z), [(0.001, 0), (0.09, 0), (0.05, 0.06), (0.11, 0.2), (0.02, 0.34)], ceramic, 40)
        lathe((x, y, z + 0.34), [(0.19, 0), (0.15, 0.24)], shade, 40)

    def cushion(c, s, mat, rz=0.0, tilt=0.0):
        o = box(c, s, mat, bev=min(s) * 0.45, soft=True)
        o.rotation_euler = (tilt, 0, rz)
        return o

    def plant(x, y, z0, height, leaves=240):
        lathe((x, y, z0), [(0.001, 0), (0.18, 0), (0.25, 0.45), (0.22, 0.47)], ceramic, 40)
        cyl((x, y, z0 + 0.4), 0.025, height * 0.6, walnut, 10)
        v, f = [], []
        top = Vector((x, y, z0 + 0.45 + height * 0.65))
        for _ in range(leaves):
            d = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
            p = top + Vector((d.x * 0.42, d.y * 0.42, d.z * height * 0.36)) * random.uniform(0.3, 1)
            u = d.orthogonal().normalized() * 0.055
            w = d.cross(u).normalized() * 0.13
            b = len(v)
            v += [tuple(p + w), tuple(p + u), tuple(p - w), tuple(p - u)]
            f.append((b, b + 1, b + 2, b + 3))
        obj('plant', v, f, leafm)

    def chair(x, y, face):
        g = bpy.data.objects.new('chair', None)
        root.objects.link(g)
        parts = [cushion((0, 0, 0.47), (0.52, 0.52, 0.1), teal),
                 cushion((0, -0.24, 0.78), (0.5, 0.09, 0.48), teal, tilt=0.12)]
        parts += [cyl((dx, dy, 0), 0.018, 0.43, brass, 12) for dx in (-0.2, 0.2) for dy in (-0.2, 0.2)]
        for p in parts:
            p.parent = g
        g.location = (x, y, 0)
        g.rotation_euler.z = face

    def settee(x, y, rz, length, mat=sofa):
        g = bpy.data.objects.new('sofa', None)
        root.objects.link(g)
        parts = [box((0, 0, 0.2), (length, 1.0, 0.24), mat, 0.07, soft=True)]
        n = max(2, round(length / 0.9))
        for i in range(n):
            px = -length / 2 + (i + 0.5) * length / n
            parts.append(cushion((px, 0.06, 0.41), (length / n - 0.02, 0.82, 0.2), mat))
            parts.append(cushion((px, -0.36, 0.68), (length / n - 0.04, 0.24, 0.5), mat, tilt=0.16))
        for sx in (-1, 1):
            parts.append(box((sx * (length / 2 + 0.1), 0, 0.42), (0.22, 1.02, 0.46), mat, 0.1, soft=True))
            parts.append(cushion((sx * (length / 2 - 0.3), -0.18, 0.66), (0.44, 0.16, 0.42), teal, rz=sx * 0.25, tilt=0.25))
        parts += [cyl((dx, dy, 0), 0.03, 0.09, black, 12) for dx in (-length / 2, length / 2) for dy in (-0.4, 0.4)]
        for p in parts:
            p.parent = g
        g.location = (x, y, 0)
        g.rotation_euler.z = rz

    # ---------- one furnished floor, walls cut at 1.25 m ----------
    CUT = 1.25
    def outline(w, d, n=200):
        rr = d / 2
        x = w / 2 - rr
        total = 4 * x + math.tau * rr
        pts = []
        for i in range(n):
            s = i / n * total
            if s < 2 * x:
                pts.append((-x + s, -rr))
            elif s < 2 * x + math.pi * rr:
                a = (s - 2 * x) / rr - math.pi / 2
                pts.append((x + math.cos(a) * rr, math.sin(a) * rr))
            elif s < 4 * x + math.pi * rr:
                pts.append((x - (s - 2 * x - math.pi * rr), rr))
            else:
                a = (s - 4 * x - math.pi * rr) / rr + math.pi / 2
                pts.append((-x + math.cos(a) * rr, math.sin(a) * rr))
        return pts
    def plate(pts, z0, h, mat, bev=0.0):
        n = len(pts)
        v = [(x, y, z0) for x, y in pts] + [(x, y, z0 + h) for x, y in pts]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        o = obj('plate', v, f, mat)
        if bev:
            md = o.modifiers.new('b', 'BEVEL')
            md.width, md.segments, md.limit_method = bev, 3, 'ANGLE'
    def ring(pts, z0, h, mat):
        n = len(pts)
        obj('ring', [(x, y, z0) for x, y in pts] + [(x, y, z0 + h) for x, y in pts],
            [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, True)
    pane = bpy.data.materials.new('pane')
    pane.use_nodes = True
    pn = pane.node_tree
    pb = pn.nodes['Principled BSDF']
    pb.inputs['Base Color'].default_value = (0.75, 0.92, 0.94, 1)
    pb.inputs['Roughness'].default_value = 0.03
    pb.inputs['Alpha'].default_value = 0.2

    for k in range(5):
        plate(outline(30, 17), -0.34 - k * 3.2, 0.34, plaster, 0.1)
        if k:
            plate(outline(25, 12.4), -k * 3.2, 2.86, material(f'below{k}', (0.12, 0.16, 0.17), 0.1, 0.6), 0)
    plate(outline(25.6, 12.8), 0.0, 0.02, oak)
    ring(outline(29.5, 16.5), 0, 1.05, pane)
    ring(outline(25.6, 12.8), 0, CUT, pane)
    for x, y in outline(25.6, 12.8, 46):
        box((x, y, CUT / 2), (0.08, 0.08, CUT), black, 0.008)

    def wall(x0, y0, x1, y1):
        box(((x0 + x1) / 2, (y0 + y1) / 2, CUT / 2), (abs(x1 - x0) + 0.16, abs(y1 - y0) + 0.16, CUT), ceramic, 0.012)
    box((0, 1.2, 0.03), (25.2, 1.24, 0.02), rug, 0)
    box((0, 1.2, 0.8), (3.0, 1.2, 1.6), walnut, 0.02)          # lift core
    for sx in (-1, 1):
        # corridor walls, with a doorway into each home
        wall(0, 0.5, sx * 5.2, 0.5); wall(sx * 6.3, 0.5, sx * 12.6, 0.5)
        wall(0, 1.9, sx * 4.4, 1.9); wall(sx * 5.5, 1.9, sx * 12.4, 1.9)
        wall(sx * 7.2, -6.2, sx * 7.2, -3.0); wall(sx * 7.2, -1.9, sx * 7.2, 0.5)
        wall(sx * 8.4, -1.5, sx * 11.9, -1.5)
        wall(sx * 2.6, 3.2, sx * 2.6, 4.2); wall(0, 4.2, sx * 2.6, 4.2)
    wall(0, -6.25, 0, 0.5)
    wall(0, 1.9, 0, 6.25)

    def bed(x, y, rz):
        g = bpy.data.objects.new('bed', None)
        root.objects.link(g)
        ps = [box((0, 0, 0.2), (2.2, 1.9, 0.26), walnut, 0.04), box((0, 0, 0.44), (2.1, 1.8, 0.26), linen, 0.1, soft=True),
              box((0.55, 0, 0.6), (0.6, 1.9, 0.08), teal, 0.035, soft=True), box((-1.12, 0, 0.55), (0.14, 2.2, 1.0), sofa, 0.06, soft=True)]
        ps += [cushion((-0.75, dy, 0.66), (0.42, 0.72, 0.18), linen) for dy in (-0.43, 0.43)]
        for dy in (-1.3, 1.3):
            ps.append(box((-0.9, dy, 0.25), (0.45, 0.45, 0.48), walnut, 0.02))
        for p in ps:
            p.parent = g
        g.location = (x, y, 0)
        g.rotation_euler.z = rz
    def tub(x, y):
        lathe((x, y, 0), [(0.001, 0.02), (0.6, 0.02), (0.78, 0.14), (0.9, 0.56), (0.86, 0.58), (0.68, 0.2), (0.001, 0.16)], ceramic, 48, 0.85, 0.42)
        lathe((x, y, 0.42), [(0.001, 0), (0.76, 0)], water_tub, 48, 0.85, 0.42)
    for sx in (-1, 1):
        flip = 0 if sx > 0 else math.pi
        # front home: living, bedroom, bath
        box((sx * 3.4, -3.9, 0.035), (4.0, 3.0, 0.025), rug, 0.01)
        settee(sx * 3.4, -2.6, math.pi, 2.6)
        cyl((sx * 3.4, -4.1, 0), 0.5, 0.36, marble)
        settee(sx * 1.2, -4.2, -math.pi / 2, 1.5)
        box((sx * 2.4, 0.08, 0.46), (3.6, 0.62, 0.9), walnut, 0.015)
        box((sx * 2.4, 0.08, 0.93), (3.7, 0.68, 0.05), marble, 0.01)
        cyl((sx * 5.9, -4.6, 0.7), 0.62, 0.05, marble)
        cyl((sx * 5.9, -4.6, 0), 0.08, 0.7, brass, 20)
        for a in range(4):
            ang = a * math.pi / 2 + 0.78
            chair(sx * 5.9 + math.sin(ang) * 0.85, -4.6 + math.cos(ang) * 0.85, math.pi - ang)
        box((sx * 9.3, -3.9, 0.035), (3.0, 2.9, 0.025), rug, 0.01)
        bed(sx * 8.6, -3.9, flip)
        box((sx * 9.8, -0.5, 0.03), (4.2, 1.8, 0.02), marble, 0)
        tub(sx * 10.9, -0.5)
        box((sx * 8.4, 0.12, 0.42), (1.6, 0.5, 0.8), walnut, 0.015)
        lathe((sx * 8.4, 0.12, 0.83), [(0.001, 0.01), (0.15, 0.01), (0.22, 0.12), (0.001, 0.03)], ceramic, 32)
        # back studio
        box((sx * 1.3, 3.1, 0.03), (2.4, 2.1, 0.02), marble, 0)
        tub(sx * 1.2, 3.6)
        box((sx * 0.45, 2.5, 0.42), (0.5, 1.0, 0.8), walnut, 0.015)
        box((sx * 7.3, 2.3, 0.46), (2.6, 0.6, 0.9), walnut, 0.015)
        box((sx * 7.3, 2.3, 0.93), (2.7, 0.66, 0.05), marble, 0.01)
        settee(sx * 4.6, 4.0, 0.0, 1.8)
        cyl((sx * 4.6, 5.3, 0), 0.4, 0.34, marble)
        bed(sx * 9.3, 4.1, flip + math.pi)
        for x, y in ((6.5, -5.6), (0.6, -5.7), (0.6, 5.7), (6.6, 5.7)):
            plant(sx * x, y, 0, 1.0, 160)
        for x in (3.0, 4.6):  # balcony loungers
            box((sx * x, -7.4, 0.25), (1.3, 0.55, 0.18), linen, 0.06, soft=True)
    lawn = textured('lawn', 'grass', 0.03, (0.2, 0.4, 0.15))
    box((300, 0, -26), (700, 900, 0.5), lawn, 0)
    box((-74, 0, -26.1), (48, 900, 0.5), sand, 0)
    box((-500, 0, -26.8), (850, 900, 0.5), water, 0)
    deck = True  # keeps the indoor-only lights off

    # ---------- sky, sun, camera ----------
    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(f'{ASSETS}/sky.hdr')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value.z = math.pi - 0.6 * math.tau - math.radians(108)  # sun over the sea
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], nt.nodes['Background'].inputs['Color'])
    nt.nodes['Background'].inputs['Strength'].default_value = 1.0

    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy, sun.color, sun.angle = 3.5, (1.0, 0.55, 0.28), math.radians(1.5)
    so = bpy.data.objects.new('sun', sun)
    root.objects.link(so)
    az, elv = math.radians(205), math.radians(24)
    d = Vector((math.cos(elv) * math.cos(az), math.cos(elv) * math.sin(az), math.sin(elv)))
    so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if not deck:
        light((0, 0, 2.9), 26, 2.5)
        fill = light((0, 3.3, 1.6), 60, 3.0, (0.85, 0.88, 1.0))  # soft daylight through the glass
        fill.rotation_euler.x = -math.pi / 2

    cam = bpy.data.cameras.new('cam')
    cam.lens = 38
    co = bpy.data.objects.new('cam', cam)
    root.objects.link(co)
    co.location = (0, -21, 27.5)
    co.rotation_euler = (Vector((0, -0.9, 0)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    light((0, 0, 14), 1500, 14, (1, 0.82, 0.62))
    scene.camera = co

    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = True
    scene.cycles.device = 'GPU'
    scene.cycles.samples = int(SAMPLES)
    scene.cycles.use_denoising = True
    scene.cycles.sample_clamp_indirect = 8
    scene.render.resolution_x = int(WIDTH)
    scene.render.resolution_y = int(WIDTH) * 10 // 16
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -0.05 if deck else -0.3
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 90
    scene.render.filepath = f'{OUT}/{room}.jpg'
    bpy.ops.render.render(write_still=True)
    # where each home sits in the picture, for the clickable outlines
    import json
    from bpy_extras.object_utils import world_to_camera_view
    front = [(0, 0.5), (12.5, 0.5)] + [(6.4 + 6.4 * math.cos(a), 6.4 * math.sin(a)) for a in (-i / 14 * math.pi / 2 for i in range(15))] + [(0, -6.4)]
    back = [(0, 1.9), (12.3, 1.9)] + [(6.4 + 6.4 * math.cos(a), 6.4 * math.sin(a)) for a in (0.3 + i / 14 * (math.pi / 2 - 0.3) for i in range(15))] + [(0, 6.4)]
    out = {}
    for n, poly, sx in ((1, back, -1), (2, back, 1), (3, front, -1), (4, front, 1)):
        pts = [world_to_camera_view(scene, co, Vector((sx * x, y, 0.05))) for x, y in poly]
        out[n] = [[round(p.x, 4), round(1 - p.y, 4)] for p in pts]
    open(f'{OUT}/plan.json', 'w').write(json.dumps(out))
    print('DONE', room, flush=True)

for r in ROOMS.split(','):
    build(r)
