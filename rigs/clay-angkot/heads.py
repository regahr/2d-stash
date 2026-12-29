"""The three heads and their faces. Head space: centre at the origin, face towards +y, his own right is +x.
Clay look of the approved hiker (bean eyes with a glint, clay brows, simple mouths), never a ball head."""
import math
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
import kit as K

SPEC = dict(
    MAS=dict(skin='DDA67C', hair='2A1B16', skull=(.170, (1, 1.02, 1.12)), jaw=(.128, (0, .012, -.105)), chin=(.050, (0, .085, -.185)), nose=.026, mz=-.112),
    BAPAK=dict(skin='B97B52', hair='8B8580', skull=(.168, (1, 1.02, 1.10)), jaw=(.136, (0, .014, -.108)), chin=(.055, (0, .088, -.188)), nose=.036, mz=-.130),
    SOPIR=dict(skin='A56B43', hair='2A1B16', skull=(.170, (1, 1.02, 1.08)), jaw=(.140, (0, .014, -.104)), chin=(.056, (0, .086, -.182)), nose=.036, mz=-.118))
RED = '5A1F1C'


class Head:
    def __init__(s, who):
        s.who = who; c = SPEC[who]; s.c = c
        s.root = K.empty('head_' + who)
        skin = K.mat(c['skin'], .7, (.0016, 30), sss=.12)
        g = K.G()
        g.ball((0, 0, .012), c['skull'][0], c['skull'][1])
        g.ball(c['jaw'][1], c['jaw'][0])
        cx, cy, cz = c['chin'][1]; g.ball((cx, cy - .016, cz + .008), c['chin'][0])
        head = g.obj('skull' + who, skin, s.root, melt=.0075, soft=12)
        s.bvh = BVHTree.FromPolygons([v.co.copy() for v in head.data.vertices], [list(p.vertices) for p in head.data.polygons])
        ears = K.G()
        for sx in (-1, 1):
            ears.ball((sx * .172, -.005, -.02), .043, (.55, 1, 1.25))
        ears.obj('ears' + who, skin, s.root, melt=.005)
        K.G().cap((0, -.02, -.29), (0, -.01, -.13), .062).obj('neck' + who, skin, s.root)
        nr = c['nose']; ny = s.surf(0, -.035)
        n = K.G().ball((0, ny + nr * .45, -.042), nr, (1, .95, .95))
        n.cap((0, ny - .012, .012), (0, ny + nr * .35, -.034), nr * .55, nr * .75)
        n.obj('nose' + who, skin, s.root, melt=.0045)
        s.eyes, s.brows, s.mouths = {}, {}, {}
        if who != 'SOPIR': s._eyes()
        s._brows(); s._mouths()
        getattr(s, '_' + who.lower())()

    def surf(s, x, z, lift=0.):
        hit = s.bvh.ray_cast(V((x, 1., z)), V((0, -1, 0)))[0]
        return (hit.y if hit else .12) + lift

    def _eyes(s):
        black = K.mat('17110E', .22, None); white = K.mat('FFFFFF', .3, None, emit=.8)
        for sx in (-1, 1):
            e = K.G().ball((0, 0, 0), .027, (1, .62, 1.25)).obj('eye', black, s.root)
            K.G().ball((-.008, .016, .012), .0068, (1, .7, 1)).obj('glint', white, e)
            s.eyes[sx] = e

    def _brows(s):
        dark = K.mat('1E1410' if s.who != 'BAPAK' else '3A3330', .8, (.0012, 90))
        for sx in (-1, 1):
            g = K.G(); r = .0125 if s.who == 'BAPAK' else .011
            g.cap((-.036, 0, 0), (0, .006, .006), r * .9, r * 1.15).cap((0, .006, .006), (.036, -.006, 0), r * 1.15, r * .7)
            s.brows[sx] = g.obj('brow', dark, s.root, melt=.0035)

    def _line(s, pts, radii, lift=.004):
        g = K.G(); q = [V((x, s.surf(x, s.c['mz'] + z, lift), s.c['mz'] + z)) for x, z in pts]
        for i in range(len(q) - 1): g.cap(q[i], q[i + 1], radii[i], radii[i + 1], 12, 4)
        return g

    def _mouths(s):
        red = K.mat(RED, .7, None); cream = K.mat('F4EFE4', .5, None)
        lines = dict(flat=[(-.040, .002), (-.015, -.004), (.015, -.004), (.040, .002)],
                     smile=[(-.050, .014), (-.020, -.010), (.020, -.010), (.050, .014)],
                     frown=[(-.040, -.014), (-.016, .004), (.016, .004), (.040, -.014)])
        for name, pts in lines.items():
            s.mouths[name] = s._line(pts, (.0065, .0095, .0095, .0065)).obj('m_' + name, red, s.root, melt=.003, soft=1)
        for name, (w, h) in dict(o=(.040, .046), a=(.056, .064), e=(.076, .032)).items():
            mz = s.c['mz']; y = s.surf(0, mz, 0)
            o = K.G().ball((0, y - .004, mz), .5, (w, .022, h)).obj('m_' + name, red, s.root)
            if name != 'o':
                K.G().cap((-w * .28, y + .006, mz + h * .28), (w * .28, y + .006, mz + h * .28), .0065).obj('tooth', cream, o)
            s.mouths[name] = o

    def _moustache(s, hexc, k, z0):
        g = K.G()
        for sx in (-1, 1):
            pts = [V((sx * x * k, s.surf(sx * x * k, z0 + z, .010), z0 + z)) for x, z in ((.006, 0), (.048, -.008), (.090, -.024), (.112, -.014))]
            for a, b, r0, r1 in zip(pts, pts[1:], (.022, .021, .012), (.021, .012, .005)): g.cap(a, b, r0 * k, r1 * k, 14, 4)
        g.obj('tache', K.mat(hexc, .85, (.002, 80)), s.root, melt=.0035)

    def _mas(s):
        hair = K.mat(s.c['hair'], .65, (.0035, 45))
        s.mop, s.flat = K.empty('mop', s.root), K.empty('combed', s.root)
        g = K.G()
        g.ball((0, -.040, .085), .172, (1.04, 1.02, .90))
        g.ball((0, -.080, -.020), .140, (1.12, .85, 1.0))
        for x, y, z, r in ((-.11, .03, .16, .068), (-.04, .06, .19, .075), (.055, .05, .185, .070), (.12, .00, .14, .062), (-.14, -.03, .10, .060),
                           (.145, -.05, .08, .055), (.0, -.05, .215, .070), (-.075, -.08, .19, .072), (.08, -.09, .18, .070)):
            g.ball((x, y, z), r)
        for i in range(8):                                   # locks falling to one side over the brow
            u = i / 7; x = -.135 + .235 * u; z = .175 - .020 * math.sin(u * 3)
            g.cap((x, .070, z + .012), (x + .045, max(s.surf(x + .045, .118), .09) + .004, .120 + .018 * u), .030, .010, 12, 4)
        for x, z, dx in ((-.03, .235, -.03), (.03, .245, .025), (.09, .215, .05)):
            g.cap((x, -.02, z - .01), (x + dx, .0, z + .024), .032, .012, 12, 4)
        g.obj('mop', hair, s.mop, melt=.0065, soft=1)
        f = K.G()
        f.ball((0, -.028, .075), .171, (1.03, 1.04, .94)); f.ball((0, -.075, -.010), .138, (1.12, .85, 1.0))
        for i in range(6):
            x = -.12 + .042 * i
            f.cap((x - .03, -.01, .200 - 1.6 * x * x), (x + .012, max(s.surf(x + .025, .125), .085), .132 - .8 * x * x), .030, .016, 12, 4)
        f.obj('combed', K.mat(s.c['hair'], .38, (.0015, 45)), s.flat, melt=.0065, soft=3)

    def _bapak(s):
        g = K.G()
        for sx in (-1, 1):
            for y, z, r in ((.020, .055, .040), (-.045, .040, .058), (-.095, -.010, .055), (-.040, -.015, .040)):
                g.ball((sx * .140, y, z), r)
        g.ball((0, -.095, .010), .125, (1.15, .85, .95))
        g.obj('sidehair', K.mat('8B8580', .8, (.004, 60)), s.root, melt=.006, soft=1)
        p = K.G().lathe([(.112, .166, .170), (.127, .175, .179), (.215, .169, .175), (.286, .150, .165), (.304, .130, .148), (.292, .02, .02)], 40, (0, -.01, 0))
        p.obj('peci', K.mat('1B1B1F', .88, (.0012, 140)), s.root, bevel=.008)
        s._moustache('4A423D', 1.15, -.085)

    def _sopir(s):
        cap = K.mat('F0B93A', .8, (.002, 60))
        s.cap = K.empty('caproot', s.root)
        g = K.G().lathe([(.088, .177, .183), (.130, .178, .184), (.175, .160, .168), (.208, .110, .118), (.220, .02, .02)], 40, (0, -.008, 0))
        g.obj('cap', cap, s.cap)
        K.G().torus((0, -.008, .098), .178, .008, 'z').obj('band', K.mat('B07C16', .8, None), s.cap)
        K.G().ball((0, -.008, .222), .018).obj('button', cap, s.cap)
        K.G().ball((0, .190, .100), .5, (.25, .20, .022)).obj('brim', cap, s.cap)
        dark = K.mat('15151A', .12, None)
        y = s.surf(.062, .024)
        gl = K.G()
        for sx in (-1, 1): gl.ball((sx * .066, y + .014, .022), .5, (.108, .030, .072))
        gl.cap((-.02, y + .022, .035), (.02, y + .022, .035), .007)
        for sx in (-1, 1): gl.cap((sx * .115, y + .012, .03), (sx * .175, -.01, .01), .007)
        gl.obj('glasses', dark, s.root)
        bd = K.G()
        for x, z, r in ((0, -.185, .052), (-.05, -.172, .042), (.05, -.172, .042)): bd.ball((x, s.surf(x, z, -.022), z), r, (1, .8, .8))
        bd.obj('beard', K.mat('2A1B16', .9, (.004, 70)), s.root, melt=.005)
        K.G().torus((0, -.02, -.235), .085, .030, 'z').obj('towel', K.mat('F6F3EA', .95, (.003, 90)), s.root)

    def set(s, st, world):
        s.root.matrix_world = world
        ex, ez = st.get('eye', (0, 0)); inner, outer = st.get('brow', (0, 0))
        for sx, e in s.eyes.items():                        # picture offsets: + = picture right = his own -x
            x = sx * .063 - ex; z = .020 + ez
            e.location = (x, s.surf(x, z, .004), z); e.scale = (1.1, 1, .2 if st.get('blink') else 1)
            for g in e.children: g.hide_render = g.hide_viewport = bool(st.get('blink'))
        up = .020 if s.who == 'SOPIR' else 0.
        for sx, b in s.brows.items():
            x = sx * .064; z = (.076 if s.who == 'BAPAK' else .084) + up + (inner + outer) / 2
            b.location = (x, s.surf(x, z, .010), z)
            b.rotation_euler = (0, -sx * math.atan2(outer - inner, .07), 0)
            b.scale = (sx, 1, 1)
        for name, o in s.mouths.items(): K.show(o, name == st.get('mouth', 'flat'))
        if s.who == 'MAS':
            K.show(s.mop, st['day'] != 3); K.show(s.flat, st['day'] == 3)
        if s.who == 'SOPIR':
            a = math.radians(st.get('cap_tip', 0.))
            s.cap.matrix_basis = Matrix.Translation((0, .10, .10)) @ Matrix.Rotation(-a, 4, 'X') @ Matrix.Translation((0, -.10, -.10))
