# Palm and bush meshes, shared with rooms.py. Set `trunk` and `leaves` before calling.
import math, random
import bpy
from mathutils import Vector
trunk, leaves = None, []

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

