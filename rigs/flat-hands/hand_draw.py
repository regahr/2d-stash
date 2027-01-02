"""Hands for flat SVG films: flat (back or palm), table, fist from the back, pinch (edge and back), a paper held up,
edge (hanging), wrap, laced hands. Forearm and palm are one shape: all outlines first, then all fills.

Every drawing uses one convention: wrist at (0,0), fingers to -y, thumb to -x, middle finger tip at y=-100.
H = that length in picture units. chir = 1 keeps the thumb on -x, -1 mirrors it. chir ALWAYS comes from
../pose-map/handside.py, never from the eye. Each drawing notes in LOG what it shows; palmcheck.py reads that."""
import math

INK = '#1B1112'


def P(d, fill='none', sw=9, col=INK):
    return f'<path d="{d}" fill="{fill}" stroke="{col if sw else "none"}" stroke-width="{sw:.2f}" stroke-linejoin="round" stroke-linecap="round"/>'


def L(d, sw=6, col=INK): return P(d, 'none', sw, col)


def capsule(a, ra, b, rb):
    """a limb piece: two circles and their tangents"""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    off = math.acos(max(-1, min(1, (ra - rb) / math.dist(a, b))))
    pt = lambda c, r, t: f'{c[0] + r * math.cos(t):.1f},{c[1] + r * math.sin(t):.1f}'
    return (f'M{pt(a, ra, ang + off)} L{pt(b, rb, ang + off)} A{rb},{rb} 0 {int(2 * off > math.pi)} 0 {pt(b, rb, ang - off)} '
            f'L{pt(a, ra, ang - off)} A{ra},{ra} 0 {int(2 * math.pi - 2 * off > math.pi)} 0 {pt(a, ra, ang + off)} Z')


NAIL = '#FBE3D3'


class Frame:
    def __init__(s, wrist, ang, H, skin, lw, chir, hold=None):
        """ang: 0 = fingers up, 90 = fingers to the right of the picture. hold: its row in holds.py"""
        s.w, s.ang, s.H, s.lw, s.m, s.hold = wrist, ang, H, lw, chir, hold
        s.sk, s.sh = skin
        a = math.radians(ang)
        s.c, s.s = math.cos(a), math.sin(a)

    def p(s, q):
        x, y = q[0] * s.m * s.H / 100, q[1] * s.H / 100
        return (s.w[0] + x * s.c - y * s.s, s.w[1] + x * s.s + y * s.c)

    def r(s, v): return v * s.H / 100

    def loc(s, P_):
        dx, dy = P_[0] - s.w[0], P_[1] - s.w[1]
        x, y = dx * s.c + dy * s.s, -dx * s.s + dy * s.c
        return (x * s.m * 100 / s.H, y * 100 / s.H)


LOG = []          # one note for every hand drawn, read by palmcheck.py


def thumb_in_front(o):
    """is a thumb shape painted after, so in front of, the hand?"""
    a = o.find('<!--hand-->')
    return a >= 0 and '<!--thumb-->' in o[a:]


def note_hand(f, shows, thumb, out, straight=0, axis=(0, -60), wrist=(0, 0), palm=(-50, -40), fingers=0):
    """shows: the side this drawing was drawn to show. thumb: its thumb tip, local. straight: fingers allowed a nail.
    fingers: how many fingers (not the thumb) stick out straight"""
    LOG.append(dict(hold=f.hold, shows=shows, wrist=f.p(wrist), axis=f.p(axis), thumb=f.p(thumb), palm=f.p(palm),
                    nails=out.count(NAIL), straight=straight, fingers=fingers, thumb_front=thumb_in_front(out)))
    return out


def f2(p): return f'{p[0]:.1f},{p[1]:.1f}'


def smooth(pts, closed=True):
    """Catmull-Rom through picture points"""
    n = len(pts)
    d = f'M{f2(pts[0])}'
    for i in range(n if closed else n - 1):
        a, b, c, e = (pts[(i - 1) % n] if closed or i else pts[0], pts[i], pts[(i + 1) % n],
                      pts[(i + 2) % n] if closed or i + 2 < n else pts[-1])
        d += f' C{f2((b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6))} {f2((c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6))} {f2(c)}'
    return d + ('Z' if closed else '')


def line_pts(f, pts, w, col=None):
    q = [f.p(a) for a in pts]
    return L(smooth(q, False), w, col or INK)


def union(ds, fill, lw):
    return ''.join(P(d, fill, 2 * lw) for d in ds) + ''.join(P(d, fill, 0) for d in ds)


def chain(f, js):
    """js = [(x, y, r), ...] local: the capsules of one finger"""
    out = []
    for a, b in zip(js, js[1:]):
        pa, pb = f.p(a[:2]), f.p(b[:2])
        ra, rb = f.r(a[2]), f.r(b[2])
        if math.dist(pa, pb) <= abs(ra - rb) + .5: continue
        out.append(capsule(pa, ra, pb, rb))
    return out


def blob(f, pts): return smooth([f.p(a) for a in pts])


PALM = [(-17, 5), (-22.5, -12), (-27, -30), (-26, -48), (-17, -55), (-4, -57), (10, -55), (23, -49), (26.5, -34), (23, -16), (17, 5), (0, 9)]


def finger(f, js, crease=(), nail=False, shade=False, thumb=False):
    """one finger with its own outline. A thumb drawn as its own shape is marked, so palmcheck.py sees the layer"""
    o = ('<!--thumb-->' if thumb else '') + union(chain(f, js), f.sk, f.lw)
    for i in crease:
        (x0, y0, _), (x1, y1, r) = js[i - 1][:3], js[i][:3]
        d = math.dist((x0, y0), (x1, y1)) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        o += line_pts(f, [(x1 + nx * r * .5, y1 + ny * r * .5), (x1 + ux * 1.6, y1 + uy * 1.6), (x1 - nx * r * .5, y1 - ny * r * .5)], f.lw * .5, f.sh)
    if nail:
        o += nail_on(f, js[-2], js[-1])
    return o


def nail_on(f, a, b):
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + 90
    d = math.dist(a[:2], b[:2]) or 1
    c = (b[0] - (b[0] - a[0]) / d * b[2] * .35, b[1] - (b[1] - a[1]) / d * b[2] * .35)
    t = math.radians(ang)
    rx, ry = b[2] * .5, b[2] * .82
    pts = [(c[0] + math.cos(k) * rx * math.cos(t) - math.sin(k) * ry * math.sin(t), c[1] + math.cos(k) * rx * math.sin(t) + math.sin(k) * ry * math.cos(t))
           for k in (i * math.pi / 4 for i in range(8))]
    return P(blob(f, pts), NAIL, f.lw * .35)


def base(f, arm, extra=(), palm=PALM):
    """forearm + palm (+ anything that grows out of the palm) as one shape"""
    return '<!--hand-->' + union(list(arm) + [blob(f, palm)] + list(extra), f.sk, f.lw)


# ---------------------------------------------------------------- flat / open hand
def fingers_flat(spread=0.0, curl=(0, 0, 0, 0), lift=0.0):
    """four fingers of an extended hand. spread fans them; curl 0..1 shortens and bends each one"""
    spec = ((-18.5, -50, -110, 44, 8.3), (-5.5, -54, -92, 47, 8.4), (8, -52, -76, 44, 8.0), (20.5, -46, -60, 35, 7.0))
    out = []
    for i, (x, y, fan, ln, r) in enumerate(spec):
        dev = (-10, -2.5, 5, 15)[i] * spread + (-2.5, -.5, 1.5, 4)[i]
        a = math.radians(-90 + dev)
        c = curl[i]
        l1, l2 = ln * .56, ln * .44 * (1 - .45 * c)
        m = (x + math.cos(a) * l1, y + math.sin(a) * l1)
        b = math.radians(-90 + dev + 62 * c)
        t = (m[0] + math.cos(b) * l2, m[1] + math.sin(b) * l2)
        out.append([(x, y + 8, r * 1.02), (m[0], m[1], r * .92), (t[0], t[1], r * .76)])
    return out


def thumb_flat(out=1.0):
    """out: 0 close along the hand, 1 relaxed, 2 wide"""
    k = out - 1
    return [(-13, -14, 12.5), (-29 - 7 * k, -32 + 3 * k, 9.4), (-35 - 14 * k, -55 + 8 * k, 7.0)]


def flat(f, arm, view='back', spread=0.0, curl=(0, 0, 0, 0), thumb=1.0, under=''):
    """open hand. view 'back' shows knuckles and nails, 'palm' shows the creases.
    under: svg lying under the hand but over the forearm (a note being slapped on)."""
    fg = fingers_flat(spread, curl)
    th = thumb_flat(thumb)
    ds = chain(f, th)
    for js in fg: ds += chain(f, js)
    o = under + base(f, arm, ds)
    # the lines between the fingers: along the shared edge, as far as the two still touch
    for a, b in zip(fg, fg[1:]):
        pts = []
        for i, (pa, pb) in enumerate(zip(a, b)):
            gap = math.dist(pa[:2], pb[:2]) - pa[2] - pb[2]
            if gap > 1.8 * f.lw * 100 / f.H: break
            w = pa[2] / (pa[2] + pb[2])
            pts.append((pa[0] + (pb[0] - pa[0]) * w, pa[1] + (pb[1] - pa[1]) * w))
            if i < len(a) - 1:          # halfway to the next joint
                na, nb = a[i + 1], b[i + 1]
                m1 = ((pa[0] + na[0]) / 2, (pa[1] + na[1]) / 2)
                m2 = ((pb[0] + nb[0]) / 2, (pb[1] + nb[1]) / 2)
                if math.dist(m1, m2) - (pa[2] + na[2] + pb[2] + nb[2]) / 2 <= 1.8 * f.lw * 100 / f.H:
                    pts.append(((m1[0] + m2[0]) / 2, (m1[1] + m2[1]) / 2))
        if len(pts) > 1:
            s = pts[0]
            pts[0] = (s[0], s[1] + 1)
            o += line_pts(f, pts, f.lw * .8)
    if view == 'back':
        for js in fg:
            x, y, r = js[0]
            o += line_pts(f, [(x - 4.5, y - 6), (x, y - 9.5), (x + 4.5, y - 6)], f.lw * .5, f.sh)
        for js, c in zip(fg, curl):
            if c < .6: o += nail_on(f, js[1], js[2])
        o += nail_on(f, th[1], th[2])
        o += line_pts(f, [(-22, -36), (-15, -30), (-12, -18)], f.lw * .55, f.sh)
    else:
        for js in fg:
            x, y, r = js[0]
            o += line_pts(f, [(x - 5, y - 8), (x, y - 6.6), (x + 5, y - 8)], f.lw * .45, f.sh)
        o += line_pts(f, [(-23, -40), (-8, -35), (-3, -21), (-4, -6)], f.lw * .65, f.sh)
        o += line_pts(f, [(-19, -45), (-3, -40), (12, -43), (22, -40)], f.lw * .55, f.sh)
    return note_hand(f, view, th[2][:2], o, 5 if view == 'back' else 0, fingers=sum(c < .6 for c in curl))


# ---------------------------------------------------------------- fists and pinches
class Turned(Frame):
    """for the two shapes drawn lying down (forearm from local +x, thumb on -y): swaps the axes into the common convention"""
    def p(s, q): return Frame.p(s, (q[1], q[0]))


ROWS = ((-26, 9.6, 1.0), (-8, 9.8, 1.03), (9, 9.3, .98), (24.5, 8.0, .86))
GRIP = (0, -54)         # where the middle of the thing runs, local
BACK_PALM = [(-17, 5), (-24, -12), (-35, -25), (-35, -35), (-30, -50), (-24, -63), (-6, -68), (12, -65), (28, -56), (32, -40), (27, -20), (17, 5), (0, 9)]
KNUCKLE = ((-20, -56, -22, -69, 9.4), (-4, -59, -4, -73, 9.8), (13, -57, 14, -70, 9.2), (27, -50, 30, -61, 8.0))


def knuckles(f, which=(0, 1, 2, 3)):
    """the four knuckles seen from the back: each finger turns away here, so no tips and no nails"""
    o = ''
    for i in which:
        x, y, x1, y1, r = KNUCKLE[i]
        o += finger(f, [(x, y + 8, r), (x1, y1, r * .9)])
    return o


def back_of_hand(f, which=(0, 1, 2, 3)):
    """the flat of the back over the finger roots, one shape with the wrist, with the creases of the knuckles"""
    o = P(blob(f, [(-15, 4), (-23, -14), (-27, -34), (-26, -54), (-6, -62), (13, -59), (23, -46), (23, -32), (20, -17), (15, 4)]), f.sk, 0)
    for i in which:
        x, y = KNUCKLE[i][:2]
        o += line_pts(f, [(x - 5, y + 1), (x, y - 3.5), (x + 5, y + 1)], f.lw * .55, f.sh)
    for x in (-10, 6):
        o += line_pts(f, [(x, -48), (x * .7, -30)], f.lw * .4, f.sh)
    return o


def fist_back(f, arm, item=''):
    """fist round a thing, seen from the back: four knuckles, the fingers curl away behind the thing. The thumb lies on
    the far side, behind hand and thing: only its short tip comes round over the first finger, and its root makes a
    soft bump in the outline. Nothing lies in front of the fingers."""
    tip = [(-22, -63, 7.2), (-37, -68, 6.4)]
    o = item + finger(f, tip, thumb=True)
    o += base(f, arm, palm=BACK_PALM)
    o += knuckles(f) + back_of_hand(f)
    return note_hand(f, 'back', tip[-1][:2], o)


def pinch_back(f, arm, item='', behind=''):
    """back of the hand to us: the thumb behind the thing, the first finger on our side of it, the rest curled away"""
    o = behind
    th = [(-16, -14, 11.5), (-34, -36, 9.2), (-40, -58, 8), (-33, -80, 6.6)]
    o += finger(f, th, crease=(2,), thumb=True)
    o += item
    palm = [(-17, 5), (-24, -13), (-28, -30), (-24, -50), (-6, -62), (12, -60), (28, -50), (31, -34), (27, -18), (17, 5), (0, 9)]
    o += base(f, arm, palm=palm)
    for x, y, x1, y1, r in ((27, -46, 26, -56, 7.6), (14, -52, 11, -65, 8.6)):
        o += finger(f, [(x, y + 8, r), (x1, y1, r * .9)])
    out_ = ([(-1, -50, 9), (-7, -72, 7.6), (-10, -88, 6.4)],          # two fingers together on the thing, never one
            [(-14, -44, 9.4), (-20, -68, 7.8), (-23, -85, 6.4)])
    for js in out_:
        o += finger(f, js, crease=(1,), nail=True)
    o += P(blob(f, [(-15, 4), (-23, -14), (-24, -34), (-20, -53), (-4, -58), (15, -52), (27, -40), (27, -28), (23, -16), (15, 4)]), f.sk, 0)
    for x, y in ((-13, -52), (-1, -57), (13, -53)):
        o += line_pts(f, [(x - 4, y + 1), (x, y - 3), (x + 4, y + 1)], f.lw * .5, f.sh)
    o += line_pts(f, [(-8, -42), (-12, -28), (-10, -14)], f.lw * .45, f.sh)
    return note_hand(f, 'back', th[-1][:2], o, len(out_), fingers=len(out_))


def hold_back(f, arm, item=''):
    """a paper held up, back of the hand to us: all four fingers side by side on our side of its lower edge, nearly
    straight, the thumb hidden behind it"""
    th = [(-14, -16, 11.5), (-27, -37, 9), (-24, -62, 7.6)]
    o = finger(f, th, thumb=True) + item
    o += base(f, arm, palm=[(-17, 5), (-23, -13), (-26, -34), (-25, -52), (-6, -60), (12, -58), (26, -48), (26, -32), (22, -17), (17, 5), (0, 9)])
    four = ([(19, -44, 7), (21, -60, 6.4), (22, -76, 5.4)], [(8, -49, 7.6), (9, -70, 6.8), (10, -88, 5.8)],
            [(-5, -51, 7.8), (-5, -73, 7), (-5, -92, 6)], [(-17, -48, 7.8), (-18, -68, 7), (-19, -86, 6)])
    for js in four:
        o += finger(f, js, crease=(1,), nail=True)
    o += P(blob(f, [(-15, 4), (-22, -14), (-22, -34), (-20, -49), (-6, -53), (10, -51), (23, -44), (23, -30), (20, -16), (15, 4)]), f.sk, 0)
    for x, y in ((-17, -49), (-5, -52), (8, -50), (19, -45)):
        o += line_pts(f, [(x - 3.5, y + 1), (x, y - 2.5), (x + 3.5, y + 1)], f.lw * .5, f.sh)
    return note_hand(f, 'back', th[-1][:2], o, len(four), fingers=len(four))


def fist_palm(f, arm, item='', reach=1.0, thumb='over', half=8, slim=1.0):
    """fist seen from the PALM side: the fingers wrap across the thing and their tips are on our side.
    item = svg of the thing in picture coordinates, half = half its thickness. No hold uses it; palmcheck.py --old does."""
    g = Turned(f.w, f.ang, f.H, (f.sk, f.sh), f.lw, f.m, f.hold)
    gx = GRIP[1]
    palm = [(4, -16), (-12, -29), (-26, -35), (-35, -24), (-38, 8), (-30, 28), (-14, 24), (4, 16)]
    o = base(g, arm, palm=palm) + item
    tipx = gx - (half + 9) * reach
    for i, (y, r, k) in reversed(list(enumerate(ROWS))):
        x0 = -26 - (0, 0, 1, 4)[i]
        xt = x0 + (tipx - x0) * k
        o += finger(g, [(x0, y + 1, r * 1.02 * slim), (gx + 3, y - 1, r * slim), (xt, y + 2.5, r * .86 * slim)], crease=(1,))
    o += P(blob(g, [(4, -16), (-12, -29), (-27, -33), (-32, -18), (-33, 8), (-28, 27), (-14, 24), (4, 16)]), g.sk, 0)
    if thumb == 'over':
        th = [(x, y, r * slim) for x, y, r in ((-18, -16, 12), (-34, -36, 10.5), (-48, -40, 8.8), (gx - 8, -39, 7.6))]
        o += finger(g, th, crease=(2,), nail=True)
        o += P(blob(g, [(-6, -16), (-13, -25), (-22, -24), (-26, -14), (-20, -6), (-10, -7)]), g.sk, 0)
        o += line_pts(g, [(-28, -12), (-20, -4), (-10, -4)], g.lw * .55, g.sh)
    return note_hand(f, 'palm', (-39, gx - 8), o, 1)


def wrap(f, arm, half=4, slim=1.0):
    """a hand round a box from its own side: the backs of the four fingers lie across the front, the thumb is behind"""
    g = Turned(f.w, f.ang, f.H, (f.sk, f.sh), f.lw, f.m, f.hold)
    gx = GRIP[1]
    o = base(g, arm, palm=[(4, -16), (-12, -29), (-26, -35), (-35, -24), (-38, 8), (-30, 28), (-14, 24), (4, 16)])
    tipx = gx - (half + 9)
    for i, (y, r, k) in reversed(list(enumerate(ROWS))):
        x0 = -26 - (0, 0, 1, 4)[i]
        o += finger(g, [(x0, y + 1, r * 1.02 * slim), (gx + 3, y - 1, r * slim), (x0 + (tipx - x0) * k, y + 2.5, r * .86 * slim)], crease=(1,))
    o += P(blob(g, [(4, -16), (-12, -29), (-27, -33), (-32, -18), (-33, 8), (-28, 27), (-14, 24), (4, 16)]), g.sk, 0)
    for y, r, k in ROWS:
        o += line_pts(g, [(-30, y - 4), (-34, y), (-30, y + 4)], g.lw * .5, g.sh)
    return note_hand(f, 'back', (-40, -30), o, fingers=len(ROWS))          # thumb hidden: its side is the first finger's side


# ---------------------------------------------------------------- grip helpers
def grip_point(wrist, ang, H, chir):
    return Frame(wrist, ang, H, ('', ''), 0, chir).p(GRIP)


def wrist_for(grip, ang, H, chir):
    """the wrist that puts the grip point on `grip`"""
    q = grip_point((0, 0), ang, H, chir)
    return (grip[0] - q[0], grip[1] - q[1])


# ---------------------------------------------------------------- hand seen from its thumb edge
def edge_hang(f, arm, curl=0.0):
    """thumb and first finger in front, the others hidden behind them. Narrow. Palm side = local -x.
    curl 0 = relaxed, hanging; 1 = a loose fist."""
    c = curl
    o = ''
    mid = [(-2, -52, 8.6), (-11, -72 + 6 * c, 7.4), (-18 + 3 * c, -86 + 24 * c, 6)]
    o += finger(f, mid, crease=(1,))
    palm = [(-17, 5), (-19, -14), (-18, -36), (-11, -54), (3, -58), (15, -48), (20, -28), (17, 5), (0, 9)]
    o += base(f, arm, palm=palm)
    index = [(3, -50, 10), (0 - 3 * c, -74 + 5 * c, 8.2), (-8 - 6 * c, -94 + 26 * c, 6.4)]
    o += finger(f, index, crease=(1,))
    o += P(blob(f, [(-7, -36), (-6, -50), (5, -58), (14, -48), (15, -30), (4, -26)]), f.sk, 0)
    th = [(-3, -13, 10.5), (-14, -34, 8.4), (-17, -52, 7), (-16 + 2 * c, -67 + 6 * c, 6)]
    o += finger(f, th, crease=(2,), nail=True, thumb=True)
    o += P(blob(f, [(-8, -6), (-13, -20), (-9, -30), (3, -23), (5, -8), (-2, -2)]), f.sk, 0)
    o += line_pts(f, [(1, -28), (8, -16), (7, -3)], f.lw * .5, f.sh)
    return note_hand(f, 'edge-thumb', th[-1][:2], o, 2, palm=(-50, -40))


# ---------------------------------------------------------------- flat on a table, seen a little from above
def flat_table(f, arm, lift=0.0):
    """back of the hand, short and narrow because we look along it. The thumb is far and small, the little
    finger nearest and in front."""
    o = ''
    th = [(-9, -14, 9), (-21, -30, 6.6), (-25, -48, 5.2)]
    o += finger(f, th, crease=(1,), nail=True, thumb=True)
    palm = [(-16, 5), (-17, -18), (-17, -40), (-8, -50), (7, -50), (20, -42), (21, -20), (16, 5), (0, 8)]
    o += base(f, arm, palm=palm)
    fg = ([(-11, -44, 7.2), (-14, -68, 6.4), (-16, -86 - lift, 5.4)],
          [(-2, -47, 7.4), (-2, -74, 6.6), (-2, -94 - lift, 5.6)],
          [(7, -44, 7.2), (9, -69, 6.4), (11, -87 - lift, 5.4)],
          [(14, -37, 6.6), (19, -55, 5.8), (23, -70 - lift, 5)])
    for js in fg:
        o += finger(f, js, nail=True)
    o += P(blob(f, [(-13, 4), (-15, -18), (-15, -38), (-9, -49), (6, -50), (15, -41), (17, -20), (13, 4)]), f.sk, 0)
    for x, y in ((-10, -47), (-1, -50), (8, -47), (15, -40)):
        o += line_pts(f, [(x - 3.5, y + 1), (x, y - 2.5), (x + 3.5, y + 1)], f.lw * .5, f.sh)
    o += line_pts(f, [(-9, -34), (-7, -22), (-8, -10)], f.lw * .45, f.sh)
    return note_hand(f, 'back', th[-1][:2], o, 5, fingers=len(fg))


# ---------------------------------------------------------------- folded hands: fingers laced, both backs to us
# local units around the middle of the two hands (128 = one hand long); the wrists sit at x -60 and +60
def clasp_thumb_(f, k):
    """k -1 = the thumb of the hand from picture left. Behind its own hand, only the upper edge looks over"""
    return finger(f, [(-42 * k, -26, 10), (-23 * k, -39, 8.4), (-6 * k, -40, 6.8)], thumb=True)


def clasp_low(f, arm_left):
    """the two thumbs, then the left forearm and palm over them"""
    return clasp_thumb_(f, 1) + clasp_thumb_(f, -1) + base(f, arm_left, palm=[(64, -20), (46, -31), (24, -34), (10, -26), (6, 6), (12, 30), (28, 37), (46, 31), (64, 20)])


def clasp(f, arm_right, right, left):
    """right / left = the hold names. The person's right hand comes from picture left. The fingers lace by turns and
    each lies on the back of the other hand, ending further left or right than its neighbour. No nail shows."""
    o = base(f, arm_right, palm=[(-64, -20), (-46, -31), (-24, -34), (-10, -26), (-6, 6), (-12, 30), (-28, 37), (-46, 31), (-64, 20)])
    rows = ((-20, 1, 24), (-9, -1, 21), (2, 1, 28), (13, -1, 26), (24, 1, 20), (34, -1, 15))          # y, from, how far over
    for y, k, reach in rows:
        o += union(chain(f, [(-20 * k, y, 6.6), ((reach - 14) * k, y - 1.5, 6.2), (reach * k, y + 1, 5.4)]), f.sk, f.lw * .75)
        o += P(blob(f, [(-31 * k, y - 5), (-18 * k, y - 5), (-13 * k, y), (-18 * k, y + 5), (-31 * k, y + 5)]), f.sk, 0)
        o += line_pts(f, [(-15 * k, y - 4), (-12 * k, y - .5), (-15 * k, y + 3)], f.lw * .45, f.sh)
    for k, hold in ((-1, left), (1, right)):
        o_ = o
        LOG.append(dict(hold=hold, shows='back', wrist=f.p((-60 * k, 0)), axis=f.p((0, 0)), thumb=f.p((-6 * k, -40)),
                        palm=f.p((0, 40)), nails=0, straight=0, fingers=0, thumb_front=thumb_in_front(o_)))
    return o


# ---------------------------------------------------------------- pinch: thumb and first finger
PINCH = (-16, -76)      # where thumb and first finger meet, local


def pinch(f, arm, item='', behind=''):
    """edge view, palm down or up: the thumb lies in front, on the edge of the thing. The other fingers are behind the
    thing: only their knuckle line shows in the outline. item sits over the hand and under the thumb."""
    px, py = PINCH
    palm = [(-17, 5), (-22, -17), (-21, -42), (-19, -64), (-12, -76), (-2, -73), (4, -78), (11, -69), (16, -72), (21, -61),
            (19, -57), (27, -51), (24, -44), (30, -36), (26, -20), (17, 5), (0, 9)]
    o = behind + base(f, arm, palm=palm) + item
    th = [(-12, -14, 12.5), (-30, -38, 10), (-28, -61, 8.4), (px - 1, py + 3, 6.8)]
    o += finger(f, th, crease=(2,), nail=True, thumb=True)
    o += P(blob(f, [(-19, -6), (-27, -26), (-30, -38), (-18, -36), (-4, -22), (-4, -8), (-12, -2)]), f.sk, 0)
    o += line_pts(f, [(-9, -32), (-1, -22), (-2, -8)], f.lw * .55, f.sh)
    return note_hand(f, 'edge-thumb', th[-1][:2], o, 2)

def pinch_point(wrist, ang, H, chir):
    return Frame(wrist, ang, H, ('', ''), 0, chir).p(PINCH)


# where the fork's handle lies in serve(), hand units: its end, and where it leaves the hand
SERVE = ((14, -20), (-24, -98))


def serve(f, arm, item=''):
    """a serving fork held as one serves: PALM side to us, thumb on top. The handle lies slantwise in the palm; the
    other three fingers close over it, the first finger hooks round it from below and meets the thumb."""
    o = base(f, arm, palm=[(-17, 5), (-24, -12), (-29, -30), (-27, -48), (-14, -60), (2, -66), (16, -63), (29, -52), (31, -34), (25, -16), (17, 5), (0, 9)])
    o += item
    for js in ([(25, -50, 7.6), (21, -38, 7.6), (14, -30, 6.8)], [(16, -59, 8.6), (11, -45, 8.6), (2, -36, 7.6)],
               [(5, -65, 9), (0, -52, 9), (-9, -44, 7.8)], [(-3, -68, 8.8), (-7, -84, 8.2), (-19, -87, 7)]):
        o += finger(f, js, crease=(1,))
    th = [(-14, -13, 13), (-32, -36, 10.4), (-37, -58, 8.8), (-31, -78, 7.2)]
    o += finger(f, th, crease=(2,), thumb=True)
    o += P(blob(f, [(-16, 4), (-19, -3), (-24, -18), (-30, -33), (-22, -38), (-8, -27), (1.5, -13), (0, 3)]), f.sk, 0)
    o += line_pts(f, [(-17, -36), (-7, -26), (-2, -12)], f.lw * .55, f.sh)
    return note_hand(f, 'palm', th[-1][:2], o, 0)


OFFER = (-14, -92)          # the edge of the thing, under the thumb


def offer(f, arm, item='', behind=''):
    """giving, taking or putting up a flat thing: PALM side to us, thumb on TOP. The four fingers lie together behind the
    thing, the thumb lies in front of it. Never the palm down with the thumb below."""
    palm = [(-17, 5), (-24, -12), (-29, -30), (-27, -48), (-14, -58), (2, -60), (16, -57), (28, -47), (30, -32), (25, -16), (17, 5), (0, 9)]
    four = ([(-16, -46, 8.6), (-19, -72, 7.8), (-19, -98, 6.6)], [(-3, -50, 8.8), (-4, -78, 8), (-5, -106, 6.8)],
            [(10, -48, 8.4), (11, -74, 7.6), (9, -100, 6.4)], [(21, -42, 7.4), (24, -64, 6.6), (22, -84, 5.6)])
    o = behind + base(f, arm, palm=palm)
    for js in reversed(four):
        o += finger(f, js, crease=(1,))
    o += P(blob(f, [(-15, 3), (-23, -13), (-25, -40), (-14, -51), (2, -53), (16, -50), (26, -42), (27, -30), (22, -16), (15, 3)]), f.sk, 0)
    o += line_pts(f, [(22, -40), (8, -45), (-6, -42)], f.lw * .45, f.sh)
    o += item
    th = [(-13, -13, 13), (-31, -37, 10.4), (-32, -61, 8.8), (-22, -82, 7.2)]
    o += finger(f, th, crease=(2,), nail=True, thumb=True)
    o += P(blob(f, [(-15, 3), (-20, -8), (-27, -24), (-30, -36), (-20, -38), (-7, -27), (1, -13), (0, 3)]), f.sk, 0)
    o += line_pts(f, [(-15, -36), (-5, -26), (-1, -12)], f.lw * .55, f.sh)
    return note_hand(f, 'palm', th[-1][:2], o, 4, fingers=4)
