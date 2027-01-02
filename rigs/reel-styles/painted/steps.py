"""The four making-step pictures of the 2.3 s moment: python steps.py"""
import numpy as np
import skia as sk

import actors as A
import paint as P

T = 2.3
W, H = 1080, 1920
SHADOW = P.__doc__.startswith('Style "shadow"')


def surface():
    s = sk.Surface(W, H)
    return s, s.getCanvas()


def pixels(s):
    return s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType).copy()


def save(a, name):
    sk.Image.fromarray(a, colorType=sk.kRGBA_8888_ColorType).save(name, sk.kPNG)


# ---------------------------------------------------------------- 1: the bare shapes, straight from actors.py
def shapes():
    surf, c = surface()
    c.clear(P.c4('#5d6b5c' if SHADOW else '#efe4cf'))
    s = A.state(T)

    def put(path):
        if SHADOW:
            P.fill(c, path, '#060a07')
        else:
            P.fill(c, path, '#fbf6ea')
            P.line(c, path, '#3a2c28', 7)
    with A.Layer(c, T, 1.25):
        p = A.person(s)
        for k in ('torso', 'neck', 'ears', 'ear', 'face', 'hair'):
            if k in p:
                put(p[k])
        if not SHADOW:
            e = A.eyes(s, p)
            for x, y, rx, ry in e['eyes']:
                put(P.oval(x, y, rx, ry))
            mx, my, mw, mh = e['mouth']
            put(P.oval(mx, my + 3, mw, mh))
    with A.Layer(c, T, 1.0):
        desk = P.poly([(-200, A.BACK), (A.EDGE - 8, A.BACK), (A.EDGE + 8, A.FRONT), (A.EDGE + 6, 1326), (-200, 1326)])
        for x0, x1 in ((64, 112), (A.EDGE - 58, A.EDGE - 10)):
            put(P.poly([(x0, 1320), (x1, 1320), (x1 - 8, 1668), (x0 + 8, 1668)]))
        put(desk)
        put(P.poly([(88, 966), (420, 960), (462, 1224), (132, 1230)]))
        k = A.cat(s)
        for part in ('tail', 'body', 'haunch', 'leg', 'foot_back', 'ears', 'head'):
            put(k[part])
        put(P.union(k['arm'], k['paw']))
        x, y, r = s['cup']
        body, handle = A.cup_shapes()
        with P.G(c, x, y, 1, r):
            P.line(c, handle, '#060a07' if SHADOW else '#3a2c28', 24)
            put(body)
    return pixels(surf)


# ---------------------------------------------------------------- plain versions of the real drawing, by switching parts off
class Patch:
    def __init__(self, **new):
        self.new = new

    def __enter__(self):
        self.old = {k: getattr(P, k) for k in self.new if hasattr(P, k)}
        for k in self.old:
            setattr(P, k, self.new[k])

    def __exit__(self, *_):
        for k, v in self.old.items():
            setattr(P, k, v)


def none(*a, **k):
    pass


class Flat:
    rim = '#000000'
    to = (0, 0)

    def lit(self, base):
        return base

    def shade(self, base):
        return base


def flat_soft(c, path, colour, a, blur, blend=None):
    if a >= .9 and not blend:
        P.fill(c, path, colour)


def flat_wall(c, t):
    P.fill(c, P.rect(-300, -300, 1700, 2300), '#9a6456')


def flat_patch():
    if SHADOW:                                   # lamp light on the wall and dark shapes, no lit lines yet
        return Patch(rim=none, tufts=none, cone=none, near=none, finish=none)
    return Patch(L=Flat(), TO=(0, 0), soft=flat_soft, glow=none, brush=none, tufts=none, haloed=none, wall=flat_wall)


# ---------------------------------------------------------------- 2: the flat layers, pulled apart in space
def room(c, s):
    if SHADOW:
        with A.Layer(c, T, 3.0):
            P.wall(c, T)
            P.shelf(c)
            P.window(c, T)
        with A.Layer(c, T, 2.2):
            P.curtain(c, T)
        with A.Layer(c, T, 1.6):
            P.floor(c)
    else:
        with A.Layer(c, T, 7.0):
            P.sky(c, T)
        with A.Layer(c, T, 3.0):
            c.save()
            c.clipPath(P.rect(*P.WIN), sk.ClipOp.kDifference, True)
            P.wall(c, T)
            P.shelf(c)
            c.restore()
            P.frame(c)
        with A.Layer(c, T, 2.2):
            P.curtain(c, T)
        with A.Layer(c, T, 1.6):
            P.floor(c)


def man(c, s):
    with A.Layer(c, T, 1.25):
        P.person(c, s)


def front(c, s):
    with A.Layer(c, T, 1.0):
        P.desk(c)
        if SHADOW:
            P.lamp_stand(c)
        P.laptop(c, s)
        P.cat(c, s)
        P.cup(c, s)
        P.cat_arm(c, s)


def layers():
    surf, c = surface()
    c.clear(P.c4('#0b0f14' if SHADOW else '#1d2133'))
    s = A.state(T)
    sheets = []
    with flat_patch():
        for draw in (room, man, front):
            a, ac = surface()
            ac.clear(0)
            draw(ac, s)
            sheets.append(a.makeImageSnapshot())
    src = [(0, 340), (1080, 340), (1080, 1400), (0, 1400)]
    w, h, lift = 590, 600, 80
    quads = []
    for i in range(3):
        x, y = 50 + 195 * i, 545 + 135 * i
        quads.append([(x, y), (x + w, y - lift), (x + w, y - lift + h), (x, y + h)])
    edge = '#d6ff66' if SHADOW else '#ffe2b0'
    for k in (0, 1, 2, 3):                        # threads from sheet to sheet, so the space between them shows
        P.line(c, P.poly([quads[0][k], quads[2][k]], False), edge, 3, .45)
    for i, (img, q) in enumerate(zip(sheets, quads)):
        path = P.poly(q)
        P.fill(c, P.moved(path, -16, 26), '#000000', .55, blur=22)
        if i:
            P.fill(c, path, '#6f9a48' if SHADOW else '#cfd8ff', .50 if SHADOW else .16)
        m = sk.Matrix()
        m.setPolyToPoly([sk.Point(*p) for p in src], [sk.Point(*p) for p in q])
        c.save()
        c.clipPath(path, sk.ClipOp.kIntersect, True)
        c.concat(m)
        c.drawImage(img, 0, 0, sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear))
        c.restore()
        P.line(c, path, edge, 7, .95)
    return pixels(surf)


# ---------------------------------------------------------------- 3: stacked, before the light; 4: finished
def together():
    if SHADOW:
        with flat_patch():
            return P.picture(T)
    with flat_patch(), Patch(beam=none, dust=none, near=none, finish=none):
        return P.picture(T)


if __name__ == '__main__':
    for i, a in enumerate((shapes(), layers(), together(), P.picture(T)), 1):
        save(a, f'step-{i}.png')
