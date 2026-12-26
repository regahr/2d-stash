"""Points and faces of the plain shapes the hiker is made of: capsule, ball, box, rings, torus."""
import math
import bmesh
from mathutils import Vector, Matrix, Quaternion


def _capsule(v, f, a, b, r0, r1, seg=20, k=6):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    ax = d.normalized() if L > 1e-6 else Vector((0, 0, 1)); u = ax.orthogonal().normalized(); w = ax.cross(u)
    pr = [(-r0 * math.cos(math.pi / 2 * i / k), r0 * math.sin(math.pi / 2 * i / k)) for i in range(k + 1)]
    pr += [(L + r1 * math.sin(math.pi / 2 * i / k), r1 * math.cos(math.pi / 2 * i / k)) for i in range(k + 1)]
    n = len(v)
    v += [tuple(a + ax * z + (u * math.cos(2 * math.pi * i / seg) + w * math.sin(2 * math.pi * i / seg)) * max(r, 1e-3)) for z, r in pr for i in range(seg)]
    f += [tuple(n + q for q in (j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)) for j in range(len(pr) - 1) for i in range(seg)]
    f.append(tuple(range(n, n + seg))[::-1]); f.append(tuple(range(n + (len(pr) - 1) * seg, n + len(pr) * seg)))


def _rings(v, f, prof, seg=40):
    n = len(v)
    v += [(rx * math.cos(2 * math.pi * i / seg), ry * math.sin(2 * math.pi * i / seg), z) for z, rx, ry in prof for i in range(seg)]
    f += [tuple(n + q for q in (j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)) for j in range(len(prof) - 1) for i in range(seg)]
    f.append(tuple(range(n, n + seg))[::-1]); f.append(tuple(range(n + (len(prof) - 1) * seg, n + len(prof) * seg)))


def _ball(v, f, c, r, s):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r)
    bm.verts.index_update(); n = len(v)
    v += [(c[0] + p.co.x * s[0], c[1] + p.co.y * s[1], c[2] + p.co.z * s[2]) for p in bm.verts]
    f += [tuple(n + q.index for q in fc.verts) for fc in bm.faces]; bm.free()


def _box(v, f, size, at, bevel):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for p in bm.verts: p.co = (p.co.x * size[0] + at[0], p.co.y * size[1] + at[1], p.co.z * size[2] + at[2])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=3, affect='EDGES', profile=.5)
    bm.verts.index_update(); n = len(v)
    v += [tuple(p.co) for p in bm.verts]; f += [tuple(n + q.index for q in fc.verts) for fc in bm.faces]; bm.free()


def _torus(v, f, c, R, r, axis='z', seg=36, m=10):
    n = len(v)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(m):
            b = 2 * math.pi * j / m
            x, y, z = (R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)
            if axis == 'y': x, y, z = x, z, y
            v.append((c[0] + x, c[1] + y, c[2] + z))
    f += [tuple(n + q for q in (i * m + j, ((i + 1) % seg) * m + j, ((i + 1) % seg) * m + (j + 1) % m, i * m + (j + 1) % m)) for i in range(seg) for j in range(m)]
