"""One jointed figure in profile, looking left. The same joints play the squire, the knight he becomes and the person of today.
Units: a head is 324 high, a standing person about 1750. The film draws him at .62 in the field and bigger when the camera comes close.
A pose is a set of numbers, so a pose between two poses is a mix of the numbers. People act by poses, not by camera moves."""
import math
from dataclasses import dataclass, field, fields, replace

import skia as sk

import hands as hd
import heads
from kit import (GOLD, INK, LEAF, P, ULTRA, UMBER, VERM, Clip, G, both, circle, clamp, fill, form, ink, limb, line, minus, mix, moved, oval, poly, rect, smooth, union)

UPPER, FORE, THIGH, SHIN = 285, 250, 385, 400


@dataclass
class Pose:
    x: float = 0                 # hip on the ground plane
    y: float = -830              # hip height, the ground is y 0
    lean: float = -6             # back, minus leans forward (to the left)
    bow: float = -6              # extra bend of the upper back
    neck: float = 0
    head: float = 0              # turn of the head, minus looks down
    sword: tuple = (-330, -1180, -20)        # middle of the far fist: x, y, and the angle of the blade
    hold: tuple = (1, 1)         # near hand, far hand on the grip (1) or free (0)
    near: tuple = (-200, -760)   # free near wrist
    far: tuple = (-230, -760)    # free far wrist
    nfoot: tuple = (-210, 0, 0)  # near foot: heel x, y, turn
    ffoot: tuple = (250, 0, 0)
    elbow: tuple = (1, 1)        # which way the elbows go, near and far
    open_: tuple = (0, 0, 0, 0)  # fingers of the far hand
    pale: float = 0
    jaw: float = 0
    clench: float = 0
    eye: float = .8
    look: tuple = (-2, 0)
    brow: tuple = (0, 0)
    wet: float = 0
    breath: float = 0
    cloak: tuple = (330, -420, 0)   # end of the cloak from the shoulder, and its flutter
    dig: float = 0


def between(a, b, k):
    if k <= 0:
        return a
    if k >= 1:
        return b
    v = {}
    for f in fields(Pose):
        p, q = getattr(a, f.name), getattr(b, f.name)
        v[f.name] = tuple(m + (n - m) * k for m, n in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return Pose(**v)


def act(t, marks):
    """marks: [(time, Pose, curve)]. The curve tells how he gets into that pose."""
    from kit import ease
    if t <= marks[0][0]:
        return marks[0][1]
    for a, b in zip(marks, marks[1:]):
        if t < b[0]:
            f = b[2] if len(b) > 2 else ease
            return between(a[1], b[1], f((t - a[0]) / (b[0] - a[0])))
    return marks[-1][1]


def _rot(a, x, y):
    a = math.radians(a)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def reach(a, t, l1, l2, side):
    """Where the elbow or the knee goes when the hand or the foot is at t."""
    dx, dy = t[0] - a[0], t[1] - a[1]
    d = max(1e-3, math.hypot(dx, dy))
    m = min(d, (l1 + l2) * .999)
    if d > m:
        t = (a[0] + dx * m / d, a[1] + dy * m / d)
        d = m
    q = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0, l1 * l1 - q * q))
    ux, uy = (t[0] - a[0]) / d, (t[1] - a[1]) / d
    return (a[0] + ux * q - uy * h * side, a[1] + uy * q + ux * h * side), t


@dataclass
class Dress:
    tunic: str = '#2a4f9e'
    trim: str = GOLD
    hose: str = '#4b3022'
    boot: str = '#2b1a14'
    cloak: str = VERM
    sleeve: str = '#3b63b5'
    cuff: str = '#6b4426'
    hair: str = heads.HAIR
    today: bool = False
    tired: float = 1.0           # lines under the eye. A child has none


SQUIRE = Dress()
KNIGHT = Dress(tunic='#7d1d14', trim=LEAF, cloak=VERM, sleeve='#c23a26', cuff=GOLD)
TODAY = Dress(tunic='#3a4768', trim='#3a4768', hose='#1c2233', boot='#1c2233', cloak='#000000', sleeve='#42517a', cuff='#42517a', hair=heads.HAIR_NOW, today=True)


def solve(p):
    """All joints of a pose."""
    j = {}
    j['hip'] = h = (p.x, p.y)
    a, b = p.lean, p.lean + p.bow
    m = _rot(a, 0, -210)
    j['waist'] = w = (h[0] + m[0], h[1] + m[1])
    m = _rot(b, 0, -270)
    j['chest'] = ch = (w[0] + m[0], w[1] + m[1])
    m = _rot(b, -18, -62)
    j['nape'] = n = (ch[0] + m[0], ch[1] + m[1])
    m = _rot(b + p.neck, -22, -104)
    j['skull'] = (n[0] + m[0], n[1] + m[1])
    j['turn'] = b + p.neck + p.head
    j['up'] = b
    sn, sf = _rot(b, 22, 26), _rot(b, -34, 14)
    j['sn'], j['sf'] = (ch[0] + sn[0], ch[1] + sn[1]), (ch[0] + sf[0], ch[1] + sf[1])
    gx, gy, ga = p.sword
    def on(dx, dy):
        q = _rot(ga, dx, dy)
        return gx + q[0], gy + q[1]
    wf = tuple(p.far[i] + (on(46, 6)[i] - p.far[i]) * p.hold[1] for i in (0, 1))
    wn = tuple(p.near[i] + (on(42, 104)[i] - p.near[i]) * p.hold[0] for i in (0, 1))
    j['ef'], j['wf'] = reach(j['sf'], wf, UPPER, FORE, p.elbow[1])
    j['en'], j['wn'] = reach(j['sn'], wn, UPPER, FORE, p.elbow[0])
    for k, f, dx in (('n', p.nfoot, 10), ('f', p.ffoot, -14)):
        up = _rot(f[2], 0, -78)
        ank = (f[0] + up[0], f[1] + up[1])
        j['k' + k], j['a' + k] = reach((h[0] + dx, h[1] + 20), ank, THIGH, SHIN, 1)
    return j


def _boot(c, L, d, foot, ank, knee, dark=0.0):
    x, y, a = foot
    base = mix(L.shade(d.boot), '#05060c', .25 + dark)
    lit, mid = mix(L.lit(d.boot), '#05060c', dark), mix(L.mid(d.boot, .5), '#05060c', dark)
    with G(c, x, y, 1, a):
        s = P('M52 0 C58 -34 54 -66 44 -96 L-46 -96 C-50 -76 -64 -64 -96 -56 C-136 -48 -172 -40 -184 -18 C-188 -8 -186 0 -178 0 Z')
        fill(c, s, base)
        with Clip(c, s):
            fill(c, minus(s, moved(s, L.to[0] * 40, L.to[1] * 60 + 6)), mid)
            fill(c, minus(s, moved(s, L.to[0] * 22, L.to[1] * 34 + 4)), lit)
        fill(c, P('M-186 -10 L54 -10 L56 4 L-184 4 Z'), mix(base, '#000000', .4))
        fill(c, both(minus(s, moved(s, 3, 5)), P('M-200 -110 L-20 -110 L-20 0 L-200 0 Z')), L.rim, .55 * (1 - dark))


def _limb(c, L, colour, pts, rad, dark=0.0, folds=(), rim=.5):
    """A leg or an arm: dark shape, middle tone, lit side, thin rim, folds at the bend."""
    s = limb(pts, rad)
    r = sum(rad) / len(rad)
    sh = mix(L.shade(colour), '#05060c', .18 + dark)
    fill(c, s, sh)
    with Clip(c, s):
        fill(c, minus(s, moved(s, L.to[0] * r * 1.25, L.to[1] * r * 1.25)), mix(L.mid(colour, .5), '#05060c', dark))
        fill(c, minus(s, moved(s, L.to[0] * r * .72, L.to[1] * r * .72)), mix(L.lit(colour), '#05060c', dark))
        for f in folds:
            line(c, f, mix(sh, '#000000', .35), 6, .55)
        if rim:
            fill(c, minus(s, moved(s, L.to[0] * 6, L.to[1] * 6)), L.rim, rim * (1 - dark))
    return s


def torso(j, p):
    """Chest, waist and hips as one soft shape."""
    def q(o, a, x, y):
        m = _rot(a, x, y)
        return o[0] + m[0], o[1] + m[1]
    h, w, ch, up, lo = j['hip'], j['waist'], j['chest'], j['up'], p.lean
    return smooth([q(ch, up, -44, -86), q(ch, up, -96, -22), q(ch, up, -116, 62), q(w, (up + lo) / 2, -98, 10), q(h, lo, -98, -70), q(h, lo, -104, 20), q(h, lo, -40, 74),
                   q(h, lo, 60, 74), q(h, lo, 112, 6), q(h, lo, 100, -86), q(w, (up + lo) / 2, 94, 0), q(ch, up, 116, 60), q(ch, up, 112, -20), q(ch, up, 58, -78)], True, .92)


def cloak_shape(j, p):
    """Hangs from the back of the shoulders. The inner edge stays under the back, so it never shows in front."""
    ch, up, w = j['chest'], j['up'], j['waist']
    a, b = _rot(up, -20, -70), _rot(up, 92, -46)
    m = _rot(up, 30, 130)
    ex, ey, fl = p.cloak
    top1, top2 = (ch[0] + a[0], ch[1] + a[1]), (ch[0] + b[0], ch[1] + b[1])
    e1 = (ch[0] + ex, ch[1] + 890 + ey)
    hx, hy = w[0] + 20, w[1] + 190
    s = sk.Path()
    s.moveTo(*top1)
    s.cubicTo(top1[0] + 40, top1[1] - 26, top2[0] - 20, top2[1] - 20, *top2)
    s.cubicTo(top2[0] + ex * .40, top2[1] + 70 - fl * 24, ch[0] + ex * .95, ch[1] + 210 + fl * 40, e1[0], e1[1] - 60)
    s.cubicTo(e1[0] - 30 + fl * 26, e1[1] + 44, e1[0] - (e1[0] - hx) * .35, e1[1] - 6 + fl * 30, e1[0] - (e1[0] - hx) * .5, e1[1] + 58)
    s.cubicTo(e1[0] - (e1[0] - hx) * .7, e1[1] + 24 - fl * 20, hx + 40, (hy + e1[1]) / 2 + 60, hx, hy)
    s.lineTo(ch[0] + m[0], ch[1] + m[1])
    s.close()
    return s, top2, e1


def draw(c, L, p, d=SQUIRE, head=True, cloak=True, legs=True, blade=760, glint=None, sword_behind=False, far=1.0, armed=True, late=None, wind=0.0, t=0.0):
    """Draws the whole figure. The origin is on the ground under the hip at x 0."""
    # far: how much darker the far arm and leg are (0 when the film looks at the far foot)
    j = solve(p)
    sway = 0.0
    if late:                                                              # cloth and hair follow the body a moment later: they still know where he was
        q = solve(late)
        dx, dy = q['chest'][0] - j['chest'][0], q['chest'][1] - j['chest'][1]
        p = replace(p, cloak=(late.cloak[0] + dx * 1.3, late.cloak[1] + dy * 1.1, late.cloak[2]))
        sway = clamp((q['turn'] - j['turn']) * .012 + (q['skull'][0] - j['skull'][0]) * .0011, -.16, .16)
    if wind:
        g = math.sin(t * 6.1) * .55 + math.sin(t * 10.7 + 1.3) * .30 + math.sin(t * 17.9) * .15
        p = replace(p, cloak=(p.cloak[0] + 46 * wind * (1 + g), p.cloak[1] - 26 * wind * (1 + g), p.cloak[2] + .55 * wind * g))
    gx, gy, ga = p.sword
    held = armed and (p.hold[0] > .5 or p.hold[1] > .5)                  # there is only one sword: when it lies on the ground his hands are empty
    hn, hf = held and p.hold[0] > .5, held and p.hold[1] > .5
    # far arm and far leg, darker because they are further from us
    if legs:
        _limb(c, L, d.hose, [(j['hip'][0] - 14, j['hip'][1] + 20), j['kf'], j['af']], [84, 58, 42], dark=.34 * far, rim=.3)
        _boot(c, L, d, p.ffoot, j['af'], j['kf'], dark=.30 * far)
    bent = clamp((-p.lean - 42) / 12)                                     # on his knees the wet cloak lies on his back
    if cloak and not d.today and bent < 1:
      with G(c, alpha=1 - bent if bent > 0 else None):
        s, t2, e1 = cloak_shape(j, p)
        cs = mix(L.shade(d.cloak), '#05060c', .12)
        fill(c, s, cs)
        with Clip(c, s):
            fill(c, minus(s, moved(s, L.to[0] * 90, L.to[1] * 90 + 30)), L.mid(d.cloak, .45))
            fill(c, minus(s, moved(s, L.to[0] * 34, L.to[1] * 34 + 16)), L.lit(d.cloak))
            ch = j['chest']
            for k in (.25, .5, .75):
                line(c, P(f'M{t2[0] - 20 + 14 * k:.0f} {t2[1] + 20:.0f} C{ch[0] + p.cloak[0] * k * .7:.0f} {ch[1] + 160:.0f} {ch[0] + p.cloak[0] * k:.0f} {ch[1] + 300:.0f} {e1[0] - 230 + 210 * k:.0f} {e1[1] + 40:.0f}'), mix(cs, '#000000', .35), 9, .6)
    if True:
        _limb(c, L, d.sleeve, [j['sf'], j['ef'], j['wf']], [58, 46, 33], dark=.36, rim=.3)
    if held and sword_behind:
        with G(c, gx, gy, 1, ga):
            hd.sword(c, L, blade=blade, glint=glint)
    # torso: back, waist, belt, skirt of the tunic
    b = j['up']
    n = j['nape']
    tor = torso(j, p)
    if legs and not d.today:
        kn, kf, h = j['kn'], j['kf'], j['hip']
        f = .56
        sk_n, sk_f = (h[0] + (kn[0] - h[0]) * f, h[1] + (kn[1] - h[1]) * f), (h[0] + (kf[0] - h[0]) * f, h[1] + (kf[1] - h[1]) * f)
        left, right = (sk_n, sk_f) if sk_n[0] < sk_f[0] else (sk_f, sk_n)
        skirt = smooth([(h[0] - 104, h[1] - 60), (left[0] - 96, left[1] - 6), (left[0] - 66, left[1] + 58), ((left[0] + right[0]) / 2, max(left[1], right[1]) + 36), (right[0] + 74, right[1] + 48), (right[0] + 88, right[1] - 12), (h[0] + 104, h[1] - 60)], True, .5)
    else:
        skirt = None
    if legs:
        _limb(c, L, d.hose, [(j['hip'][0] + 10, j['hip'][1] + 20), j['kn'], j['an']], [92, 64, 45], rim=.5,
              folds=[P(f'M{j["kn"][0] - 50:.0f} {j["kn"][1] + 14:.0f} C{j["kn"][0] - 10:.0f} {j["kn"][1] + 30:.0f} {j["kn"][0] + 20:.0f} {j["kn"][1] + 26:.0f} {j["kn"][0] + 48:.0f} {j["kn"][1] + 6:.0f}')])
        _boot(c, L, d, p.nfoot, j['an'], j['kn'])
    body = union(tor, skirt) if skirt else tor
    ts = mix(L.shade(d.tunic), '#05060c', .16)
    fill(c, body, ts)
    with Clip(c, body):
        fill(c, minus(body, moved(body, L.to[0] * 150, L.to[1] * 60)), L.mid(d.tunic, .45))
        fill(c, minus(body, moved(body, L.to[0] * 74, L.to[1] * 34)), L.lit(d.tunic))
        w, h = j['waist'], j['hip']
        dk = mix(ts, '#000000', .3)
        for k in (-46, 6, 52):
            x0, y0 = w[0] + k * 1.0, w[1] + 90
            line(c, P(f'M{x0:.0f} {y0:.0f} C{x0 + k * .2:.0f} {y0 + 120:.0f} {x0 + k * .5:.0f} {y0 + 200:.0f} {x0 + k * .8:.0f} {y0 + 330:.0f}'), dk, 7, .5)
        if not d.today:
            with G(c, h[0], h[1], 1, p.lean):
                line(c, P('M-150 -104 C-60 -90 60 -90 150 -100'), L.gold()[1], 36, cap='butt')
                line(c, P('M-150 -108 C-100 -100 -60 -96 -26 -95'), L.gold()[0], 22, cap='butt')
        if bent > 0 and cloak and not d.today:
            with G(c, j['chest'][0], j['chest'][1], 1, j['up'], alpha=bent if bent < 1 else None):
                back = P('M-30 -90 C40 -110 160 -90 170 20 C176 160 170 330 150 520 L64 540 C70 400 40 300 52 180 C56 90 10 40 -30 20 Z')
                cs = mix(L.shade(d.cloak), '#05060c', .10)
                fill(c, back, cs)
                fill(c, minus(back, moved(back, -26, 0)), L.mid(d.cloak, .8))
                for q in ('M96 -40 C104 120 84 280 96 520', 'M130 -20 C140 140 124 300 128 520', 'M66 40 C84 160 62 320 78 520'):
                    line(c, P(q), mix(cs, '#000000', .4), 8, .6)
            fill(c, minus(body, moved(body, L.to[0] * -4, 9)), L.rim, .8 * bent)
        fill(c, minus(body, moved(body, L.to[0] * 7, L.to[1] * 5)), L.rim, .6)
    # head
    if head:
        sx, sy = j['skull']
        ch = j['chest']

        def seen(x, y):                                                   # a point of the chest, as the head sees it
            a = _rot(j['up'], x, y)
            return _rot(-j['turn'], ch[0] + a[0] - sx, ch[1] + a[1] - sy)
        base = seen(-86, 26), seen(66, 40), _rot(j['up'] - j['turn'], 0, -1)
        with G(c, sx, sy, 1, j['turn']):
            heads.profile(c, L, jaw=p.jaw, clench=p.clench, eye=p.eye, look=p.look, brow=p.brow, wet=p.wet, hair=d.hair, tired=d.tired, breath=p.breath, sway=sway + .02 * wind * math.sin(t * 7.3), base=base)
        with G(c, ch[0], ch[1], 1, j['up']):
            if d.today:                                                  # hood of a jumper, lying on the back
                col = P('M-88 -44 C-60 -112 56 -138 128 -100 C182 -70 184 6 142 52 C96 92 20 84 -30 48 C-66 24 -94 -6 -88 -44 Z')
                colr = d.sleeve
            else:                                                        # cloak pulled round the shoulders
                col = P('M-100 -30 C-78 -84 40 -112 96 -74 C132 -44 140 20 128 86 C96 112 40 96 4 70 C-34 48 -80 34 -104 10 Z')
                colr = d.cloak
            form(c, col, mix(L.shade(colr), '#05060c', .12), L.lit(colr), (L.to[0] * 40, L.to[1] * 40 + 6), rim=L.rim, rim_w=5, mid=L.mid(colr, .45), mid_to=(L.to[0] * 90, L.to[1] * 90 + 12))
            if not d.today:
                g1, g2 = L.gold()
                fill(c, circle(-78, -2, 19), g2)
                fill(c, minus(circle(-78, -2, 19), circle(-73, 4, 19)), g1)
    # sword, far hand, near arm, near hand
    if held and not sword_behind:
        with G(c, gx, gy, 1, ga):
            hd.sword(c, L, blade=blade, glint=glint)
    if hf:
        with G(c, gx, gy, 1, ga):
            hd.fist_front(c, L, open_=p.open_, pale=p.pale)
    else:
        _free(c, L, j['ef'], j['wf'], p, .3)
    en, wn = j['en'], j['wn']
    flat = not hn and wn[1] > -120
    if flat:
        _free(c, L, en, wn, p, 0)
    _limb(c, L, d.sleeve, [j['sn'], en, wn], [70, 52, 36], rim=.7,
          folds=[P(f'M{en[0] - 40:.0f} {en[1] - 26:.0f} C{en[0] - 10:.0f} {en[1] - 6:.0f} {en[0] + 10:.0f} {en[1] + 4:.0f} {en[0] + 40:.0f} {en[1] + 4:.0f}'),
                 P(f'M{en[0] - 34:.0f} {en[1] + 6:.0f} C{en[0] - 8:.0f} {en[1] + 22:.0f} {en[0] + 14:.0f} {en[1] + 28:.0f} {en[0] + 38:.0f} {en[1] + 24:.0f}')])
    cx, cy = en[0] + (wn[0] - en[0]) * .62, en[1] + (wn[1] - en[1]) * .62
    _limb(c, L, d.cuff, [(cx, cy), wn], [45, 39], rim=.5)
    if hn:
        with G(c, gx, gy, 1, ga):
            with G(c, 0, 98):
                hd.fist_back(c, L, pale=p.pale)
    elif not flat:
        _free(c, L, en, wn, p, 0)
    return j


def _free(c, L, e, w, p, dark):
    """An empty hand. Near the ground it lies flat, in the air it hangs with loose fingers."""
    if w[1] > -120:
        with G(c, w[0], w[1], 1, 0):
            hd.palm_down(c, L, dig=p.dig, pale=p.pale)
        return
    a = math.degrees(math.atan2(w[1] - e[1], w[0] - e[0]))
    skin = heads.SKIN if not dark else mix(heads.SKIN, '#05060c', dark)
    lit, mid, sh, ln = hd.tones(L, mix(skin, '#f1e6d6', p.pale))
    with G(c, w[0], w[1], 1, a):
        for i, (o, r, l) in enumerate(((-17, 11, 104), (-4, 12, 116), (10, 12, 112), (23, 10, 96))):
            curl = 26 + 12 * i
            f = limb([(34, o), (72, o + 4), (l - 6, o + curl)], [r + 3, r, r - 3])
            fill(c, f, sh)
            with Clip(c, f):
                fill(c, minus(f, moved(f, 5, 8)), lit)
            line(c, f, ln, 2.6, .55)
        pal = rect(-10, -32, 66, 66, 26)
        fill(c, pal, sh)
        with Clip(c, pal):
            fill(c, minus(pal, moved(pal, 10, 16)), lit)
        th = limb([(8, -22), (44, -40), (74, -34)], [16, 13, 9])
        fill(c, th, sh)
        with Clip(c, th):
            fill(c, minus(th, moved(th, 5, 8)), lit)
        line(c, th, ln, 2.6, .55)
