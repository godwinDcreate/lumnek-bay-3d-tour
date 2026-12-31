# Lumnek Bay interiors, rendered as 360 panoramas. Invented design.
# Usage: blender -b --factory-startup -P rooms.py -- <assets> <outdir> <width> <samples> <room,...>
import os, sys
import bpy, math, random, sys
from mathutils import Vector, noise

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

    def plant(x, y, z0, height, leaves=240, leaf=1.0):
        lathe((x, y, z0), [(0.001, 0), (0.18, 0), (0.25, 0.45), (0.22, 0.47)], ceramic, 40)
        cyl((x, y, z0 + 0.4), 0.025, height * 0.6, walnut, 10)
        v, f = [], []
        top = Vector((x, y, z0 + 0.45 + height * 0.65))
        for _ in range(leaves):
            d = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
            p = top + Vector((d.x * 0.42, d.y * 0.42, d.z * height * 0.36)) * random.uniform(0.3, 1)
            u = d.orthogonal().normalized() * 0.055 * leaf
            w = d.cross(u).normalized() * 0.13 * leaf
            if leaf != 1.0:  # loose foliage: leaves point every way instead of lying flat
                q = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1) - 0.4)).normalized()
                w, u = q * w.length, q.orthogonal().normalized() * u.length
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

    # ---------- shell: camera stands at the origin, glazing and sea toward +Y ----------
    deck = room == 'deck'
    floor = {'bath': marble, 'deck': textured('outdoor', 'deck', 0.8, (1.0, 0.9, 0.78), None, 0.5, 1.35)}.get(room, oak)
    box((0, 0 if not deck else 0.6, -0.1), (8, 7 if not deck else 5.8, 0.2), floor, 0)
    if not deck:
        box((-4.05, 0, 1.5), (0.1, 7, 3.0), plaster, 0)
        box((4.05, 0, 1.5), (0.1, 7, 3.0), plaster, 0)
        box((0, -3.55, 1.5), (8.2, 0.1, 3.0), plaster, 0)
        box((0, 0, 3.05), (8.2, 7.2, 0.1), plaster, 0)
        box((0, 3.45, 2.93), (8, 0.3, 0.14), plaster, 0)
        for x in (-3.98, -2.0, 0, 2.0, 3.98):
            box((x, 3.5, 1.45), (0.06, 0.09, 2.9), black, 0.008)
        box((0, 3.5, 0.03), (8, 0.11, 0.06), black, 0.008)
        for x in (-3.3, 3.3):
            box((x, 0, 2.985), (0.06, 6.4, 0.015), cove, 0)
        for x in (-2.2, 0, 2.2):
            for y in (-2.0, 0.4):
                cyl((x, y, 2.985), 0.06, 0.012, cove, 24)
        for x in (-3.55, 3.55):  # sheer curtains gathered at the sides
            pts = [(x + math.sin(i * 1.9) * 0.09, 3.22 + 0.05 * math.cos(i * 1.9), 0) for i in range(14)]
            pts = [(p[0] + (i - 7) * 0.055, p[1], 0) for i, p in enumerate(pts)]
            v = [(a, b, 0.02) for a, b, _ in pts] + [(a, b, 2.9) for a, b, _ in pts]
            obj('curtain', v, [(i, i + 1, i + 15, i + 14) for i in range(13)], linen, True)
        for x, y, sx, sy in ((-3.985, 0, 0.03, 7), (3.985, 0, 0.03, 7), (0, -3.485, 8, 0.03)):
            box((x, y, 0.06), (sx, sy, 0.12), ceramic, 0.004)
        box((-2.4, -3.47, 1.12), (1.06, 0.08, 2.24), walnut, 0.01)
        box((-2.4, -3.42, 1.1), (0.94, 0.04, 2.14), walnut, 0.012)
        box((-2.03, -3.37, 1.05), (0.13, 0.03, 0.025), brass, 0.01)
        def art(c, w, h, wall_x):
            size = (0.05, w, h) if wall_x else (w, 0.05, h)
            box(c, size, black, 0.006)
            o = 0.028 * (-1 if c[0] > 0 else 1)
            inner = lambda dz, sh, sw, m: box((c[0] + (o if wall_x else 0), c[1] + (0 if wall_x else 0.028), c[2] + dz), (0.012, sw, sh) if wall_x else (sw, 0.012, sh), m, 0)
            inner(0, h - 0.06, w - 0.06, linen)
            inner(-h * 0.24, h * 0.36, w - 0.24, teal)
            inner(h * 0.02, h * 0.1, w - 0.24, rug)
        art((1.4, -3.46, 1.65), 1.7, 1.1, False)
        if room == 'bed':
            art((3.96, -1.3, 1.65), 1.4, 1.0, True)
        # balcony beyond the glass
        box((0, 4.1, -0.14), (8.4, 1.1, 0.16), plaster, 0.04)
    rail_y = 4.55 if not deck else 3.45
    glassm = material('railglass', (0.8, 0.95, 0.95), 0.0)
    glassm.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1.0
    glassm.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.02
    box((0, rail_y, 0.5), (8.4, 0.016, 0.95), glassm, 0)
    box((0, rail_y, 1.02), (8.4, 0.07, 0.05), walnut, 0.02)
    for x in (-4.1, -2.05, 0, 2.05, 4.1):
        box((x, rail_y, 0.5), (0.035, 0.035, 1.02), black, 0.006)

    # outside: beach and sea far below (eighth floor)
    if not deck:
        box((0, 22, -26), (500, 34, 0.5), sand, 0)
        box((0, 640, -26.3), (1800, 1200, 0.5), water, 0)
        box((0, -12, -26), (500, 34, 0.5), material('land', (0.05, 0.09, 0.03), 1.0), 0)
    else:  # the coast is in full view from here, so it gets a real shoreline
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import planting
        for x in (-4.1, 4.1):  # side railings
            box((x, 0.55, 0.5), (0.016, 5.8, 0.95), glassm, 0)
            box((x, 0.55, 1.02), (0.07, 5.86, 0.05), walnut, 0.02)
            for y in (-2.3, -0.4, 1.5):
                box((x, y, 0.5), (0.035, 0.035, 1.02), black, 0.006)
        box((0, -2.33, 0.03), (8.2, 0.14, 0.07), black, 0.008)  # door sill

        def hazed(m, reach=1500):
            nt = m.node_tree
            out = nt.nodes['Material Output']
            src = out.inputs['Surface'].links[0].from_socket
            cd = nt.nodes.new('ShaderNodeCameraData')
            mr = nt.nodes.new('ShaderNodeMapRange')
            mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 60, reach
            mr.inputs['To Max'].default_value = 0.8
            em = nt.nodes.new('ShaderNodeEmission')
            em.inputs['Color'].default_value = (0.72, 0.6, 0.54, 1)
            mx = nt.nodes.new('ShaderNodeMixShader')
            nt.links.new(cd.outputs['View Distance'], mr.inputs['Value'])
            nt.links.new(mr.outputs['Result'], mx.inputs[0])
            nt.links.new(src, mx.inputs[1])
            nt.links.new(em.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs['Surface'])
            return m

        G = -25.75
        shore = lambda x: 24 + 5 * math.sin(x * 0.013 + 0.6) + 2.2 * math.sin(x * 0.047) + 0.9 * math.sin(x * 0.13 + 2)
        edge = lambda x: 3 + 2.4 * math.sin(x * 0.031 + 1) + 1.1 * math.sin(x * 0.11)
        xs = [math.copysign(900 * (abs(k) / 220) ** 1.7, k) for k in range(-220, 221)]
        def sheet(rows, height, mat):
            v = [(x, y, height(x, y)) for t in rows for x in xs for y in (t(x),)]
            n = len(xs)
            obj('coast', v, [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(len(rows) - 1) for i in range(n - 1)], mat, True)
        beach = lambda x, y: G - max(0, y - shore(x)) * 0.05 + 0.05 * math.sin(x * 0.7) * math.sin(y * 0.6)
        sheet([(lambda x, k=k: edge(x) - 2 + k * 2.2) for k in range(32)], beach, hazed(sand))
        lawn = hazed(textured('lawn', 'grass', 0.06, (0.3, 0.5, 0.2)))
        sheet([(lambda x: -260), (lambda x: -60), (lambda x: -20), (lambda x: edge(x))], lambda x, y: G + 0.12, lawn)
        box((0, 640, -26.3), (1800, 1240, 0.5), hazed(water, 2600), 0)
        foam = hazed(material('foam', (0.85, 0.85, 0.83), 0.7))
        for row, (off, width) in enumerate(((5.2, 1.1), (10.5, 0.7), (17, 0.5))):  # breaking lines
            run = []
            for k in range(3600):
                x = math.copysign(420 * (abs(k - 1800) / 1800) ** 1.4, k - 1800)
                y = shore(x) + off + 1.1 * math.sin(x * 0.19 + row * 2) + 0.4 * math.sin(x * 0.83 + row)
                w = width * (0.55 + 0.45 * math.sin(x * 0.37 + row * 4) + 0.3 * math.sin(x * 1.7))
                run.append((x, y, max(0.0, w)))
            v = [p for x, y, w in run for p in ((x, y - w, -26.02), (x, y + w * 0.6, -26.02))]
            obj('foam', v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(run) - 1) if run[i][2] > 0.02 and run[i + 1][2] > 0.02], foam)

        # headlands at both ends of the bay
        hill = hazed(material('hill', (0.05, 0.08, 0.035), 1.0, bumps=1.0, scale=0.05), 1300)
        for sgn in (-1, 1):
            v, f, nx, ny = [], [], 260, 170
            for iy in range(ny):
                for ix in range(nx):
                    px, py = ix / (nx - 1), iy / (ny - 1)
                    x, y = sgn * (330 + px * 620), -330 + py * 400
                    ridge = math.sin(math.pi * min(1, px * 1.25)) * math.sin(math.pi * py) ** 0.8
                    rough = 0.7 + 0.2 * math.sin(x * 0.021 + y * 0.012) + 0.13 * math.sin(x * 0.05 - y * 0.043) + 0.06 * math.sin(x * 0.13 + y * 0.11)
                    p = Vector((x * 0.006, y * 0.006, sgn * 3))
                    rough = 0.45 * rough + 0.75 * noise.ridged_multi_fractal(p, 0.9, 2.1, 7, 1.0, 2.0) * 0.55
                    v.append((x, y, G - 2 + 105 * max(0, ridge) * rough))
            for iy in range(ny - 1):
                for ix in range(nx - 1):
                    a = iy * nx + ix
                    f.append((a, a + 1, a + nx + 1, a + nx))
            obj('hill', v, f, hill, True)

        planting.trunk = hazed(material('trunk', (0.16, 0.11, 0.065), 0.9))
        planting.leaves = [hazed(material(n, c, 0.55)) for n, c in (('la', (0.05, 0.13, 0.025)), ('lb', (0.09, 0.17, 0.03)), ('lc', (0.03, 0.09, 0.022)))]
        kinds = [planting.make_palm(f'palm{i}', h, l) for i, (h, l) in enumerate(((7.5, 0.9), (9.0, -0.6), (6.2, 1.3)))]
        shrubs = [planting.make_bush(f'bush{i}', i, 500) for i in range(3)]
        def put(src, x, y, k):
            o = bpy.data.objects.new('p', src.data)
            root.objects.link(o)
            o.location, o.rotation_euler.z, o.scale = (x, y, G), random.uniform(0, math.tau), (k, k, k)
        for _ in range(420):
            x = random.choice((-1, 1)) * (9 + 380 * random.random() ** 1.6)
            put(random.choice(kinds), x, edge(x) - abs(random.gauss(0, 7)) + 2, random.uniform(0.8, 1.25))
        for _ in range(1500):
            x = random.choice((-1, 1)) * (6 + 420 * random.random() ** 1.5)
            put(random.choice(shrubs), x, edge(x) - 1 - 45 * random.random() ** 1.5, random.uniform(1.0, 3.2))
        for _ in range(26):  # beach umbrellas
            x = random.choice((-1, 1)) * random.uniform(12, 130)
            y = random.uniform(edge(x) + 5, shore(x) - 5)
            cyl((x, y, G), 0.04, 2.3, ceramic, 8)
            lathe((x, y, G + 2.0), [(1.5, 0), (0.8, 0.35), (0.001, 0.55)], random.choice((teal, linen)), 10)

    if room == 'bed':
        box((-1.9, 0.9, 0.012), (3.4, 3.8, 0.024), rug, 0.01)
        box((-3.93, 0.9, 1.5), (0.06, 4.4, 3.0), walnut, 0)
        for i in range(30):
            box((-3.87, -1.25 + i * 0.148, 1.5), (0.06, 0.07, 3.0), walnut, 0.012)
        box((-3.72, 0.9, 0.75), (0.2, 2.5, 1.15), sofa, 0.08, soft=True)
        box((-2.55, 0.9, 0.22), (2.3, 2.15, 0.26), walnut, 0.04)
        box((-2.55, 0.9, 0.48), (2.2, 2.05, 0.28), linen, 0.1, soft=True)
        box((-2.2, 0.9, 0.62), (1.6, 2.12, 0.1), linen, 0.05, soft=True)
        box((-1.65, 0.9, 0.68), (0.55, 2.16, 0.07), teal, 0.035, soft=True)
        for y in (0.4, 1.4):
            cushion((-3.45, y, 0.8), (0.28, 0.82, 0.48), linen)
            cushion((-3.2, y, 0.74), (0.2, 0.58, 0.34), sofa)
        for y in (-0.65, 2.45):
            box((-3.55, y, 0.28), (0.55, 0.55, 0.5), walnut, 0.03)
            lamp(-3.55, y, 0.53)
        box((-0.75, 0.9, 0.22), (0.5, 1.6, 0.14), sofa, 0.06, soft=True)
        for y in (0.2, 1.6):
            cyl((-0.75, y, 0), 0.02, 0.16, brass, 12)
        settee(2.9, 1.6, math.radians(105), 1.6)
        cyl((1.85, 1.9, 0.42), 0.3, 0.035, marble)
        cyl((1.85, 1.9, 0), 0.025, 0.42, brass, 16)
        lathe((1.85, 1.9, 0.455), [(0.001, 0), (0.07, 0), (0.09, 0.09), (0.03, 0.2), (0.04, 0.23)], ceramic, 32)
        plant(3.4, 2.9, 0, 1.6)
    elif room == 'living':
        box((-1.7, 0.5, 0.012), (3.6, 3.6, 0.024), rug, 0.01)
        settee(-1.6, -0.85, 0.0, 2.6)
        settee(-3.25, 0.95, -math.pi / 2, 1.8)
        cyl((-1.55, 0.75, 0.34), 0.62, 0.06, marble)
        cyl((-1.55, 0.75, 0), 0.22, 0.34, walnut)
        lathe((-1.75, 0.85, 0.4), [(0.001, 0), (0.09, 0), (0.13, 0.12), (0.05, 0.26), (0.06, 0.3)], teal, 32)
        for i in range(3):
            box((-1.3, 0.6, 0.415 + i * 0.03), (0.3 - i * 0.03, 0.22, 0.028), (teal, linen, walnut)[i], 0.004, rz=i * 0.2)
        cyl((2.2, 0.9, 0.73), 0.85, 0.05, marble)
        lathe((2.2, 0.9, 0), [(0.001, 0), (0.42, 0), (0.1, 0.1), (0.07, 0.73)], brass)
        for a in range(4):
            ang = a * math.pi / 2 + 0.4
            chair(2.2 + math.sin(ang) * 1.1, 0.9 + math.cos(ang) * 1.1, math.pi - ang)
        lathe((2.2, 0.9, 0.78), [(0.001, 0), (0.22, 0.02), (0.3, 0.1)], ceramic)
        for k in range(3):
            path = 0.62 + k * 0.02
        ring = [(2.2 + math.cos(i / 64 * math.tau) * 0.55, 0.9 + math.sin(i / 64 * math.tau) * 0.55, 2.2) for i in range(64)]
        cu = bpy.data.curves.new('ring', 'CURVE')
        cu.dimensions, cu.bevel_depth = '3D', 0.022
        sp = cu.splines.new('POLY')
        sp.points.add(63)
        for p, c in zip(sp.points, ring):
            p.co = (*c, 1)
        sp.use_cyclic_u = True
        cu.materials.append(cove)
        root.objects.link(bpy.data.objects.new('ring', cu))
        for i in (0, 21, 43):
            cyl((ring[i][0], ring[i][1], 2.2), 0.004, 0.8, black, 6)
        box((3.82, -1.5, 0.45), (0.42, 2.2, 0.9), walnut, 0.02)
        box((3.95, -1.5, 1.8), (0.08, 2.2, 1.4), walnut, 0.02)
        for y, h in ((-2.2, 0.3), (-1.6, 0.45), (-0.9, 0.22)):
            lathe((3.78, y, 0.9), [(0.001, 0), (0.08, 0), (0.12, h * 0.5), (0.04, h), (0.05, h + 0.03)], ceramic, 32)
        plant(3.45, 2.9, 0, 1.7)
        lamp(-3.6, 2.4, 0.55)
        box((-3.6, 2.4, 0.27), (0.5, 0.5, 0.55), walnut, 0.03)
    elif room == 'bath':
        lathe((-1.7, 1.9, 0), [(0.001, 0.02), (0.6, 0.02), (0.78, 0.14), (0.9, 0.56), (0.91, 0.6), (0.86, 0.61), (0.8, 0.55), (0.68, 0.2), (0.001, 0.16)], ceramic, 80, 1.15, 0.6)
        lathe((-1.7, 1.9, 0.46), [(0.001, 0), (0.76, 0)], water_tub, 80, 1.15, 0.6)
        cyl((-0.45, 1.9, 0), 0.025, 0.95, brass, 16)
        box((-0.58, 1.9, 0.94), (0.28, 0.04, 0.035), brass, 0.012)
        box((3.68, 0.3, 0.55), (0.65, 2.8, 0.5), walnut, 0.02)
        box((3.66, 0.3, 0.835), (0.72, 2.9, 0.07), marble, 0.012)
        for y in (-0.45, 1.05):
            lathe((3.62, y, 0.87), [(0.001, 0.01), (0.17, 0.01), (0.25, 0.14), (0.235, 0.145), (0.16, 0.035), (0.001, 0.03)], ceramic)
            cyl((3.9, y, 0.87), 0.018, 0.3, brass, 12)
            box((3.82, y, 1.16), (0.18, 0.03, 0.025), brass, 0.008)
            ring = lathe((0, 0, 0), [(0.001, 0), (0.52, 0), (0.52, 0.02), (0.001, 0.021)], mirror)
            ring.location, ring.rotation_euler.y = (4.0, y, 1.85), -math.pi / 2
            halo = lathe((0, 0, 0), [(0.56, 0), (0.56, 0.008)], cove)
            halo.location, halo.rotation_euler.y = (3.995, y, 1.85), -math.pi / 2
        for y in (-0.1, 0.25, 0.6):
            cyl((3.55, y, 0.87), 0.035, random.uniform(0.1, 0.2), teal, 20)
        for i in range(34):
            box((-3.96, -1.5 + i * 0.135, 1.5), (0.06, 0.065, 3.0), walnut, 0.012)
        box((-1.7, 0.65, 0.015), (1.1, 0.65, 0.03), teal, 0.012)
        box((-3.0, 2.4, 0.25), (0.4, 0.4, 0.5), walnut, 0.04)
        for i in range(3):
            box((-3.0, 2.4, 0.53 + i * 0.065), (0.32, 0.26, 0.06), linen, 0.028, soft=True)
        plant(-3.35, 3.0, 0, 1.5)
        plant(3.45, 2.95, 0, 1.3)
    else:  # balcony
        for x in (-2.7, -1.35):
            box((x, 1.5, 0.22), (0.75, 1.9, 0.12), walnut, 0.02)
            box((x, 1.35, 0.34), (0.7, 1.55, 0.14), linen, 0.06, soft=True)
            back = box((x, 0.55, 0.55), (0.7, 0.7, 0.13), linen, 0.06, soft=True)
            back.rotation_euler.x = -0.7
            cushion((x, 0.55, 0.75), (0.45, 0.2, 0.22), teal, tilt=-0.7)
            for dx in (-0.3, 0.3):
                for dy in (-0.8, 0.8):
                    cyl((x + dx, 1.5 + dy, 0), 0.025, 0.16, walnut, 12)
        cyl((-0.4, 1.9, 0.45), 0.3, 0.04, marble)
        cyl((-0.4, 1.9, 0), 0.025, 0.45, brass, 16)
        for dx in (-0.08, 0.09):
            lathe((-0.4 + dx, 1.9, 0.49), [(0.001, 0), (0.035, 0), (0.008, 0.02), (0.008, 0.1), (0.045, 0.15), (0.04, 0.22)], glassm, 32)
        settee(2.6, 0.2, math.radians(90), 2.2)
        cyl((1.3, 0.2, 0.36), 0.42, 0.05, walnut)
        cyl((1.3, 0.2, 0), 0.06, 0.36, black, 16)
        for x in (-3.65, 3.65):
            for y in (-0.6, 2.7):
                plant(x, y, 0, 1.2, 2600, 0.5)
        # the unit behind the balcony
        box((0, -2.45, 3.05), (8.4, 2.0, 0.16), plaster, 0.03)
        box((0, -2.45, 1.5), (8.0, 0.1, 3.0), material('winglass', (0.04, 0.07, 0.08), 0.02, 0.9), 0)
        for x in (-4, -2, 0, 2, 4):
            box((x, -2.38, 1.5), (0.07, 0.08, 3.0), black, 0.008)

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
    so.visible_glossy = not deck  # the sky photo already has a sun to reflect
    az, elv = math.radians(108), math.radians(12)
    d = Vector((math.cos(elv) * math.cos(az), math.cos(elv) * math.sin(az), math.sin(elv)))
    so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if not deck:
        light((0, 0, 2.9), 26, 2.5)
        fill = light((0, 3.3, 1.6), 60, 3.0, (0.85, 0.88, 1.0))  # soft daylight through the glass
        fill.rotation_euler.x = -math.pi / 2

    cam = bpy.data.cameras.new('cam')
    cam.type = 'PANO'
    cam.panorama_type = 'EQUIRECTANGULAR'
    co = bpy.data.objects.new('cam', cam)
    root.objects.link(co)
    co.location = (0.2, -0.7 if not deck else -0.6, 1.5)
    co.rotation_euler = (math.pi / 2, 0, 0)  # centre of the image faces the sea
    scene.camera = co

    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = True
    scene.cycles.device = os.environ.get('RENDER_ON', 'GPU')
    scene.cycles.samples = int(SAMPLES)
    scene.cycles.use_denoising = True
    scene.cycles.sample_clamp_indirect = 8
    scene.render.resolution_x = int(WIDTH)
    scene.render.resolution_y = int(WIDTH) // 2
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -0.05 if deck else -0.3
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 90
    scene.render.filepath = f'{OUT}/{room}.jpg'
    bpy.ops.render.render(write_still=True)
    print('DONE', room, flush=True)

for r in ROOMS.split(','):
    build(r)
