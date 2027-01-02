"""Style "shadow": a near black room, dark shapes with thin lit edges, and one light only: a green desk lamp."""
import math
import random

import skia as sk

import actors as A
from actors import BACK, EDGE, FRONT, TOP, Layer
from kit import H, W, Clip, G, P, c4, circle, fill, finish, ink, line, minus, mix, moved, oval, poly, rect, smooth, union, wash

LAMP = (588, 476)                        # the bulb, on the picture
RIM, RIM2, HOT = '#d6ff66', '#7fb83a', '#f6ffd0'
NIGHT = '#050807'
DARK = '#030604'                         # the colour of every thing that stands before the light


def radial(x, y, r, stops):
    return sk.GradientShader.MakeRadial(sk.Point(x, y), r, [c4(col, a).toColor() for _, col, a in stops], [p for p, _, _ in stops])


def lit(c, path, near, mid_, far=NIGHT, r=760, a=1.0):
    """Fill that fades with the way from the lamp."""
    p = sk.Paint(AntiAlias=True, Dither=True)
    p.setShader(radial(*LAMP, r, [(0, near, a), (.34, near, a), (.66, mid_, a), (1, far, a)]))
    c.drawPath(path, p)


def toward(path):
    """Unit way the light travels at this shape."""
    b = path.getBounds()
    dx, dy = b.centerX() - LAMP[0], b.centerY() - LAMP[1]
    d = math.hypot(dx, dy) or 1
    return dx / d, dy / d, d


def rim(c, path, w=6, a=1.0, colour=RIM, halo=True):
    """The thin line of light on the side that faces the lamp."""
    ux, uy, d = toward(path)
    k = max(.3, min(1.0, 1.25 - d / 1300))
    edge = minus(path, moved(path, ux * w, uy * w))
    if halo:
        fill(c, edge, colour, .55 * a * k, blur=9, blend='screen')
    fill(c, edge, mix('#38561e', colour, k), a)


def band(c, path, colour, w, a, blur=0):
    """A wider, softer strip of light inside the edge."""
    ux, uy, _ = toward(path)
    with Clip(c, path):
        fill(c, minus(path, moved(path, ux * w, uy * w)), colour, a, blur=blur)


def shape(c, path, near='#2c4324', mid_='#14211a', w=5, a=1.0, bw=26, ba=.35):
    lit(c, path, near, mid_)
    if bw:
        band(c, path, '#6f9c3a', bw, ba, 2)
    if w:
        rim(c, path, w, a)


def dark(c, path, w=5, side=20, glow_=.55, a=1.0, halo=True, colour=DARK):
    """A dark shape: almost black, a little light on the side of the lamp, a thin lit line."""
    fill(c, path, colour)
    if side:
        band(c, path, '#3f6224', side, glow_, 4)
    if w:
        rim(c, path, w, a, halo=halo)


def shade_under(c, x, y, rx, ry=13, a=.85):
    dx = (x - LAMP[0]) * .16
    fill(c, oval(x + dx, y + 2, rx * 1.15, ry), '#000000', a, blur=8)


# ---------------------------------------------------------------- the room
WIN = (652, 262, 312, 392)


def wall(c, t):
    wash(c, (-200, -200, 1480, 2000), [(0, '#050908', 1), (.5, '#0c1a12', 1), (1, '#030504', 1)])
    p = sk.Paint(Dither=True)
    p.setShader(radial(520, 760, 900, [(0, '#5c7c34', 1), (.32, '#41602a', .95), (.62, '#1c3020', .7), (1, '#05080a', 0)]))
    p.setBlendMode(sk.BlendMode.kScreen)
    c.drawRect(sk.Rect.MakeLTRB(-200, -200, 1280, 2000), p)
    r = random.Random(6)
    for _ in range(120):                                               # slow haze
        x, y = r.uniform(0, 1080), r.uniform(200, 1300)
        fill(c, oval(x, y, r.uniform(50, 130), r.uniform(20, 55)), '#9fc060' if r.random() < .5 else '#000000', .035, blur=26)


def window(c, t):
    x, y, w, h = WIN
    glass = rect(x, y, w, h)
    wash(c, (x, y, w, h), [(0, '#0a1416', 1), (.7, '#122224', 1), (1, '#1a2c28', 1)])
    with Clip(c, glass):
        r = random.Random(4)
        for _ in range(34):
            fill(c, circle(x + r.random() * w, y + r.random() * h * .5, r.uniform(1, 2.4)), '#b8d8c0', r.uniform(.2, .6))
        for i, (bx, bw_, bh) in enumerate([(0, 70, 130), (64, 54, 86), (112, 78, 168), (186, 60, 108), (240, 80, 144)]):
            fill(c, rect(x + bx, y + h - bh, bw_, bh), '#050b0c')
            for _ in range(8):
                fill(c, rect(x + bx + r.uniform(8, bw_ - 14), y + h - r.uniform(14, bh - 10), 7, 10), '#8fbf6a', r.uniform(.15, .55))
        fill(c, poly([(x + 40, y), (x + 96, y), (x - 10, y + h), (x - 66, y + h)]), '#8fd0a0', .05)
    wood = minus(rect(x - 24, y - 24, w + 48, h + 48, 6), glass)
    fr = union(wood, rect(x + w / 2 - 7, y, 14, h), rect(x, y + h / 2 - 6, w, 12))
    lit(c, fr, '#182818', '#0c140f', r=800)
    line(c, rect(x - 24, y - 24, w + 48, h + 48, 6), '#3f6030', 2.5, .8)
    with Clip(c, fr):
        line(c, poly([(x, y + h), (x + w, y + h)], False), RIM2, 6, .8)
        line(c, poly([(x + w, y), (x + w, y + h)], False), RIM2, 5, .7)
        line(c, poly([(x + w / 2 + 7, y), (x + w / 2 + 7, y + h)], False), RIM2, 4, .7)
    sill = rect(x - 42, y + h + 20, w + 84, 22, 4)
    shape(c, sill, w=3, bw=0)


def shelf(c):
    plank = rect(-90, 318, 290, 18, 4)
    dark(c, plank, w=2, side=0, a=.6, halo=False)
    x = -30
    for w_, h_ in [(30, 118), (24, 98), (34, 132), (22, 104), (30, 122)]:
        dark(c, rect(x, 318 - h_, w_, h_, 3), w=2, side=6, a=.5, halo=False, colour='#09120c')
        x += w_ + 4
    for ex, ey in [(196, 208), (222, 176), (256, 168), (286, 200), (290, 250)]:
        leaf = smooth([(244, 270), ((244 + ex) / 2 - 20, (270 + ey) / 2 - 8), (ex, ey), ((244 + ex) / 2 + 20, (270 + ey) / 2 + 8)], k=1)
        dark(c, leaf, w=2, side=8, a=.55, halo=False, colour='#08110b')
    dark(c, poly([(214, 266), (276, 266), (266, 318), (224, 318)]), w=2, side=8, a=.55, halo=False, colour='#08110b')
    dark(c, rect(62, 84, 136, 92, 5), w=2, side=0, a=.5, halo=False, colour='#09120c')
    fill(c, rect(76, 98, 108, 64), '#152618')


def curtain(c, t):
    cur = smooth([(992, 200), (1150, 196), (1170, 760), (1158, 1110), (1020, 1100), (1036, 860), (1012, 640), (1022, 420)], k=.6)
    fill(c, cur, '#050c08')
    for x in (1050, 1100):
        fill(c, smooth([(x, 210), (x + 12, 520), (x - 16, 860), (x, 1100), (x + 24, 1100), (x + 10, 860), (x + 34, 520), (x + 18, 210)], k=.8), '#1c3218', .5, blur=9)
    band(c, cur, '#5c8434', 16, .5, 7)
    dark_rail = rect(600, 200, 560, 10, 5)
    dark(c, dark_rail, w=2, side=0, a=.6, halo=False)


def floor(c):
    wash(c, (-200, 1555, 1480, 545), [(0, '#09120c', 1), (1, '#010202', 1)])
    wash(c, (-200, 1530, 1480, 60), [(0, '#1a2c18', 0), (.5, '#1a2c18', .5), (1, '#1a2c18', 0)])
    # one soft pool of lamp light on the floor, behind the desk legs
    fill(c, oval(590, 1680, 430, 105), '#5f8a34', .34, blur=46, blend='screen')
    fill(c, oval(600, 1668, 220, 52), '#a8d858', .22, blur=30, blend='screen')


# ---------------------------------------------------------------- the lamp
def lamp_stand(c):
    base = oval(62, 1214, 74, 22)
    shade_under(c, 62, 1224, 86)
    pts = [(58, 1208), (36, 720), (232, 352), (LAMP[0] - 40, LAMP[1] - 84)]
    arm = poly(pts, False)
    line(c, arm, '#0c150e', 20)
    line(c, moved(arm, 5, 5), '#6f9c3a', 5, .9)
    line(c, moved(arm, 5, 5), RIM, 2, .8)
    for x, y in pts[1:3]:
        fill(c, circle(x, y, 19), '#132216')
        line(c, circle(x, y, 19), '#9fd04a', 3.5, .95)
        fill(c, circle(x, y, 5), '#9fd04a')
    shape(c, base, '#24391c', '#101c12', w=5, bw=0)


def lamp_head(c, t):
    x, y = LAMP
    hood = P(f'M{x-32} {y-92} C{x+16} {y-112} {x+62} {y-60} {x+92} {y+4} L{x-92} {y+4} C{x-84} {y-46} {x-66} {y-78} {x-32} {y-92} Z')
    c.save()
    c.translate(x, y)
    c.scale(.84, .84)
    c.translate(-x, -y)
    fill(c, oval(x, y + 2, 120, 46), '#c8ff50', .75, blur=34, blend='screen')
    fill(c, hood, '#1c2e14')
    band_ = minus(hood, moved(hood, 0, -16))
    fill(c, band_, '#7aa832', .9, blur=2)
    line(c, P(f'M{x-32} {y-92} C{x+16} {y-112} {x+62} {y-60} {x+92} {y+4}'), '#a8d850', 4)
    mouth = oval(x, y + 4, 92, 21)
    fill(c, mouth, '#e9ffa0')
    fill(c, oval(x, y + 9, 56, 13), '#ffffee', 1, blur=3)
    line(c, mouth, RIM, 4)
    fill(c, oval(x, y + 10, 74, 30), HOT, .75, blur=20, blend='screen')
    c.restore()


def cone(c, t):
    """The light in the air under the lamp."""
    x, y = LAMP
    k = 1 + .02 * math.sin(t * 9) * math.sin(t * 4)
    for wid, a in ((470, .14), (330, .12), (200, .11)):
        p = sk.Paint(AntiAlias=True, Dither=True)
        p.setShader(sk.GradientShader.MakeLinear([sk.Point(x, y), sk.Point(x, 1290)], [c4('#dcff80', a * 2.1 * k).toColor(), c4('#a8e050', a * .8).toColor(), c4('#80c040', 0).toColor()], [0, .55, 1]))
        p.setBlendMode(sk.BlendMode.kScreen)
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 20))
        c.drawPath(poly([(x - 80, y + 8), (x + 80, y + 8), (x + wid, 1290), (x - wid, 1290)]), p)
    r = random.Random(11)
    for i in range(90):
        v = r.random() ** .8
        px = x + (r.random() - .5) * 2 * (80 + 340 * v) + math.sin(t * r.uniform(.6, 1.6) + i) * 12
        py = y + 30 + v * 720 + math.cos(t * r.uniform(.5, 1.3) + i) * 9 + t * r.uniform(-3, 10)
        fill(c, circle(px, py, r.uniform(1.2, 3.2)), '#e8ffb0', (.25 + .6 * (1 - v)) * (.6 + .4 * math.sin(t * 2.5 + i)), blur=.8, blend='screen')


# ---------------------------------------------------------------- desk and laptop
def desk(c):
    for x0, x1 in ((64, 112), (EDGE - 58, EDGE - 10)):
        leg = poly([(x0, 1320), (x1, 1320), (x1 - 8, 1668), (x0 + 8, 1668)])
        fill(c, oval((x0 + x1) / 2 - 16, 1670, 60, 11), '#000000', .8, blur=8)
        dark(c, leg, w=3, side=8, a=.65, halo=False)
    box = rect(EDGE - 324, 1322, 280, 168, 8)
    dark(c, box, w=2, side=10, a=.5, halo=False)
    line(c, poly([(EDGE - 216, 1400), (EDGE - 148, 1400)], False), '#7fac3a', 6, .7)
    top = poly([(-200, BACK), (EDGE - 8, BACK), (EDGE + 8, FRONT), (-200, FRONT)])
    front = poly([(-200, FRONT), (EDGE + 8, FRONT), (EDGE + 6, 1326), (-200, 1326)])
    lit(c, top, '#324c1e', '#122010', r=880)
    with Clip(c, top):
        fill(c, oval(590, 1226, 300, 42), '#b4e454', .42, blur=26, blend='screen')
    fill(c, front, '#050a06')
    p = sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=4)
    p.setShader(radial(590, FRONT, 700, [(0, HOT, 1), (.4, RIM, .9), (1, '#2c4420', .8)]))
    c.drawLine(-200, FRONT + 1, EDGE + 7, FRONT + 1, p)
    line(c, poly([(EDGE - 8, BACK), (EDGE + 7, FRONT), (EDGE + 5, 1325)], False), '#86b840', 3, .9)


def laptop(c, s):
    shade_under(c, 296, TOP + 2, 196, 18)
    lid = poly([(88, 966), (420, 960), (462, 1224), (132, 1230)])
    base = poly([(120, 1226), (470, 1220), (486, 1238), (134, 1246)])
    fill(c, lid, DARK)
    with Clip(c, lid):
        fill(c, poly([(340, 940), (440, 940), (500, 1250), (430, 1250)]), '#4a7028', .3, blur=14)
    rim(c, lid, 5)
    line(c, poly([(88, 966), (132, 1230)], False), '#3f6030', 2)
    dark(c, base, w=3, side=6)
    line(c, circle(276, 1096, 24), '#3f6228', 3, .9)


# ---------------------------------------------------------------- the person
def person(c, s):
    p = A.person(s)
    body = union(p['torso'], p['neck'])
    dark(c, body, w=5, side=24, glow_=.5)
    with Clip(c, p['torso']):
        line(c, p['arm'], '#000000', 26, .8, blur=5)
        line(c, moved(p['arm'], 9, -3), '#a8d850', 3.5, .8)
    face = p['face']
    dark(c, p['neck'], w=0, side=14, glow_=.5)
    fill(c, face, '#09120b')
    with Clip(c, face):
        ux, uy, _ = toward(face)
        fill(c, minus(face, moved(face, ux * 46, uy * 46)), '#4c6a30', .75, blur=12)
        fill(c, minus(face, moved(face, ux * 17, uy * 17)), '#93b25a', .7, blur=4)
    rim(c, face, 5)
    for k, (x, y, rx, h) in enumerate(p['eyes']):
        with G(c, x, y, 1, p['tilt']):
            eye = P(f'M{-rx} 2 C{-rx*.55} {-h*1.15} {rx*.55} {-h*1.15} {rx} 0 C{rx*.5} {h*.9} {-rx*.5} {h*.9} {-rx} 2 Z')
            fill(c, eye, '#d6ff66', .35, blur=8, blend='screen')
            fill(c, eye, '#cfe89a')
            with Clip(c, eye):
                px, py = p['pupil'][0] * (.5 if k else 1), p['pupil'][1]
                pr = (11 - 2 * s['shock']) * (.7 if k else 1)
                fill(c, oval(px, py, pr * (.75 if k else 1), pr), '#081004')
                fill(c, circle(px + 3, py - 4, 3), '#ffffff')
            line(c, P(f'M{-rx-2} 1 C{-rx*.55} {-h*1.15-2} {rx*.55} {-h*1.15-2} {rx+2} -1'), '#010301', 6)
    sh = s['shock']
    for k, (x, y) in enumerate(p['brows']):
        wid = 30 if k == 0 else 15
        with G(c, x, y, 1, p['tilt']):
            line(c, P(f'M{-wid} {4 + 5*sh} Q0 {-9 - 3*sh} {wid} {-1 - 2*sh}'), '#86a84c', 5, .9)
    mx, my = p['mouth']
    with G(c, mx, my, 1, p['tilt']):
        if sh > .08:
            m = oval(0, 0, 11 + 7 * sh, 4 + 20 * sh)
            fill(c, m, '#010301')
            line(c, m, '#b4d868', 3, .9)
        else:
            line(c, P('M-14 1 Q2 6 16 -1'), '#b4d868', 3.5, .8)
    dark(c, p['ear'], w=3, side=10, halo=False, colour='#0a140c')
    hair = p['hair']
    dark(c, hair, w=6, side=22, glow_=.45, colour='#010402')


# ---------------------------------------------------------------- the cat
STR = '#0b1208'


def fur(c, path, w=5, side=18, glow_=.5):
    dark(c, path, w=w, side=side, glow_=glow_)


def tufts(c, path, seed, n, ln=11):
    m = sk.PathMeasure(path, True)
    total = m.getLength()
    r = random.Random(seed)
    cx, cy = path.getBounds().centerX(), path.getBounds().centerY()
    ux, uy, _ = toward(path)
    for i in range(n):
        pos, _t = m.getPosTan(total * (i + r.random()) / n)
        x, y = pos.x(), pos.y()
        nx, ny = x - cx, y - cy
        d = math.hypot(nx, ny) or 1
        if (nx * -ux + ny * -uy) / d < .3:
            continue
        line(c, poly([(x - nx / d * 5, y - ny / d * 5), (x + nx / d * ln * r.random() + 2, y + ny / d * ln * r.random() + 2)], False), '#b4e450', 2.2, .85)


def cat(c, s):
    k = A.cat(s)
    shade_under(c, 585, TOP + 2, 140, 16)
    fill(c, union(k['body'], k['head'], k['ears'], k['tail']), '#000000', .6, blur=18)
    fur(c, k['tail'], 5, 8)
    fur(c, k['body'], 6, 20)
    tufts(c, k['body'], 80, 60)
    for part in (k['haunch'], k['leg'], k['foot_back']):
        fill(c, moved(part, -7, 6), '#000000', .7, blur=6)
        fur(c, part, 3.5, 10, .4)
    fur(c, k['ears'], 5, 14)
    hx, hy = k['hx'], k['hy']
    fur(c, k['head'], 5, 20)
    tufts(c, k['head'], 79, 50, 12)
    fx = k['face']
    lid = s['lid']
    for ex in (fx - 36, fx + 36):
        ey = hy + 2
        eye = smooth([(ex - 25, ey + 3), (ex - 10, ey - 17), (ex + 13, ey - 17), (ex + 26, ey - 3), (ex + 9, ey + 16), (ex - 12, ey + 16)], k=.95)
        openness = max(0.0, 1 - max(0, lid - .5) * 2)
        fill(c, eye, '#c8ff40', .85 * openness, blur=16, blend='screen')
        fill(c, eye, '#eaff5a')
        with Clip(c, eye):
            fill(c, oval(ex + 9 * s['hturn'], ey + 3, 6, 16), '#071004')
            fill(c, circle(ex + 3, ey - 2 + 30 * max(0, lid - .5), 4), '#ffffff')
            cut = ey - 19 + 37 * lid
            fill(c, rect(ex - 32, ey - 32, 64, cut - ey + 32), '#071008')
            line(c, P(f'M{ex-28} {cut+1} Q{ex} {cut-3} {ex+28} {cut+1}'), '#071008', 5)
        if lid > .9:
            line(c, P(f'M{ex-23} {ey+4} q23 {17 - 5 * s["smile"]} 46 0'), '#d6ff66', 5)
    nx, ny = fx, hy + 30
    fill(c, smooth([(nx - 10, ny - 3), (nx + 10, ny - 3), (nx, ny + 9)], k=.55), '#5f8a30')
    sm = s['smile']
    for d in (-1, 1):
        line(c, P(f'M{nx} {ny+9} q{d*2} 13 {d*14} 12 q{d*10} 0 {d*13} {-4 - 7*sm}'), '#8ab844', 3, .85)
        for dy, ey in [(30, 14), (40, 40), (48, 62)]:
            line(c, P(f'M{nx + d*36} {hy+dy} Q{nx + d*86} {hy+dy-6} {nx + d*136} {hy+ey}'), '#d8ff90', 1.8, .75)


def cat_arm(c, s):
    k = A.cat(s)
    px, py, a = k['paw_at']
    sx, sy = k['shoulder']
    arm = union(k['arm'], k['paw'])
    c.saveLayer(None, None)                                              # the leg fades out of the chest: no joint
    fill(c, moved(arm, -6, 11), '#000000', .7, blur=8)
    dark(c, arm, w=4.5, side=13, glow_=.55)
    mask = sk.Paint(AntiAlias=True)
    mask.setShader(sk.GradientShader.MakeLinear([sk.Point(sx - 4, sy - 24), sk.Point(sx + 14, sy + 86)],
                                                [c4('#000000', 0).toColor(), c4('#000000', 1).toColor()], [0, 1]))
    mask.setBlendMode(sk.BlendMode.kDstIn)
    c.drawRect(sk.Rect.MakeLTRB(0, 0, W, H), mask)
    c.restore()
    with G(c, px, py, 1, a):
        for y in (-7, 7):
            line(c, P(f'M14 {y} q10 0 18 {y*.25}'), '#8ab844', 2.5, .8)


# ---------------------------------------------------------------- the cup and the coffee
def cup(c, s):
    x, y, r = s['cup']
    if s['t'] < 2.3:
        shade_under(c, min(x, EDGE - 30), TOP + 2, 62, 11, .85 if x < EDGE else .6)
    body, handle = A.cup_shapes()
    m = sk.Matrix()
    m.preTranslate(x, y)
    m.preRotate(r)
    wb = sk.Path()
    body.transform(m, wb)
    with G(c, x, y, 1, r):
        line(c, handle, DARK, 22)
        line(c, moved(handle, -3, -4), '#c4ff70', 3.5, .9)
    fill(c, wb, '#c4ff70', .25, blur=14, blend='screen')
    fill(c, wb, '#06150f')
    band(c, wb, '#2f7a52', 30, .7, 5)
    rim(c, wb, 8, colour='#e4ffa0')
    line(c, wb, '#8fc050', 2, .7)
    with G(c, x, y, 1, r):
        line(c, poly([(-34, -38), (-31, 30)], False), '#8fd0a0', 5, .5)
        mouth = oval(0, -67, 58, 15)
        fill(c, mouth, DARK)
        line(c, mouth, HOT, 3.5)
        fill(c, oval(10, -64, 26, 5), '#4a5c22', .9)
    ribbon, drops = A.coffee(s['t'])
    if ribbon:
        fill(c, ribbon, '#c4f060', .2, blur=10, blend='screen')
        fill(c, ribbon, '#0a0802')
        line(c, ribbon, '#6f8a2c', 1.6, .9)
        fill(c, minus(ribbon, moved(ribbon, 3, 3)), '#f0ffb8', .95)
    for dx, dy, rad, vx, vy in drops:
        ang = math.degrees(math.atan2(vy, vx))
        stretch = 1 + min(.9, math.hypot(vx, vy) / 1100)
        with G(c, dx, dy, 1, ang):
            drop = oval(0, 0, rad * stretch, rad / stretch ** .3)
            fill(c, drop, '#0a0802')
            fill(c, minus(drop, moved(drop, -1, 3)), '#d8ff80', .95)
    if s['t'] < 1.9:
        al = .3 * (1 - max(0, s['t'] - 1.4) / .5)
        for i in (0, 1):
            w = math.sin(s['t'] * 3 + i * 2) * 14
            line(c, P(f'M{x-18+i*34} {y-90} c{-18+w} -34 {26+w} -52 {w} -100'), '#c8f090', 8, al, blur=7)


def near(c, t):
    """A house plant right in front of the lens: black leaves with a soft lit edge and a middle vein."""
    for x, y, ang, ln, wd_ in [(-40, 1900, -84, 290, 72), (-30, 1900, -50, 340, 88), (-40, 1930, -16, 320, 76), (1130, 1950, -122, 270, 68), (1130, 1960, -154, 230, 60)]:
        with G(c, x, y, 1, ang):
            leaf = smooth([(0, 0), (ln * .22, -wd_ * .8), (ln * .58, -wd_), (ln, 0), (ln * .6, wd_ * .9), (ln * .24, wd_ * .72)], k=.9)
            fill(c, leaf, '#010302', blur=3)
            fill(c, minus(leaf, moved(leaf, -3, 6)), '#86b844', .65, blur=3)
            line(c, P(f'M0 0 Q{ln*.5} {-wd_*.16} {ln*.9} -2'), '#4f7430', 4, .7, blur=2)


def picture(t):
    surf = sk.Surface(W, H)
    c = surf.getCanvas()
    c.clear(c4(NIGHT))
    s = A.state(t)
    with Layer(c, t, 3.0):
        wall(c, t)
        shelf(c)
        window(c, t)
    with Layer(c, t, 2.2):
        curtain(c, t)
    with Layer(c, t, 1.6):
        floor(c)
    with Layer(c, t, 1.25):
        person(c, s)
    with Layer(c, t, 1.0):
        desk(c)
        lamp_stand(c)
        laptop(c, s)
        cat(c, s)
        cup(c, s)
        cat_arm(c, s)
        cone(c, t)
        lamp_head(c, t)
    with Layer(c, t, .55):
        near(c, t)
    finish(c, 0, grain=.18, vignette=.66)
    return surf.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType).copy()
