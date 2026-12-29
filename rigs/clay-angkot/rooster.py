"""AYAM, the star: head and neck in clay, real eyes with lids, a beak that opens, comb, wattles, flat feathers, and the striped bag."""
import math, random
from mathutils import Vector as V, Matrix
import kit as K

SC = 1.30                                                             # a touch bigger than drawn, so he reads on a phone
NECK = .19


class Rooster:
    def __init__(s):
        rnd = random.Random(3)
        skinA = K.mat('B4561F', .7, (.003, 22)); comb = K.mat('D8362A', .55, (.003, 22), sss=.25)
        beak = K.mat('E8B64A', .4, (.001, 40)); iris = K.mat('F08A24', .25, None, emit=.15); black = K.mat('0E0B0A', .12, None)
        white = K.mat('FFFFFF', .3, None, emit=.8)
        s.neck, s.head = K.empty('ayam_neck'), K.empty('ayam_head')
        K.G().cap((0, 0, -.02), (0, 0, NECK * .55), .046, .030).cap((0, 0, NECK * .55), (0, 0, NECK), .030, .030).obj('neck', skinA, s.neck, melt=.006)
        cols = ('8C3B1C', 'B4561F', 'E0912F')                          # flat feathers, three rings, long hackles hanging down
        for ring, (z, rr, n) in enumerate(((.030, .047, 12), (.072, .037, 11), (.112, .032, 9))):
            g = K.G()
            for i in range(n):
                a = 2 * math.pi * (i + .5 * ring) / n; u = V((math.cos(a), math.sin(a), 0))
                p0 = u * (rr - .012) + V((0, 0, z + .045)); p1 = u * (rr + .008) + V((0, 0, z - .015 - .012 * rnd.random()))
                pm = u * (rr + .007) + V((0, 0, z + .015))
                g.cap(p0, pm, .006, .014, 10, 3).cap(pm, p1, .014, .002, 10, 3)
            g.obj('feathers%d' % ring, K.mat(cols[ring], .5, (.0015, 70)), s.neck)
        h = s.head
        g = K.G().ball((0, 0, 0), .046).ball((.022, 0, -.006), .033)
        g.obj('ahead', K.mat('D9822A', .65, (.003, 22)), h, melt=.0045)
        g = K.G()
        for i, (x, z, r) in enumerate(((.038, .050, .016), (.016, .066, .021), (-.008, .070, .022), (-.030, .058, .019), (-.046, .036, .015))):
            x, z, r = x * 1.15, z * 1.12, r * 1.22; g.ball((x, 0, z), r, (1, .55, 1.15)); g.cap((x * .7, 0, z * .55), (x, 0, z), r * .75, r * .55)
        g.obj('comb', comb, h, melt=.004, soft=1)
        g = K.G()
        for sy in (-1, 1):
            g.cap((.038, sy * .012, -.032), (.036, sy * .018, -.076), .009, .018)
        g.obj('wattle', comb, h, melt=.0035)
        s.up = K.empty('beak_up', h); s.lo = K.empty('beak_lo', h)
        s.up.location = (.036, 0, -.002); s.lo.location = (.036, 0, -.014)
        K.G().cap((0, 0, .002), (.052, 0, .001), .021, .011).cap((.052, 0, .001), (.086, 0, -.010), .011, .0025).obj('bup', beak, s.up, melt=.0028, soft=1)
        K.G().cap((0, 0, -.001), (.068, 0, -.004), .013, .003).obj('blo', K.mat('C9932F', .45, (.001, 40)), s.lo, melt=.0025, soft=1)
        s.lids = []
        for sy in (-1, 1):
            E = K.empty('aeye', h); E.location = (.018, sy * .037, .010)
            E.rotation_euler = (0, 0, sy * math.radians(62))            # looks out to the side, a little forward
            K.G().ball((0, 0, 0), .0165).obj('white', K.mat('F6E7C4', .2, None), E)
            K.G().ball((.0095, 0, 0), .0112, (.7, 1, 1)).obj('iris', iris, E)
            K.G().ball((.0158, 0, 0), .0066, (.5, 1, 1)).obj('pupil', black, E)
            K.G().ball((.0192, .004, .004), .0026).obj('spark', white, E)
            lid = K.empty('lid', E)                                     # lower lid: a half shell that climbs
            g = K.G(); R = .0180
            rows = [[V((R * math.cos(b) * math.cos(a), R * math.cos(b) * math.sin(a), R * math.sin(b)))
                     for a in [(-1.5 + 3.0 * i / 15) for i in range(16)]] for b in [(-1.5 + 1.5 * j / 8) for j in range(9)]]
            g.rings(rows, 16, cap=False); g.obj('lidm', skinA, lid)
            s.lids.append(lid)
            K.G().cap((.000, 0, .020), (.026, -sy * .004, .014), .0048, .0035).obj('lidline', K.mat('5A2410', .7, None), E)   # flat stern brow
        s.tail = K.empty('ayam_tail')                                   # long sickle feathers: up, over, and drooping
        for i, (top, far, low, col) in enumerate(((.20, .17, .03, '16302B'), (.165, .19, -.01, '1F5A4A'), (.13, .17, -.035, '16302B'),
                                                  (.215, .11, .09, '1F5A4A'), (.09, .14, -.045, '16302B'))):
            y = (i - 2) * .016; g = K.G()
            p0, p1, p2 = V((0, y * .3, -.02)), V((.035, y, top * 1.45)), V((far, y * 1.6, low))
            q = [p0 * (1 - u) ** 2 + p1 * 2 * u * (1 - u) + p2 * u * u for u in (j / 9 for j in range(10))]
            for j in range(9):
                r0, r1 = (.005 + .017 * math.sin(math.pi * min(.95, (k + .8) / 10.5)) for k in (j, j + 1))
                g.cap(q[j], q[j + 1], r0, r1, 10, 3)
            g.obj('tail%d' % i, K.mat(col, .28, (.001, 60)), s.tail, melt=.0045)
        s.bag = K.empty('bag')
        g = dict()
        cols = ('D8362A', 'F2E6C9', '2456A6', 'F2E6C9')
        for i in range(10):
            x = -.12 + .024 * (i + .5)
            g.setdefault(cols[i % 4], K.G()).box((x, 0, 0), (.0245, .17, .215))
        for c, b in g.items(): b.obj('stripe' + c, K.mat(c, .85, (.0012, 130)), s.bag, smooth=False)
        rim = K.G()
        for sy in (-1, 1): rim.cap((-.115, sy * .085, .11), (.115, sy * .085, .11), .010)
        for sx in (-1, 1): rim.cap((sx * .118, -.085, .11), (sx * .118, .085, .11), .010)
        rim.obj('rim', K.mat('C9932F', .9, (.002, 120)), s.bag)
        s.parts = (s.neck, s.head, s.tail)

    def set(s, st, bag=None):
        for o in s.parts + (s.bag,): K.show(o, st['visible'])
        if not st['visible']: return
        head, base, d = V(st['head']), V(st['base']), V(st['dir']).normalized()
        axis = head - base; L = axis.length; z = axis / L
        y = z.cross(d); y = y.normalized() if y.length > 1e-4 else z.orthogonal().normalized()
        x = y.cross(z)
        tr = K.basis(x, y, z, head - z * (NECK * SC))                   # the neck never stretches: it slides in the bag
        s.neck.matrix_world = tr @ Matrix.Scale(SC, 4)
        side = d.cross(V((0, 0, 1))); side = -side.normalized() if side.length > 1e-4 else V((0, 1, 0))
        up = d.cross(side).normalized()
        if up.z < 0: up, side = -up, -side
        th = 1 + .25 * math.sin(math.pi * st['throat'])
        s.head.matrix_world = K.basis(d, side, up, head) @ Matrix.Scale(SC, 4)
        s.neck.matrix_world = tr @ Matrix.Diagonal((SC * th, SC * th, SC, 1))
        op = st['open']
        s.up.rotation_euler = (0, -op * math.radians(22), 0)
        s.lo.rotation_euler = (0, op * math.radians(34), 0)
        for lid in s.lids:                                              # the lower lid climbs for a blink
            lid.scale = (1, 1, 1); lid.rotation_euler = (0, math.radians(-88 if st['lid'] else -5), 0)
        b = V(bag) if bag is not None else base - V((0, 0, .10))
        b = V((b.x, min(b.y, base.y - .006), b.z))                  # the bag sits round the neck, never behind it
        s.bag.location = b
        s.tail.location = b + V((.075, .045, .085))
