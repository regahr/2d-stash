"""The minibus inside: walls with windows, two benches face to face, three cushions a side, hand rings, front seats."""
import math
from mathutils import Vector as V, Matrix
import kit as K
import timeline as T

FRONT_Y = -4.7                                                        # walls and ceiling run past the lens: no sky over the roof
WALL_BACK = .66
TEAL, PIPE, DARKT = '2E9C93', 'F2E6C9', '17625F'
RING_X, CUSH = .36, '1F7F7A'
RINGS = (.19, .44, .63)


class Cabin:
    def __init__(s):
        s.root = K.empty('cabin')
        r = s.root
        wall = K.mat(TEAL, .6, (.002, 14)); ceil = K.mat('EFE3C6', .7, (.002, 10)); floor = K.mat('5A4A3F', .8, (.003, 25))
        trim = K.mat(PIPE, .5, None); steel = K.mat('C9CCD2', .2, None, metal=.85); bench = K.mat(CUSH, .6, (.004, 7))
        depth = WALL_BACK - FRONT_Y; mid = (WALL_BACK + FRONT_Y) / 2
        box = lambda name, c, size, m, bv=0: K.G().box(c, size).obj(name, m, r, smooth=False, bevel=bv)
        box('floor', (0, mid, -.03), (1.5, depth, .06), floor)
        box('roof', (0, mid, 1.69), (1.56, depth, .06), ceil)
        rib = K.mat('D9CBA8', .7, None)
        for x in (-.63, .63): box('rib', (x, -1.1, 1.645), (.05, 3.5, .03), rib, .01)
        for y in (.30, -.55, -1.40, -2.25): box('cross', (0, y, 1.652), (1.44, .045, .022), rib, .008)
        K.G().ball((0, -.72, 1.662), .5, (.067, .113, .030)).obj('lamp', K.mat('FFF3DC', .3, None, emit=.7), r)
        y = WALL_BACK + .03                                           # back wall with the rear window hole
        box('back_lo', (0, y, .485), (1.5, .06, .97), wall)
        box('back_hi', (0, y, 1.575), (1.5, .06, .21), wall)
        for sx in (-1, 1): box('back_side', (sx * .635, y, 1.22), (.23, .06, .50), wall)
        for z in (.97, 1.47): K.G().cap((-.51, WALL_BACK - .004, z), (.51, WALL_BACK - .004, z), .017).obj('frame', trim, r)
        for x in (-.52, .52): K.G().cap((x, WALL_BACK - .004, .97), (x, WALL_BACK - .004, 1.47), .017).obj('frame', trim, r)
        for sx in (-1, 1):                                            # side walls, windows
            x = sx * .75
            box('side_lo', (x, mid, .485), (.06, depth, .97), wall)
            box('side_hi', (x, mid, 1.54), (.06, depth, .24), wall)
            for ya in (WALL_BACK, -.12, -.90, -1.68, -2.46, -3.24, -4.02): box('post', (x, ya - .04, 1.195), (.062, .09, .46), wall)
            for z in (.97, 1.42): K.G().cap((sx * .718, WALL_BACK, z), (sx * .718, FRONT_Y, z), .012).obj('sill', trim, r)
        for sx in (-1, 1):
            box('base', (sx * .55, -.56, .18), (.34, 1.95, .36), K.mat(DARKT, .7, (.003, 12)), .02)
            box('seat', (sx * .525, -.56, .385), (.40, 1.98, .06), bench, .022)
        pipe = K.mat('F7EBCB', .55, None)
        for sx in (-1, 1):                                            # straight bench; piping round each cushion, clear gaps
            col = K.mat('C4483C' if sx > 0 else CUSH, .65, (.004, 9))
            for cy in T.CUSHION_Y:
                box('backc', (sx * .675, cy, .77), (.085, .43, .50), col, .035)
                box('seatc', (sx * .500, cy, .428), (.335, .42, .045), col, .018)
                for z, x in ((.52, .628), (1.02, .628), (.455, .334), (.455, .666)):
                    K.G().cap((sx * x, cy - .205, z), (sx * x, cy + .205, z), .0125).obj('pipe', pipe, r)
                for yy in (cy - .205, cy + .205):
                    K.G().cap((sx * .628, yy, .52), (sx * .628, yy, 1.02), .0125).obj('pipe', pipe, r)
                    K.G().cap((sx * .334, yy, .455), (sx * .666, yy, .455), .0125).obj('pipe', pipe, r)
        for x in (-RING_X, RING_X): K.G().cap((x, WALL_BACK, 1.63), (x, -2.6, 1.63), .013).obj('rail', steel, r)
        s.rings = []
        for cy, rx in zip(T.CUSHION_Y, RINGS):                          # one over each seat, apart in the wide view
            K.G().cap((RING_X, cy, 1.63), (rx, cy, 1.63), .009).obj('arm', steel, r)
            e = K.empty('ringp', r); e.location = (rx, cy, 1.625)
            K.G().cap((0, 0, 0), (0, 0, -.045), .012).obj('strap', K.mat('2B1D19', .8, None), e)
            K.G().torus((0, 0, -.097), .050, .011).obj('ring', K.mat('F2E6C9', .35, None), e)
            s.rings.append(e)
        K.G().box((0, WALL_BACK - .012, 1.578), (.15, .012, .046)).obj('sticker', K.mat('8FC9C1', .4, None), r, smooth=False, bevel=.004)
        s.front = K.empty('front'); s.pass_seat = K.empty('pass_seat')
        dk = K.mat('2F3438', .6, (.003, 14))
        K.G().box((-.56, -1.66, .42), (.44, .10, .50)).obj('dseat', dk, s.front, bevel=.045)
        K.G().torus((-.56, -2.36, .72), .16, .022).obj('wheel', K.mat('1B1B1F', .5, None), s.front)
        K.G().cap((-.36, -2.14, .24), (-.36, -2.14, .44), .016).ball((-.36, -2.14, .47), .034).obj('knob', K.mat('1B1B1F', .35, None), s.front)
        K.G().box((.46, -1.68, .46), (.44, .10, .48)).obj('pseat', dk, s.pass_seat, bevel=.045)

    def set(s, t):
        K.show(s.front, T.front_on(t)); K.show(s.pass_seat, T.front_on(t) and t >= T.FRONT[0][0])
        hit = (T.HIT['palm1'], T.HIT['palm2'], T.HIT['palm3'])
        fly = (T.HIT['leave'], T.HIT['seat2'], T.HIT['seat3'])
        for i, (e, ring_hit, f) in enumerate(zip(s.rings, hit, fly)):
            a = 2.5 * math.sin(t * 2 * math.pi * .85 + i * 1.3) + .8 * T.tip(t - .1)     # they never hang dead still
            for t0, amp in ((ring_hit, 20), (f, 25)):
                if t0 <= t < t0 + 1.2: a += amp * math.sin((t - t0) * 2 * math.pi * 2.2) * (1 - (t - t0) / 1.2)
            e.rotation_euler = (math.radians(a), 0, 0)
