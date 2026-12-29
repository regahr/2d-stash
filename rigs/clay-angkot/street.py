"""The street behind the windows: a loop of 63.36 m that moves, the KAMPUS board, and the footbridge at each dark beat."""
import math, random
from mathutils import Vector as V, Matrix
import kit as K
import letters as LT
import timeline as T

LOOP = 63.36
flat = lambda c: K.mat(c, .9, None)


class Street:
    def __init__(s):
        rnd = random.Random(11)
        s.root = K.empty('street'); r = s.root
        for name, c, size, col in (('road', (-1.8, 0, -.49), (5.4, 200, .06), '6F6A66'), ('kerb', (1.25, 0, -.45), (.7, 200, .08), 'C9BFAE'),
                                   ('kerb2', (-4.9, 0, -.45), (.8, 200, .08), 'C9BFAE'), ('grass', (6, 0, -.50), (9, 200, .06), '7FA85A'),
                                   ('grass2', (-10, 0, -.50), (10, 200, .06), '7FA85A')):
            K.G().box(c, size).obj(name, flat(col), r, smooth=False)
        groups = {}

        def put(g, col):                                              # one mesh per colour
            into = groups.setdefault(col, K.G()); n = len(into.v); into.v += g.v; into.f += [tuple(n + i for i in f) for f in g.f]
        cols = ('E7B58C', '9CC3B8', 'E6D08F', 'C9A0A8', 'A9BFD9')
        for side, x0 in ((1, 4.6), (-1, -7.4)):
            y, i = 0., 0
            while y < LOOP - 3:
                w = min(rnd.uniform(3.2, 5.2), LOOP - y); h = rnd.uniform(1.7, 3.0)
                put(K.G().box((x0, y + w / 2, h / 2 - .45), (2.6, w - .3, h)), cols[(i + (side > 0)) % 5])
                put(K.G().box((x0 - side * .15, y + w / 2, h - .40), (3.0, w - .15, .22)), 'B5573A')
                put(K.G().box((x0 - side * 1.31, y + w / 2, .35), (.05, w * .45, 1.1)), '5A4A3F')
                y += w; i += 1
        for i in range(14):
            y = i * LOOP / 14 + rnd.uniform(-1, 1); x = (2.6, -5.0)[i % 2]
            put(K.G().cap((x, y, -.45), (x, y, .9), .09, .07, 10, 3), '6B4A2F')
            put(K.G().ball((x, y, 1.45), .55, (1, 1, 1.05), 14, 9).ball((x + .25, y + .3, 1.15), .36, seg=12, ring=8), ('5E8F4E', '7FA85A')[i % 4 // 2])
        for i in range(6):
            put(K.G().cap((1.75, i * 10.56, -.45), (1.75, i * 10.56, 2.6), .045, .035, 8, 3), '8B8F94')
        for i in range(10):
            put(K.G().ball((18 if i % 2 else -22, i * LOOP / 10, -1.5), rnd.uniform(4, 6), (1, 1.4, .8), 16, 10), 'A9C4C6')
        for col, g in groups.items():
            o = g.obj('st' + col, flat(col), r, smooth=False)
            for k in (-2, -1, 1):
                c = o.copy(); K.link(c, r); c.location = (0, k * LOOP, 0)
        for y, word in ((14.0, 'FOTOKOPI'), (38.0, 'WARTEG')):
            for k in (-1, 0):
                e = K.empty('sign', r); e.location = (3.15, y + k * LOOP, 1.15)
                K.G().box((0, .03, 0), (1.25, .05, .34)).obj('signp', flat('F2E6C9'), e, smooth=False)
                LT.label(word, .24, 'D8362A', e, (0, -.01, 0), cond=True)
        s.board = K.empty('board')
        K.G().box((0, 0, 0), (1.35, .05, .55)).obj('panel', K.mat('2456A6', .5, None, emit=.25), s.board, smooth=False, bevel=.02)
        LT.label('KAMPUS', .30, 'FFFFFF', s.board, (0, -.032, 0), cond=True, fit=1.16, emit=.6)
        s.posts = [K.G().cap((0, 0, 0), (0, 0, 1), .028, .028, 10, 3).obj('post', K.mat('C9CCD2', .3, None, metal=.6), None) for _ in range(2)]
        s.bridge = K.empty('bridge')
        g = K.G()
        g.box((-1.0, 0, 0), (14, 2.6, .22)).box((-1.0, -1.25, .62), (14, .08, .06))
        for i in range(15): g.box((-7.5 + i * .9, -1.25, .32), (.05, .05, .6))
        g.obj('deck', flat('8FA39B'), s.bridge, smooth=False)

    def set(s, t):
        yaw = Matrix.Rotation(-math.radians(T.streetyaw(t)), 4, 'Z')
        s.root.matrix_world = yaw @ Matrix.Translation((0, T.s(t) % LOOP, 0))
        x, z, hw, hh = T.board_at(t); by = T.board_y(t)
        show = by < 60
        K.show(s.board, show)
        s.board.matrix_world = yaw @ Matrix.Translation((x, by, z)) @ Matrix.Diagonal((hw / .675, 1, hh / .275, 1))
        for o, px in zip(s.posts, (x - hw * .55, x + hw * .75)):
            o.matrix_world = (yaw @ Matrix.Translation((px, by + .03, -.45)) @ Matrix.Diagonal((1, 1, z - hh + .48, 1))) if show else K.GONE
        near = [d for d in T.DARK if abs(t - d) < 1.6]
        if near: s.bridge.matrix_world = Matrix.Translation((0, (t - near[0]) * 5.5, 2.75))
        K.show(s.bridge, bool(near))
