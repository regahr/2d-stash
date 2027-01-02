"""Space: rounded geometric shapes, no outlines, big gradients, glow, the window opens on planets.
python3 draw.py --t 2.3 --out still.png  |  python3 draw.py --all frames --from 0 --to 40"""
import math, random, sys
import story
from story import state, drops, splash, run, DESK_Y, EDGE, CAT_DX

story.EASE = 'float'

DEFS, _n = [], [0]
STEP = 4     # 1 bare shapes, 2 colour fades, 3 planets and sky, 4 glow (the finished picture)


def grey(col):
    """step 1: every colour becomes its own light or dark grey"""
    if STEP > 1 or not col.startswith('#'): return col
    v = [int(col[i:i + 2], 16) for i in (1, 3, 5)]
    y = int(40 + .82 * (.3 * v[0] + .59 * v[1] + .11 * v[2]))
    return f'#{y:02x}{y:02x}{y + 6 if y < 249 else y:02x}'


def uid():
    _n[0] += 1
    return f'g{_n[0]}'


def grad(a, b, x1=0, y1=0, x2=0, y2=1, ao=1, bo=1):
    if STEP == 1:                                                  # no fades yet: one flat grey
        return grey('#' + ''.join(f'{(int(a[i:i + 2], 16) + int(b[i:i + 2], 16)) // 2:02x}' for i in (1, 3, 5)))
    i = uid()
    DEFS.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}" stop-opacity="{ao}"/><stop offset="1" stop-color="{b}" stop-opacity="{bo}"/></linearGradient>')
    return f'url(#{i})'


def radial(col, a=1.0):
    i = uid()
    DEFS.append(f'<radialGradient id="{i}"><stop offset="0" stop-color="{col}" stop-opacity="{a}"/><stop offset=".45" stop-color="{col}" stop-opacity="{a*.45:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
    return f'url(#{i})'


def clip(d):
    i = uid()
    DEFS.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    return i


def rp(pts, r):
    """a polygon with rounded corners; r one number or one per corner"""
    n = len(pts); rs = r if isinstance(r, (list, tuple)) else [r] * n
    out = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[i - 1], pts[(i + 1) % n]
        la, lb = math.hypot(ax - x, ay - y) or 1, math.hypot(bx - x, by - y) or 1
        ka, kb = min(rs[i] / la, .5), min(rs[i] / lb, .5)
        p = (x + (ax - x) * ka, y + (ay - y) * ka); q = (x + (bx - x) * kb, y + (by - y) * kb)
        out.append(f'{"M" if i == 0 else "L"}{p[0]:.1f} {p[1]:.1f} Q{x:.1f} {y:.1f} {q[0]:.1f} {q[1]:.1f}')
    return ' '.join(out) + 'Z'


def box(x, y, w, h, r): return rp([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], r)


def ell(cx, cy, rx, ry=None):
    ry = ry or rx
    return f'M{cx-rx:.1f} {cy:.1f}a{rx} {ry} 0 1 0 {2*rx} 0a{rx} {ry} 0 1 0 {-2*rx} 0Z'


def F(d, fill, extra=''): return f'<path d="{d}" fill="{grey(fill)}" {extra}/>'


def L(d, col, w, extra=''):
    return f'<path d="{d}" fill="none" stroke="{grey(col)}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def G(inner, tr): return f'<g transform="{tr}">{inner}</g>'


def glow(cx, cy, r, col, a=.6): return F(ell(cx, cy, r), radial(col, a)) if STEP >= 4 else ''


def facet(d, fill, facets=()):
    """a shape with flat hard-edged faces of light and dark laid inside it"""
    c = clip(d)
    return F(d, fill) + f'<g clip-path="url(#{c})">' + ''.join(F(fd, col, f'opacity="{op}"') for fd, col, op in facets) + '</g>'


def sky(t):
    win = 'M236 1190 V540 C236 300 420 130 650 130 C880 130 1064 300 1064 540 V1190Z'
    c = clip(win)
    o = [L(win, '#22E3CF', 46, 'opacity=".55" filter="url(#blur22)"') if STEP >= 4 else '', F(win, grad('#1B1168', '#FF7A5C'))]
    i = [F(ell(650, 980, 640, 420), radial('#FF5FA8', .75)) if STEP >= 4 else '', glow(470, 420, 330, '#5A38E0', .8)]
    r = random.Random(8)
    for n in range(90):
        x, y = r.uniform(250, 1050), r.uniform(140, 900)
        a = .35 + .55 * r.random() * (.8 + .2 * math.sin(t * math.pi + n))
        i.append(F(ell(x, y, r.uniform(1.6, 4.4)), '#FFF4E8', f'opacity="{a:.2f}"'))
    for x, y in ((540, 250), (968, 660), (330, 560)):
        i.append(F(f'M{x} {y-22}Q{x+3} {y-3} {x+22} {y}Q{x+3} {y+3} {x} {y+22}Q{x-3} {y+3} {x-22} {y}Q{x-3} {y-3} {x} {y-22}Z', '#FFF4E8'))
    # the big ringed planet
    px, py = 824 - 18 * (t - 2.3), 440 + 8 * (t - 2.3)          # planets drift slowly
    ring_back = f'M{px-200} {py} A200 52 0 0 1 {px+200} {py}'
    ring_front = f'M{px-200} {py} A200 52 0 0 0 {px+200} {py}'
    ball = ell(px, py, 126); bc = clip(ball)
    i.append(glow(px, py, 230, '#FFA53D', .55))
    i.append(G(L(ring_back, '#FFE3A8', 18), f'rotate(-18 {px} {py})'))
    i.append(F(ball, grad('#FFD15C', '#F0582E', .1, 0, .7, 1)))
    i.append(f'<g clip-path="url(#{bc})">' + G(F(box(px - 180, py - 64, 360, 30, 15), '#E8602F', 'opacity=".6"') + F(box(px - 180, py + 8, 360, 46, 20), '#C93F5C', 'opacity=".55"'), f'rotate(-18 {px} {py})')
             + F(ell(px + 70, py + 40, 150), '#4A1470', 'opacity=".35"') + '</g>')
    i.append(G(L(ring_front, '#FFE3A8', 18) + L(f'M{px-172} {py+2} A172 40 0 0 0 {px+172} {py+2}', '#22E3CF', 8), f'rotate(-18 {px} {py})'))
    # teal moon
    mx, my = 446 + 22 * (t - 2.3), 320 - 7 * (t - 2.3)
    i.append(glow(mx, my, 120, '#22E3CF', .6) + F(ell(mx, my, 56), grad('#7DFFE6', '#119FA8', 0, 0, 1, 1)) + F(ell(mx - 20, my - 14, 13) + ell(mx + 22, my + 20, 9) + ell(mx + 12, my - 24, 6), '#0E7F90', 'opacity=".55"'))
    i.append(glow(980, 800, 50, '#FF8AC8', .9) + F(ell(980, 800, 22), '#FFC1E0'))
    # soft clouds and a far rounded city
    i.append(f'<g opacity=".5" transform="translate({14 * (t - 2.3):.1f} 0)">' + F(box(640, 730, 300, 56, 28), '#FFD6EC') + F(ell(730, 734, 56), '#FFD6EC') + F(ell(806, 738, 40), '#FFD6EC') + '</g>')
    for x, w, h in ((270, 70, 180), (356, 54, 120), (760, 62, 150), (838, 88, 240), (942, 58, 170), (1010, 70, 210)):
        i.append(F(box(x, 1190 - h, w, h + 40, w / 2), grad('#7A2A9E', '#3B1470')))
        i.append(F(''.join(box(x + w * .3, 1190 - h + 40 + k * 34, 9, 15, 3) for k in range(3)), '#FFC24B'))
    if STEP >= 3: o.append(f'<g clip-path="url(#{c})">' + ''.join(i) + '</g>')
    if STEP >= 4: o.append(L(win, grad('#8FFFF0', '#FF9A4A'), 16))
    o.append(F(box(206, 1172, 888, 40, 20), grad('#6E46E8', '#3A1E90')))
    return ''.join(o)


def room(t):
    o = [F('M0 0H1080V1920H0Z', grad('#1A0B45', '#3A1478'))]
    o.append(glow(-40, 260, 520, '#7A35D8', .7))
    for x, y, w, h in ((66, 200, 16, 250), (130, 120, 10, 130), (176, 520, 12, 200)):
        if STEP >= 4: o.append(F(box(x, y, w, h, w / 2), grad('#22E3CF', '#22E3CF', ao=0, bo=.75)))
    o.append(sky(t))
    # floor: a dark disc with a ring of light under the desk
    o.append(F('M-60 1690 Q540 1610 1140 1690 V1960H-60Z', grad('#4A1C96', '#160838')))
    o.append(glow(540, 1740, 560, '#22E3CF', .28))
    if STEP >= 4: o.append(L(ell(500, 1780, 450, 66), '#FF8A3D', 8, 'opacity=".8" filter="url(#blur3)"'))
    return ''.join(o)


def person(s):
    b, k = s['bob'], s['shock']
    o = []
    # long coat: a wide rounded trapezoid
    coat = rp([(236, 806 + b), (428, 806 + b), (548, 882 + b), (584, 1250), (84, 1250), (118, 882 + b)], [44, 44, 74, 20, 20, 74])
    o.append(facet(coat, grad('#4A6BF0', '#24309E'), [(rp([(60, 800), (230, 800), (168, 1000), (190, 1300), (60, 1300)], 10), '#171F78', .65),
                                                    (rp([(430, 800), (620, 900), (492, 930)], 6), '#8FB0FF', .7)]))
    shirt = rp([(262, 806 + b), (400, 806 + b), (340, 1010 + b)], [8, 8, 30])
    o.append(F(shirt, grad('#8FFFF0', '#19B7B4')))
    o.append(F(rp([(236, 806 + b), (276, 800 + b), (340, 1014 + b), (244, 916 + b)], 8), '#6F90FF') + F(rp([(428, 806 + b), (390, 800 + b), (340, 1014 + b), (436, 912 + b)], 8), '#3B55D6'))
    o.append(F(box(294, 736, 72, 96 + b, 26), '#B9677A'))
    h = []
    tx, ty = 20 * s['hturn'], 16 * (s['hdown'] - .55)
    for sd in (-1, 1):
        h.append(F(box(sd * 150 - 24, -18, 48, 74, 22), '#E49476' if sd < 0 else '#B9677A'))
    face = rp([(-142, -158), (142, -158), (152, 50), (64, 170), (-64, 170), (-152, 50)], [70, 70, 70, 56, 56, 70])
    h.append(facet(face, grad('#FFC199', '#E58A72', 0, 0, 1, .6), [(rp([(60, -200), (220, -200), (220, 220), (20, 220), (108, 40)], 4), '#9A3F7E', .34),
                                                                  ]))
    hair = rp([(-176, -4), (-184, -148), (-112, -196), (-70, -250), (30, -222), (90, -262), (116, -204), (184, -178), (176, -4), (140, -26), (130, -106),
               (60, -82), (52, -126), (-34, -88), (-38, -130), (-108, -98), (-138, -30)], 22)
    h.append(facet(hair, grad('#35177A', '#14092E'), [(rp([(-150, -150), (-66, -232), (-60, -150)], 8), '#7B4AE0', .85), (rp([(10, -200), (86, -244), (96, -170)], 8), '#7B4AE0', .65),
                                                     (rp([(-200, -60), (-142, -90), (-142, 0), (-200, 0)], 2), '#22E3CF', .55)]))
    fc = clip(face)
    if STEP >= 4: h.append(f'<g clip-path="url(#{fc})">' + F('M112 -120 H200 V200 H40 L108 116 Q142 74 140 30Z', '#22E3CF', 'opacity=".5"') + '</g>')
    f0 = len(h)
    h.append(F(rp([(tx * 0 - 12, -10), (16, 56), (-24, 62)], 4), '#FFD9B8'))
    for sd in (-1, 1):
        ex = sd * 66; w, hh = 84 + 20 * k, 46 + 64 * k
        d = box(ex - w / 2, 2 - hh / 2, w, hh, hh * .48); c = clip(d)
        px, py = ex + s['lx'] * (w / 2 - 22 - 4 * k), 2 + s['ly'] * (hh / 2 - 17 - 8 * k)
        h.append(F(d, '#FFFFFF') + f'<g clip-path="url(#{c})">' + F(box(px - 18 + 2 * k, py - 20 + 2 * k, 36 - 4 * k, 40 - 4 * k, 15), '#1C0B45') + F(box(px + 1, py - 15, 11 + 4 * k, 12 + 4 * k, 5), '#8FFFF0') + F(box(px - 10, py + 6, 6, 6, 3), '#FFFFFF') + '</g>')
        h.append(F(box(ex - w / 2 - 3, 2 - hh / 2 - 7, w + 6, 13, 6), '#2A1055'))
    up = 50 * k
    h.append(F(rp([(-124, -46 - up * .6), (-30, -56 - up * 1.3), (-28, -32 - up * 1.3), (-120, -24 - up * .6)], 9), '#1C0B45'))
    h.append(F(rp([(124, -46 - up * .6), (30, -56 - up * 1.3), (28, -32 - up * 1.3), (120, -24 - up * .6)], 9), '#1C0B45'))
    for sd in (-1, 1): h.append(F(box(sd * 100 - 30, 56, 60, 22, 11), '#FF6F6F', 'opacity=".55"'))
    if k < .2: h.append(F(box(-32, 108, 64, 14, 7), '#8E2A52'))
    else:
        mw, mh = 34 + 30 * k, 12 + 56 * k
        d = box(-mw / 2 + 2, 118 - mh * .36, mw, mh, mw * .42); c = clip(d)
        h.append(F(d, '#4A0E3E') + f'<g clip-path="url(#{c})">' + F(box(-mw / 2 + 2, 118 - mh * .36, mw, 13, 2), '#FFF4E8') + F(ell(4, 118 + mh * .64, mw * .5, mh * .34), '#FF6F6F') + '</g>')
    h[f0:] = [G(''.join(h[f0:]), f'translate({tx:.1f} {ty:.1f})') if STEP >= 2 else '']
    o.append(G(''.join(h), f'translate({324 + 10 * s["hturn"]:.1f} {648 + b * .5 - 14 * k:.1f}) rotate({2 * k + 5 * s["hturn"] + b * .15:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    lid = rp([(60, 956), (458, 956), (486, 1222), (96, 1222)], 34)
    return (glow(272, 956, 260, '#22E3CF', .25) + facet(lid, grad('#C9C2FF', '#6A55C8', 0, 0, .8, 1), [(rp([(300, 930), (380, 930), (290, 1260), (210, 1260)], 2), '#FFFFFF', .22)])
            + (L('M94 962 H424', '#8FFFF0', 8) if STEP >= 4 else '') + F(rp([(272, 1050), (312, 1090), (272, 1130), (232, 1090)], 12), grad('#FFD15C', '#FF6A3D'))
            + F(box(78, 1212, 440, 28, 14), grad('#8F7BEA', '#4B35A8')))


def desk():
    o = []
    for x in (60, EDGE - 95):
        o.append(F(rp([(x, 1300), (x + 66, 1300), (x + 46, 1762), (x + 20, 1762)], 12), grad('#8C3FD0', '#2A0E66')))
        o.append(glow(x + 33, 1766, 90, '#22E3CF', .55))
    o.append(F(box(-60, DESK_Y, EDGE + 60, 80, 36), grad('#FF9A4A', '#B9306E')))
    o.append(F(box(-60, DESK_Y, EDGE + 56, 22, 11), '#FFC98A'))
    if STEP >= 4: o.append(F(box(-60, 1314, EDGE + 30, 34, 17), '#22E3CF', 'filter="url(#blur9)" opacity=".75"') + F(box(-60, 1326, EDGE + 30, 9, 4), '#9FFFF2'))
    return ''.join(o)


def cat_tail():
    d = 'M580 1200 C470 1232 392 1206 396 1128 C398 1092 420 1076 446 1072'
    return L(d, '#F2641F', 56) + L(d, '#FFA53D', 30, 'transform="translate(3 -9)"') + F(ell(448, 1072, 29), '#FFF0DA')


def cat(s):
    o = []
    # body: a tall rounded triangle on two half circles
    body = rp([(586, 958), (668, 958), (772, 1238), (492, 1238)], [52, 52, 104, 104])
    o.append(facet(body, grad('#FFB13D', '#F25A22', .2, 0, .7, 1), [(rp([(470, 950), (582, 950), (540, 1110), (572, 1260), (470, 1260)], 8), '#C22D4E', .55),
                                                                  (rp([(628, 988), (690, 1090), (628, 1210), (566, 1090)], 46), '#FFF0DA', 1)]))
    o.append(F(box(498, 1192, 100, 50, 25), '#F2641F'))
    o.append(F(box(598, 1100, 58, 140, 29), grad('#FFB13D', '#F2641F')) + F(box(590, 1200, 76, 42, 21), '#FFF0DA'))
    h = []
    for sd in (-1, 1):
        h.append(F(rp([(sd * 136, -20), (sd * 118, -172), (sd * 22, -92)], [20, 16, 20]), '#FF9A2E' if sd < 0 else '#F2641F'))
        h.append(F(rp([(sd * 108, -62), (sd * 102, -134), (sd * 58, -92)], [8, 10, 8]), '#FF5D8F'))
    head = rp([(-90, -108), (90, -108), (150, 20), (80, 106), (-80, 106), (-150, 20)], [70, 70, 34, 62, 62, 34])
    h.append(facet(head, grad('#FFC04A', '#F9702A', .15, 0, .6, 1), [(rp([(-200, -140), (-84, -140), (-116, 10), (-70, 140), (-200, 140)], 6), '#C22D4E', .42),
                                                                   (rp([(-22, -130), (22, -130), (0, -58)], 6), '#C22D4E', .75),
                                                                   (rp([(-66, -128), (-38, -128), (-40, -78)], 5), '#C22D4E', .75), (rp([(66, -128), (38, -128), (40, -78)], 5), '#C22D4E', .75)]))
    f0 = len(h)
    h.append(F(box(-76, 26, 152, 74, 37), '#FFF0DA'))
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 55
        if lid > .93:
            h.append(L(f'M{x-32} -4 Q{x} -32 {x+32} -4', '#2A0A4E', 13))
        else:
            d = box(x - 39, -44, 78, 64, 31); c = clip(d); cut = -44 + 64 * lid
            h.append(F(d, grad('#D6FF7A', '#4FE8B0')) + f'<g clip-path="url(#{c})">' + F(box(x - 26, -30, 22, 50, 11), '#2A0A4E') + F(ell(x - 20, -4, 5), '#FFFFFF')
                     + F(f'M{x-50} -60H{x+50}V{cut}H{x-50}Z', '#D9481F') + '</g>' + F(box(x - 43, cut - 6, 86, 13, 6), '#2A0A4E'))
    h.append(F(rp([(-18, 32), (18, 32), (0, 52)], 8), '#E0306A'))
    m = s['pleased']
    h.append(L(f'M0 52 v8 M0 60 q-16 {18+5*m:.0f} -{40+6*m:.0f} {0-14*m:.0f} M0 60 q16 {18+5*m:.0f} {40+6*m:.0f} {0-14*m:.0f}', '#2A0A4E', 10))
    for sd in (-1, 1):
        h.append(F(ell(sd * 100, 36, 23, 13), '#FF3D7A', f'opacity="{.65*s["pleased"]:.2f}"'))
        h.append(L(f'M{sd*92} 56 L{sd*180} 46 M{sd*90} 74 L{sd*170} 90', '#FFF0DA', 6, 'opacity=".9"'))
    if STEP >= 4: h.append(L('M100 -86 L142 6', '#FFE7A8', 9))
    h[f0:] = [G(''.join(h[f0:]), f'translate({14 * s["turn"]:.1f} 0)') if STEP >= 2 else '']
    o.append(G(''.join(h), f'translate({624 + 6 * s["turn"]:.1f} 884) rotate({5 * s["turn"]:.2f} 0 90)'))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx = 684 + CAT_DX
    mx, my = (sx + 6 + px) / 2, (1076 + py) / 2 + 30
    d = f'M{sx} 1076 Q{mx:.0f} {my:.0f} {px-6:.0f} {py:.0f}'
    return (L(d, '#8E1E5A', 66, 'opacity=".35" transform="translate(0 10)"') + L(d, '#FF8A2A', 58) + L(d, '#FFB84A', 24, 'transform="translate(0 -13)"')
            + F(box(px - 40, py - 33, 82, 66, 30), '#FFF0DA') + L(f'M{px+16:.0f} {py-12:.0f}h20M{px+16:.0f} {py+10:.0f}h20', '#F2641F', 7))


def cup(s):
    body = box(-70, -82, 140, 168, [14, 14, 56, 56])
    o = [L(box(42, -44, 78, 92, 36), '#0F8F9E', 25),
         facet(body, grad('#3CF0D8', '#0B8FA8', 0, 0, 1, .3), [('M-70 -90H-34V100H-70Z', '#0A5E86', .55), ('M24 -90H44V100H24Z', '#D5FFF6', .75)]),
         F(ell(0, -82, 70, 19), '#D5FFF6'), F(ell(0, -82, 56, 12), '#3B1230'), F(rp([(0, -18), (28, 12), (0, 42), (-28, 12)], 8), '#FFC24B')]
    return G(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    if s['spill'] is None: return ''
    o = [glow(1000, 1040, 150, '#FF8A3D', .45)]
    d = splash(s)
    fill = grad('#E8702A', '#4A1226', 0, 0, .4, 1)
    if d: o.append(facet(d, fill, [(f'M{s["cx"]-80:.0f} {s["cy"]-300:.0f}h90l-10 200Z', '#FFC24B', .4)]) + L(d, '#FFB45C', 5))
    for x, y, sz, a in drops(s):
        o.append(G(F(rp([(0, -sz * 2), (sz, sz * .3), (0, sz * 1.1), (-sz, sz * .3)], sz * .8), fill) + F(ell(-sz * .25, sz * .15, sz * .22), '#FFD15C'), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def marks(s, t):
    m = s['mark']
    if m < .05: return ''
    return G(''.join(F(rp(p, 6), '#8FFFF0') for p in ([(500, 566), (540, 522), (552, 540)], [(520, 620), (586, 596), (584, 618)], [(478, 512), (488, 448), (508, 458)])),
             f'translate(500 580) scale({m:.2f}) translate(-500 -580)')


def picture(t):
    DEFS.clear(); _n[0] = 0
    s = state(t)
    contact = ''.join(F(ell(x, DESK_Y + 8, w, 14), '#5A0E52', 'opacity=".55" filter="url(#blur9)"') for x, w in ((296, 250), (630 + CAT_DX, 172)))
    if t <= 2.22: contact += F(ell(s['cx'], DESK_Y + 8, 86, 13), '#5A0E52', 'opacity=".55" filter="url(#blur9)"')
    art = room(t) + person(s) + laptop() + desk() + contact + G(cat_tail() + cat(s), f'translate({CAT_DX} 0)') + paw(s) + cup(s) + coffee(s) + (marks(s, t) if STEP >= 2 else '')
    blurs = ''.join(f'<filter id="blur{n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{n}"/></filter>' for n in (3, 9, 22))
    vig = F('M0 0H1080V1920H0Z', grad('#0A0428', '#0A0428', 0, .72, 0, 1, ao=0, bo=.55))
    return (f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>{blurs}{"".join(DEFS)}</defs>{art}{vig if STEP >= 4 else ""}</svg>')


if __name__ == '__main__':
    if '--step' in sys.argv:          # 1 to 4: the picture as it stands after that making step
        i = sys.argv.index('--step'); STEP = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
    run(picture)
