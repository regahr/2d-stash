"""One blue ballpoint pen on school squared paper. Volumes are built from looping tangles; shadow is just more loops.
python3 draw.py --t 2.3 --out still.png   (the marks are made on each form and travel with it; outlines are re-traced 8 times a second)"""
import math, random, sys
import numpy as np
import story
from story import state, drops, splash, run
from geom import path, ellipse, xf, limb

story.EASE = 'snap'
INK, PAPER = '#1D2C9E', '#F8F6EF'
BOIL = 0          # which of the three re-traced outlines this picture uses
_clip = [0]
DEFS = []
TWO = 2 * math.pi


# the making steps in order; a step picture shows only what is listed up to it
STEPS = ['paper', 'outline', 'loops', 'shade', 'black', 'faces', 'coffee', 'doodles', 'movement']
PICS = {'9a': 1.4, '9b': 1.5333}
STEP = len(STEPS)


def on(name): return STEP > STEPS.index(name)


def P(d, n=14): return path(d, n)[0]


def D(pts, close=False):
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ('Z' if close else '')


def smooth(pts):
    m = (pts[1:] + pts[:-1]) / 2
    return f'M{m[0][0]:.1f} {m[0][1]:.1f}' + ''.join(f'Q{p[0]:.1f} {p[1]:.1f} {q[0]:.1f} {q[1]:.1f}' for p, q in zip(pts[1:-1], m[1:]))


def pen(d, w=2.0, a=.85, fill='none'):
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w:.1f}" stroke-opacity="{a}" stroke-linecap="round" stroke-linejoin="round"/>'


def paper(polys, col=PAPER): return f'<path d="{"".join(D(p, True) for p in polys)}" fill="{col}"/>'


def clip(polys, inner):
    _clip[0] += 1
    i = f'c{_clip[0]}'
    DEFS.append(f'<clipPath id="{i}">' + ''.join(f'<path d="{D(p, True)}"/>' for p in polys) + '</clipPath>')
    return f'<g clip-path="url(#{i})">{inner}</g>'


def loops(polys, gap, radius, seed, w=1.5, a=.6, turns=1.7, squash=.62, drift=.55, flow=None, anchor=(0, 0), grow=.6, parts=7):
    """coils of the pen laid over a shape. They are seeded from `anchor`, so they ride along with the form."""
    if not on('loops'): return ''
    q = np.vstack(polys)
    x0, y0 = q.min(0); x1, y1 = q.max(0)
    ax, ay = anchor
    out = [[] for _ in range(parts)]
    n = 0
    for j in range(int(math.floor((y0 - ay) / gap)) - 1, int((y1 - ay) / gap) + 2):
        for i in range(int(math.floor((x0 - ax) / gap)) - 1, int((x1 - ax) / gap) + 2):
            r = random.Random((i * 7919 + j * 104729 + seed * 31337) & 0x7fffffff)
            cx, cy = ax + (i + r.random()) * gap, ay + (j + r.random()) * gap
            rad = radius * (1 - grow / 2 + grow * r.random())
            th0 = r.random() * TWO
            rot = flow(cx, cy) if flow else r.random() * math.pi
            rot += (r.random() - .5) * .7
            sg = 1 if r.random() < .5 else -1
            k = int(9 * turns) + 2
            th = th0 + sg * np.linspace(0, turns * TWO, k)
            u = np.linspace(-.5, .5, k)
            wob = 1 + .18 * np.sin(th * 2.3 + th0 * 3)
            lx = rad * np.cos(th) * wob + u * rad * turns * drift * 2
            ly = rad * squash * np.sin(th) * wob
            c, s = math.cos(rot), math.sin(rot)
            out[n % parts].append(smooth(np.c_[cx + lx * c - ly * s, cy + lx * s + ly * c]))
            n += 1
    return ''.join(pen(''.join(d), w, a) for d in out if d)


def tangle(polys, gap, radius, seed, **k):
    return clip(polys, loops(polys, gap, radius, seed, **k))


def outline(pts, w=2.6, seed=0, passes=2, a=.9, closed=False):
    """a quick hand going round the shape, never quite on the same line"""
    if not on('outline'): return ''
    p = np.asarray(pts, float)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    if L[-1] < 2: return ''
    u = np.linspace(0, L[-1], max(5, int(L[-1] / 11)))
    q = np.c_[np.interp(u, L, p[:, 0]), np.interp(u, L, p[:, 1])]
    o = []
    for k in range(passes):
        r = random.Random(seed * 97 + k * 13 + BOIL * 1009)
        ph = [r.random() * TWO for _ in range(4)]
        j = np.c_[np.sin(u / 23 + ph[0]) + .6 * np.sin(u / 61 + ph[1]), np.cos(u / 27 + ph[2]) + .6 * np.cos(u / 53 + ph[3])] * (1.1 + 1.1 * k)
        v = q + j
        if not closed and len(v) > 3:                      # the pen overshoots the ends
            v = np.vstack([v[0] + (v[0] - v[1]) * r.random(), v, v[-1] + (v[-1] - v[-2]) * (r.random() + .3)])
        o.append(pen(smooth(v), w * (1 if k == 0 else .6), a))
    return ''.join(o)


def solid(poly, gap, radius, seed, line=2.8, anchor=(0, 0), **k):
    """paper first (it hides what is behind), then tangle, then the edge"""
    return paper([poly]) + tangle([poly], gap, radius, seed, anchor=anchor, **k) + outline(poly, line, seed, closed=True)


def shadow(poly, region, gap, radius, seed, anchor=(0, 0), **k):
    """denser loops where the shape turns from the light"""
    if not on('shade'): return ''
    return clip([poly], clip([region], loops([region], gap, radius, seed, anchor=anchor, **k)))


def black(poly, seed, anchor=(0, 0)):
    ink = tangle([poly], 9, 13, seed, w=2.4, a=.85, anchor=anchor, turns=2.2) if on('black') else ''
    return paper([poly]) + ink + outline(poly, 2.6, seed, closed=True)


def dot(x, y, rx, ry, seed=0):
    """a pupil: the pen going round and round"""
    if not on('faces'): return ''
    a = np.linspace(0, TWO * 6, 90); u = np.linspace(1, .05, 90)
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{INK}"/>' + pen(D(np.c_[x + rx * 1.06 * u * np.cos(a), y + ry * 1.06 * u * np.sin(a)]), 2, .9)


def room():
    o = [f'<rect width="1080" height="1920" fill="{PAPER}"/>']
    grid = ''.join(f'M{x} 0V1920' for x in range(36, 1080, 54)) + ''.join(f'M0 {y}H1080' for y in range(30, 1920, 54))
    o.append(f'<path d="{grid}" stroke="#A9BBD0" stroke-width="1.6" stroke-opacity=".45" fill="none"/>')
    for y in (300, 960, 1620):
        o.append(f'<circle cx="34" cy="{y}" r="22" fill="#D9D6CC"/><circle cx="36" cy="{y+3}" r="20" fill="#ECE9E0"/>')
    # window
    frame = np.array([(668, 272), (962, 268), (966, 646), (664, 650), (668, 272)], float)
    o.append(outline(frame, 3.4, 3, 3, closed=True))
    glass = np.array([(688, 292), (942, 290), (944, 626), (686, 628), (688, 292)], float)
    o.append(outline(glass, 2, 4, closed=True))
    o.append(outline(np.array([(812, 292), (816, 626)]), 2.6, 5, 3) + outline(np.array([(688, 458), (944, 454)]), 2.6, 6, 3))
    o.append(outline(P('M644 660 L986 656 L980 690 L652 694 Z'), 2.6, 7, closed=True))
    o.append(tangle([P('M644 660 L986 656 L980 690 L652 694 Z')], 16, 16, 8, w=1.4, a=.6))
    o.append(outline(ellipse(880, 352, 30, 30), 2.4, 9, 3, closed=True))
    for i in range(9):
        a = i * TWO / 9
        o.append(outline(np.array([(880 + 42 * math.cos(a), 352 + 42 * math.sin(a)), (880 + 62 * math.cos(a), 352 + 62 * math.sin(a))]), 2.2, 20 + i, 1))
    o.append(outline(P('M694 580 Q700 545 736 552 Q744 515 786 530 Q820 535 808 575'), 2.2, 31, 1))
    o.append(tangle([P('M690 590 Q760 545 830 590 Q890 560 942 580 L942 624 L690 624 Z')], 20, 20, 32, w=1.4, a=.65))
    # the window's shadow side
    o.append(tangle([P('M964 280 L992 296 L994 668 L966 648 Z')], 12, 13, 33, w=1.5, a=.7))
    # floor
    o.append(outline(np.array([(0, 1766), (540, 1758), (1080, 1768)]), 2.8, 40, 2))
    o.append(tangle([P('M80 1762 L860 1762 L760 1806 L120 1800 Z')], 22, 34, 41, w=1.3, a=.5, squash=.22, flow=lambda x, y: 0))
    return ''.join(o)


def head_xf(s):
    b, k = s['bob'], s['shock']
    return 322 + 10 * s['hturn'], 650 + b * .5 - 16 * k, 2 * k + 7 * s['hturn'] + b * .15


def person(s):
    b, k = s['bob'], s['shock']
    o = []
    body = P(f'M282 {848+b} C200 {866+b} 148 {884+b} 130 {940+b} C104 1020 110 1130 100 1240 L546 1240 C540 1120 548 1010 516 {930+b} C494 {880+b} 440 {866+b} 374 {848+b} Z', 22)
    neck = P(f'M288 764 L362 760 L374 {862+b} Q326 {892+b} 278 {864+b} Z')
    o.append(solid(neck, 20, 18, 11, 2.4, (0, b), w=1.3, a=.55))
    o.append(shadow(neck, P(f'M270 770 L390 770 L390 {826+b} Q326 {846+b} 270 {820+b} Z'), 9, 12, 12, (0, b), w=1.5, a=.75))
    o.append(solid(body, 25, 28, 13, 3.2, (0, b), w=1.5, a=.55))
    o.append(shadow(body, P(f'M80 {860+b} L250 {870+b} C170 960 200 1100 190 1250 L80 1250 Z'), 15, 22, 14, (0, b), w=1.6, a=.65))
    o.append(shadow(body, P(f'M240 {860+b} Q326 {990+b} 420 {860+b} L520 {930+b} L470 1240 L250 1240 Z'), 24, 20, 15, (0, b), w=1.3, a=.45))
    for i, d in enumerate((f'M282 {852+b} Q326 {912+b} 376 {850+b}', f'M270 {860+b} Q326 {936+b} 390 {858+b}', f'M196 {970+b} Q170 1060 192 1170', f'M466 {966+b} Q448 1060 462 1150')):
        o.append(outline(P(d), 2.8, 16 + i))
    # head, in its own coordinates so the loops turn with it
    x, y, tilt = head_xf(s)
    h = []
    tx, ty = 22 * s['hturn'], 18 * (s['hdown'] - .55)
    for sd in (-1, 1):
        ear = ellipse(sd * 150, 12, 30, 42, sd * -12)
        h.append(solid(ear, 14, 13, 20 + sd, 2.6, w=1.4, a=.65))
        h.append(outline(P(f'M{sd*146} -8 C{sd*170} -6 {sd*168} 30 {sd*146} 34'), 2.2, 22 + sd))
    face = P('M0 -184 C88 -186 148 -122 146 -30 C150 70 106 168 2 178 C-102 170 -150 72 -146 -30 C-148 -122 -90 -182 0 -184 Z', 22)
    h.append(paper([face]) + tangle([face], 24, 24, 23, w=1.2, a=.34))
    h.append(shadow(face, P('M-150 -110 C-96 -40 -124 80 -40 170 L-170 180 L-170 -120 Z'), 11, 15, 24, w=1.3, a=.62))
    h.append(shadow(face, P('M-70 150 Q0 196 70 150 L80 190 L-80 190 Z'), 10, 13, 25, w=1.3, a=.6))
    for sd in (-1, 1) if on('faces') else (): h.append(loops([ellipse(sd * 96 + tx, 58 + ty, 20, 13)], 11, 13, 26 + sd, w=1.5, a=.6, turns=2.4, flow=lambda a_, b_: -.5))
    h.append(outline(face, 3, 27, 2, closed=True))
    f = []
    px, py = s['lx'] * 15, s['ly'] * 14
    for sd in (-1, 1):
        cx = sd * 57
        rx, ry = 40 + 3 * k, 33 + 20 * k
        eye = ellipse(cx, -4, rx, ry)
        f.append(paper([eye], '#FFFEFA') + outline(eye, 3.4, 30 + sd, 3, closed=True))
        f.append(dot(cx + px, -4 + py * min(1, ry / 40), 15 - 2 * k, 17 - 3 * k))
        f.append(f'<circle cx="{cx+px-5:.1f}" cy="{-9+py:.1f}" r="4.5" fill="#FFFEFA"/>')
        if k < .3:
            lidp = P(f'M{cx-rx-2} {-16} Q{cx} {-48+10*(1-k)} {cx+rx+2} {-18}')
            f.append(paper([np.vstack([lidp, P(f'M{cx+rx+2} -18 Q{cx} -56 {cx-rx-2} -16')])]) + outline(lidp, 3.4, 33 + sd))
        lift = 32 * k
        brow = P(f'M{sd*100} {-52-lift*.4} Q{sd*58} {-72-lift*1.4} {sd*14} {-54-lift}')
        band = np.vstack([brow, brow[::-1] + (0, 13)])
        f.append(black(band, 36 + sd))
    nose = P('M4 -8 C10 16 40 38 34 58 C28 78 -8 76 -18 62')
    ball = P('M4 -8 C10 16 40 38 34 58 C28 78 -8 76 -18 62 C-20 40 -6 24 4 -8 Z')
    f.append(paper([ball]) + tangle([ball], 14, 11, 40, w=1.1, a=.42))
    f.append(outline(nose, 3.2, 41))
    if k < .2:
        f.append(outline(P('M-38 114 Q0 134 40 110'), 3.6, 42, 3))
        f.append(outline(P('M34 102 Q46 110 44 122'), 2.4, 43, 1))
    else:
        m = ellipse(2, 116 + 6 * k, 18 + 15 * k, 9 + 31 * k)
        f.append(black(m, 44))
        tongue = ellipse(4, 120 + 27 * k, 11 + 8 * k, 4 + 8 * k)
        f.append(paper([tongue]) + tangle([tongue], 8, 9, 45, w=1.5, a=.7) + outline(tongue, 2, 46, 1, closed=True))
    if on('faces'): h.append(f'<g transform="translate({tx:.1f} {ty:.1f})">{"".join(f)}</g>')
    hair = P('M-150 -4 L-186 -76 L-160 -78 L-180 -152 L-136 -148 L-128 -214 L-84 -192 L-48 -252 L-22 -208 L28 -262 L42 -212 L108 -244 L100 -198 L170 -196 L138 -158 L188 -110 L156 -98 L172 -40 L148 -8 C140 -56 124 -92 92 -116 C60 -92 30 -130 0 -104 C-30 -134 -70 -100 -96 -122 C-128 -92 -140 -50 -150 -4 Z')
    h.append(paper([hair]) + (tangle([hair], 12, 17, 50, w=2.2, a=.82, turns=2.1) if on('black') else ''))
    if on('black'): h.append(shadow(hair, P('M-190 -10 L-190 -180 L-40 -130 L-60 -100 Z'), 9, 12, 51, w=2, a=.8))
    r = random.Random(52)
    for i in range(46 if on('black') else 0):
        a = -math.pi * (.04 + .92 * i / 45)
        p0 = np.array((136 * math.cos(a), -96 + 100 * math.sin(a)))
        p2 = p0 * 1.22 + (26 + r.random() * 20, -12 - r.random() * 24)
        h.append(pen(f'M{p0[0]:.0f} {p0[1]:.0f}Q{(p0[0]+p2[0])/2+14:.0f} {(p0[1]+p2[1])/2-14:.0f} {p2[0]:.0f} {p2[1]:.0f}', 1.8, .8))
    h.append(outline(hair, 2.4, 53, 1, closed=True))
    o.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({tilt:.2f} 0 160)">{"".join(h)}</g>')
    return ''.join(o)


def laptop():
    lid = P('M66 982 Q66 958 90 958 L434 952 Q458 952 462 978 L490 1220 L96 1226 Z')
    o = [paper([lid])]
    lines = ''.join(f'M{x} 940L{x-150} 1240' for x in range(90, 640, 13))
    if on('loops'): o.append(clip([lid], pen(lines, 1.3, .42)))
    o.append(shadow(lid, P('M330 940 L500 940 L500 1240 L270 1240 Z'), 16, 20, 60, w=1.4, a=.55))
    o.append(outline(lid, 3.2, 61, closed=True))
    base = P('M84 1220 L512 1214 L508 1242 L90 1248 Z')
    o.append(solid(base, 11, 13, 62, 2.6, w=1.6, a=.7))
    o.append(solid(ellipse(276, 1088, 28, 30), 10, 11, 63, 2.8, w=1.8, a=.8))
    return ''.join(o)


def desk():
    o = []
    for i, d in enumerate(('M62 1300 L106 1302 L98 1760 L64 1758 Z', 'M784 1302 L830 1300 L824 1762 L794 1760 Z')):
        o.append(solid(P(d), 14, 17, 70 + i, 3, w=1.5, a=.7))
    top = P('M-20 1236 L876 1236 L878 1266 L-20 1270 Z'); side = P('M-20 1266 L878 1262 L874 1314 L-20 1320 Z')
    o.append(solid(top, 34, 30, 72, 3, w=1.2, a=.45, squash=.25, flow=lambda x, y: 0))
    o.append(solid(side, 13, 24, 73, 3, w=1.6, a=.68, squash=.35, flow=lambda x, y: 0))
    o.append(tangle([P('M-20 1300 L875 1296 L874 1314 L-20 1320 Z')], 10, 16, 74, w=1.5, a=.7, squash=.3, flow=lambda x, y: 0))
    return ''.join(o)


def halo(p, w=22): return f'<path d="{D(p, True)}" fill="{PAPER}" stroke="{PAPER}" stroke-width="{w}" stroke-linejoin="round"/>'


def cat(s):
    o = []
    tail = limb((560, 1206), (372, 1216), (424, 1062), 34, 18)
    o.append(halo(tail))
    o.append(solid(tail, 12, 17, 80, 2.8, w=1.5, a=.6))
    for i, d in enumerate(('M400 1070 L470 1090 L466 1112 L392 1096 Z', 'M360 1140 L430 1130 L434 1156 L366 1170 Z', 'M400 1230 L440 1180 L464 1196 L436 1250 Z')):
        o.append(shadow(tail, P(d), 7, 11, 81 + i, w=1.7, a=.85))
    body = P('M590 958 C520 976 488 1070 490 1150 C490 1226 530 1244 610 1244 C700 1246 760 1230 758 1144 C758 1060 718 972 644 956 Z', 22)
    o.append(halo(body))
    o.append(solid(body, 15, 22, 84, 3, w=1.5, a=.58))
    o.append(shadow(body, P('M470 940 L580 950 C520 1050 530 1170 590 1260 L470 1260 Z'), 10, 16, 85, w=1.5, a=.68))
    chest = ellipse(630, 1118, 56, 98)
    o.append(paper([chest]) + tangle([chest], 24, 14, 86, w=1.1, a=.4) )
    for i, d in enumerate(('M480 1096 Q540 1094 576 1126 Q530 1116 486 1122 Z', 'M484 1144 Q536 1136 566 1170 Q526 1156 486 1170 Z', 'M488 1192 Q530 1182 556 1212 Q520 1204 498 1214 Z',
                           'M760 1102 Q716 1096 690 1126 Q730 1118 758 1128 Z', 'M758 1152 Q724 1146 698 1174 Q730 1166 756 1176 Z')):
        o.append(black(P(d), 87 + i))
    for i, x in enumerate((596, 658)):
        paw_ = ellipse(x, 1224, 31, 22)
        o.append(paper([paw_]) + tangle([paw_], 18, 12, 93 + i, w=1.2, a=.45) + outline(paw_, 2.8, 95 + i, closed=True))
        for dx in (-9, 9): o.append(outline(np.array([(x + dx, 1230), (x + dx, 1245)]), 2.2, 97, 1))
    # head: a ball with huge ears
    x, y, rot = 598 + 8 * s['turn'], 886, 6 * s['turn']
    h = []
    for sd in (-1, 1):
        ear = P(f'M{sd*40} -84 Q{sd*90} -156 {sd*134} -172 Q{sd*146} -100 {sd*118} -20 Z')
        h.append(solid(ear, 12, 15, 100 + sd, 2.8, w=1.5, a=.65))
        inner = P(f'M{sd*66} -84 Q{sd*96} -130 {sd*118} -142 Q{sd*124} -100 {sd*108} -56 Z')
        h.append(tangle([inner], 8, 10, 102 + sd, w=1.6, a=.8) + outline(inner, 2, 104 + sd, 1, closed=True))
    head = P('M0 -104 C80 -106 130 -58 130 0 L154 14 L132 24 L152 46 L122 50 C100 92 58 106 0 106 C-58 106 -100 92 -122 50 L-152 46 L-132 24 L-154 14 L-130 0 C-130 -58 -80 -106 0 -104 Z', 20)
    h.append(halo(head))
    h.append(solid(head, 17, 19, 106, 3, w=1.35, a=.5))
    h.append(shadow(head, P('M-170 -120 C-96 -60 -112 50 -20 120 L-170 130 Z'), 10, 14, 107, w=1.4, a=.62))
    for i, d in enumerate(('M-8 -102 L8 -102 L2 -54 Z', 'M-44 -96 L-28 -100 L-20 -60 Z', 'M44 -96 L28 -100 L20 -60 Z', 'M-132 -6 L-88 8 L-130 12 Z', 'M132 -6 L88 8 L130 12 Z')):
        h.append(black(P(d), 108 + i))
    f = []
    muz = [ellipse(-26, 48, 38, 29), ellipse(26, 48, 38, 29), ellipse(0, 74, 30, 20)]
    for m_ in muz: f.append(paper([m_]))
    f.append(loops([ellipse(0, 50, 50, 28)], 26, 9, 115, w=1, a=.35))
    lid = s['lid']
    for sd in (-1, 1):
        cx = sd * 56
        f.append(paper([ellipse(cx, -12, 52, 47)]))                       # clean paper round each eye
        if lid > .9:
            f.append(outline(P(f'M{cx-38} -2 Q{cx} -44 {cx+38} -4'), 6, 116 + sd, 2))
            continue
        cut = -52 + 70 * lid
        eye = ellipse(cx, -12, 42, 41)
        f.append(paper([eye], '#FFFEFA') + dot(cx - 14 + 3 * s['turn'], -3, 12, 21) + f'<circle cx="{cx-18+3*s["turn"]:.1f}" cy="-8" r="4.5" fill="#FFFEFA"/>')
        lidp = np.array([(cx - 50, -60), (cx + 50, -60), (cx + 46, cut), (cx - 46, cut), (cx - 50, -60)], float)
        hatch = ''.join(f'M{cx+k} -58L{cx+k-14} {cut}' for k in range(-34, 52, 17))
        f.append(clip([eye], paper([lidp]) + pen(hatch, 1.4, .55)))
        f.append(outline(eye, 2.6, 120 + sd, 1, closed=True) + outline(np.array([(cx - 45, cut), (cx, cut - 2), (cx + 45, cut)]), 5.5, 122 + sd, 2))
    f.append(black(P('M-16 24 Q0 16 16 24 Q10 38 0 44 Q-10 38 -16 24 Z'), 124))
    m = s['pleased']
    f.append(outline(np.array([(0, 42), (0, 54)]), 2.8, 125, 2))
    for sd in (-1, 1):
        f.append(outline(P(f'M0 52 Q{sd*20} {74+5*m} {sd*(44+9*m)} {54-15*m}'), 3.6, 126 + sd, 2))
        for j, (dy, ey) in enumerate(((36, 16), (52, 58), (68, 96))):
            f.append(outline(P(f'M{sd*66} {dy} Q{sd*130} {(dy+ey)/2-12} {sd*198} {ey}'), 1.8, 130 + j * 2 + sd, 1))
        for q in range(3): f.append(f'<circle cx="{sd*(34+q*11)}" cy="{46+(q%2)*9}" r="2.4" fill="{INK}"/>')
    if on('faces'): h.append(f'<g transform="translate({16 * s["turn"]:.1f} 0)">{"".join(f)}</g>')
    o.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.2f} 0 90)">{"".join(h)}</g>')
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx, sy = 670, 1074
    mx, my = (sx + px) / 2, (sy + py) / 2 + 24
    a = limb((sx, sy), (mx, my), (px - 8, py), 36, 25)
    f = ellipse(px, py, 37, 29)
    ang = math.atan2(py - sy, px - sx)
    o = [paper([a, f]), tangle([a, f], 13, 19, 140, w=1.5, a=.55, anchor=(px, py), flow=lambda x, y: ang)]
    o.append(shadow(a, xf(a, 0, 30), 9, 13, 141, (px, py), w=1.4, a=.6))
    for i, u in enumerate((.4, .6)):
        c = np.array((sx + (px - sx) * u, sy + (py - sy) * u + 8)); n = np.array((-math.sin(ang), math.cos(ang))) * 34
        band = np.array([c - n - (7, 0), c - n + (9, 0), c + (3, 0), c - n - (7, 0)])
        o.append(black(band, 142 + i))
    o.append(paper([ellipse(px + 8, py, 25, 22)]) + tangle([ellipse(px + 8, py, 25, 22)], 20, 10, 144, w=1, a=.4, anchor=(px, py)))
    o.append(outline(a[2:19], 3, 145) + outline(a[27:46], 3, 146) + outline(np.vstack([f[-18:], f[:22]]), 3, 147))
    for dy in (-9, 9): o.append(outline(np.array([(px + 18, py + dy), (px + 37, py + dy + 1)]), 2.4, 148, 1))
    return ''.join(o)


def cup(s):
    T = lambda q: xf(q, s['cx'], s['cy'], s['cr'])
    # the loops are made on the standing cup, then the whole cup is turned
    handle = P('M56 -50 C150 -66 152 66 52 54 L55 30 C108 42 112 -36 60 -24 Z', 20)
    body = P('M-70 -82 L70 -82 L61 62 Q56 86 32 86 L-32 86 Q-56 86 -61 62 Z')
    o = [solid(handle, 10, 12, 150, 3, w=1.7, a=.75), solid(body, 18, 19, 151, 3.6, w=1.5, a=.55)]
    o.append(shadow(body, P('M-90 -90 L-34 -90 Q-48 0 -30 100 L-90 100 Z'), 11, 13, 152, w=1.6, a=.65))
    shine = P('M18 -58 Q32 -62 36 -56 L32 60 Q24 68 18 60 Z')
    o.append(paper([shine]) + outline(shine, 1.6, 153, 1, closed=True))
    rim = ellipse(0, -82, 70, 19); liq = ellipse(0, -81, 56, 12)
    o.append(paper([rim]) + outline(rim, 2.8, 154, closed=True))
    o.append(black(liq, 155))
    return f'<g transform="translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})">{"".join(o)}</g>'


def wild(pts, seed, n, w, a, jit):
    """the pen losing its temper: one unbroken line thrown back and forth"""
    r = random.Random(seed)
    lo, hi = pts.min(0), pts.max(0)
    c = (lo + hi) / 2; rx, ry = (hi - lo) / 2
    out = []
    for i in range(n):
        q = pts[r.randrange(len(pts))]
        u = .25 + .8 * r.random()
        out.append(c + (q - c) * u + (r.uniform(-jit, jit), r.uniform(-jit, jit)))
    return pen(smooth(np.array(out)), w, a)


def coffee(s):
    """the old-cartoon splash outline, scrubbed nearly solid, curls breaking loose along its top"""
    u = s['spill']
    if u is None or not on('coffee'): return ''
    o = []
    d = splash(s, loose=True)
    if d:
        pts = path(d.split(' M')[0], 22)[0]
        top = pts[:-1]
        at = (s['cx'], s['cy'])
        o.append(paper([pts]))
        o.append(tangle([pts], 19, 19, 161, w=2.5, a=.95, turns=2.3, anchor=at) + tangle([pts], 30, 30, 165, w=1.9, a=.85, anchor=at))
        low = (pts - pts.mean(0)) * .8 + pts.mean(0) + (6, 22)
        o.append(clip([pts], loops([low], 14, 14, 167, w=2.2, a=.85, anchor=at)))   # pressed harder near the rim
        o.append(outline(pts, 2.8, 163 + BOIL, 2, closed=True))
        r = random.Random(166 + BOIL)
        curls = []
        for q in top[4:-14:3]:
            n = np.linspace(0, TWO * (1.2 + r.random()), 18) + r.random() * TWO
            rad = 8 + 12 * r.random()
            curls.append(pen(smooth(np.c_[q[0] + rad * np.cos(n) + r.uniform(-5, 5), q[1] + rad * .8 * np.sin(n) + r.uniform(-7, 3)]), 1.9, .85))
        o.append(''.join(curls))
    for i, (x, y, sz, a) in enumerate(drops(s)[:5] if d else drops(s)):
        tear = xf(P(f'M0 {-sz*2.1} C{sz*.5} {-sz*.6} {sz*1.15} {-sz*.1} {sz*1.15} {sz*.35} C{sz*1.15} {sz*1.6} {-sz*1.15} {sz*1.6} {-sz*1.15} {sz*.35} C{-sz*1.15} {-sz*.1} {-sz*.5} {-sz*.6} 0 {-sz*2.1} Z'), x, y, a)
        o.append(paper([tear]) + wild(tear, 190 + i, 30, 2.6, .92, 2) + outline(tear, 2.4, 171 + i, 1, closed=True))
    if u > .25:
        g = min(1, (u - .25) * 1.4)
        st = ellipse(915, 1770, 30 + 100 * g, 10 + 26 * g)
        o.append(wild(st, 200, int(40 + 90 * g), 2.4, .85, 12) + outline(st, 2, 201, 1, closed=True))
    return ''.join(o)


def doodles():
    """what the hand draws in the margin while waiting: no letters"""
    if not on('doodles'): return ''
    o = []
    def L(d, w=3.0, seed=0, n=2, closed=False): o.append(outline(P(d), w, seed, n, closed=closed))
    # a mouse, watching
    L('M190 1660 C190 1590 290 1580 330 1640 C350 1672 320 1690 270 1690 C230 1690 190 1686 190 1660 Z', 3.2, 301, closed=True)
    o.append(outline(ellipse(282, 1598, 24, 26), 3, 302, closed=True) + outline(ellipse(282, 1600, 11, 12), 2, 303, 1, closed=True))
    o.append(f'<circle cx="314" cy="1646" r="6" fill="{INK}"/><circle cx="345" cy="1668" r="7" fill="{INK}"/>')
    L('M192 1668 C140 1690 120 1640 150 1620 C176 1606 180 1646 150 1650', 2.8, 304, 1)
    for i, d in enumerate(('M332 1664 L382 1650', 'M332 1674 L384 1680')): L(d, 2, 305 + i, 1)
    # a star, a spiral, a paper plane, a heart, a fish
    star = [(600 + (70 if i % 2 == 0 else 30) * math.cos(-math.pi / 2 + i * math.pi / 5), 1440 + (70 if i % 2 == 0 else 30) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(11)]
    o.append(outline(np.array(star), 3, 310, 2, closed=True))
    o.append(tangle([np.array(star)], 16, 15, 311, w=1.5, a=.7))
    a = np.linspace(0, TWO * 3.4, 140)
    o.append(outline(np.c_[240 + (6 + 3.4 * a) * np.cos(a), 1448 + (6 + 3.4 * a) * np.sin(a)], 2.6, 312, 1))
    L('M470 1590 L650 1540 L560 1660 L540 1610 Z', 3.2, 313, closed=True); L('M540 1610 L650 1540', 2.4, 314, 1)
    o.append(pen('M455 1610 Q420 1640 380 1600 M440 1650 Q420 1670 396 1660', 2.4, .8))
    L('M690 1700 C640 1660 650 1620 680 1628 C692 1630 696 1642 692 1650 C700 1620 744 1624 736 1658 C730 1680 710 1692 690 1700 Z', 3, 315, closed=True)
    L('M640 1856 C690 1812 760 1812 800 1856 C760 1896 690 1896 640 1856 Z', 3, 316, closed=True)
    L('M800 1856 L846 1824 L840 1890 Z', 3, 317, closed=True)
    o.append(f'<circle cx="668" cy="1850" r="6" fill="{INK}"/>')
    L('M150 1850 Q190 1820 230 1850 T310 1850 T390 1850', 3, 318, 1)
    return ''.join(o)


_room = None


def picture(t):
    global BOIL, _room
    BOIL = (int(round(t * 30)) // 4) % 3 if on('movement') else 0
    _clip[0] = 0; DEFS.clear()
    s = state(t)
    if _room is None or _room[0] != BOIL:
        a = len(DEFS); body = room()
        _room = (BOIL, body, DEFS[a:], _clip[0])
    else:
        DEFS.extend(_room[2]); _clip[0] = _room[3]
    head = f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg">'
    if not on('outline'): return head + _room[1] + '</svg>'
    o = [_room[1], doodles(), person(s), laptop(), desk()]
    shade = [ellipse(300, 1254, 240, 10)] + ([ellipse(s['cx'], 1245, 80, 9)] if t <= 2.22 else [])
    o.append(tangle(shade, 10, 20, 210, w=1.5, a=.7, squash=.2, flow=lambda x, y: 0))
    o += [cat(s), cup(s), paw(s), coffee(s)]
    if s['mark'] > .05 and on('faces'):
        for i, d in enumerate(('M512 556 L562 518', 'M528 618 L590 602', 'M494 500 L516 444')):
            o.append(outline(P(d), 6 * s['mark'], 220 + i, 3))
    return f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg"><defs>{"".join(DEFS)}</defs>{"".join(o)}</svg>'


if __name__ == '__main__':
    if '--step' in sys.argv:
        i = sys.argv.index('--step'); name = sys.argv[i + 1]; del sys.argv[i:i + 2]
        STEP = int(name.rstrip('abc'))
        if name in PICS: sys.argv += ['--t', str(PICS[name])]
    run(picture)
