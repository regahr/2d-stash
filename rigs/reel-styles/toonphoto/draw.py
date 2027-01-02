"""Flat outlined cartoon person and cat inside a soft, real-looking room made entirely by code.
python3 draw.py --t 2.3 --out still.png [--step 1..4]  |  python3 draw.py --all frames --from 0 --to 60"""
import math, random, sys
from story import state, drops, splash, run, keys, DESK_Y

STEP = 4
INK = '#1E1219'
SKIN, HAIR, BLUE, BLUE_D, TEE = '#F6BE92', '#2F1C22', '#3E72D8', '#2C55A8', '#FBF6EE'
CAT, CAT_D, CREAM = '#FA9B35', '#C8611A', '#FFF0D8'
TEAL, TEAL_D, BROWN = '#24C3B8', '#14918C', '#6B3519'


def F(d, fill, extra=''): return f'<path d="{d}" fill="{fill}" {extra}/>'
def L(d, c, w, extra=''): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def ell(cx, cy, rx, ry=None):
    ry = ry or rx
    return f'M{cx - rx:.1f} {cy:.1f}a{rx:.1f} {ry:.1f} 0 1 0 {2 * rx:.1f} 0a{rx:.1f} {ry:.1f} 0 1 0 {-2 * rx:.1f} 0Z'
def G(inner, tr='', extra=''): return f'<g transform="{tr}" {extra}>{inner}</g>'


def T(d, fill, w=10):
    """one cartoon shape: flat colour and a thick outline"""
    return F(d, '#fff' if STEP == 1 else fill, f'stroke="{INK}" stroke-width="{w}" stroke-linejoin="round"')
def Fc(d, fill, extra=''): return '' if STEP == 1 else F(d, fill, extra)


_n = [0]
DEFS = []
def lit(d, fill, w=10, dx=34, dy=-6, inner=''):
    """cartoon shape lit by the window on the right: shade on the left, warm edge on the right"""
    _n[0] += 1; i = f'c{_n[0]}'
    DEFS.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    o = T(d, fill, w) + f'<g clip-path="url(#{i})">{inner}'
    if STEP >= 4:
        o += F(f'M-300 -300H1500V2300H-300Z {d}', '#4A2350', f'fill-rule="evenodd" transform="translate({dx} {dy})" opacity=".34" filter="url(#b5)"')
        o += L(d, '#FFF3C8', 30, f'transform="translate(-13 7)" opacity=".85" filter="url(#b3)"')
    return o + '</g>' + L(d, INK, w)


# ---------- the "photo": a real-looking room, made of light and blur ----------
def backdrop():
    r = random.Random(5)
    o = '<rect width="1080" height="1920" fill="url(#wall)"/>'
    far = ''
    # window with a garden outside
    far += F('M640 130H1130V860H640Z', '#FFFDF4') + F('M668 160H1130V830H668Z', 'url(#outside)')
    for _ in range(90):
        x, y = r.uniform(680, 1110), r.uniform(520, 820)
        far += F(ell(x, y, r.uniform(18, 55)), r.choice(['#5F9A55', '#80B865', '#A6CF7C', '#3F7A4A', '#CDE59A']), f'opacity="{r.uniform(.6, .95):.2f}"')
    far += L('M860 150V840M660 470H1130', '#F3E7D2', 30) + F('M610 850H1140V892H610Z', '#EAD6BC') + F('M610 892H1140V920H610Z', '#8E6A58')
    # curtain
    far += F('M556 90C600 300 568 620 596 900H668C650 640 690 330 660 90Z', '#E9CDB0') + L('M590 110C622 330 596 620 622 890M632 110C654 320 630 640 646 890', '#C9A288', 16)
    # shelves with jars and books
    for y in (330, 575):
        x = 24
        while x < 500:
            w, h = r.uniform(30, 92), r.uniform(66, 168)
            c = r.choice(['#B4544A', '#3E6E78', '#D9A04E', '#6D5A86', '#EDE0CC', '#8A9B6E', '#4A3A40'])
            far += f'<rect x="{x:.0f}" y="{y - h:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{8 if w < 66 else w / 3:.0f}" fill="{c}"/>'
            far += f'<rect x="{x + w * .68:.0f}" y="{y - h + 10:.0f}" width="{w * .12:.0f}" height="{h - 20:.0f}" fill="#fff" opacity=".4"/>'
            x += w + r.uniform(4, 40)
        far += F(f'M0 {y}H540v26H0Z', '#8A5A40') + F(f'M0 {y + 26}H540v40H0Z', '#5E3F3A', 'opacity=".35"')
    # a chair back and a floor far below
    far += F('M-40 900H1120V1960H-40Z', 'url(#low)') + F('M-40 1660H1120V1960H-40Z', '#6E4A3A')
    for x in range(-40, 1100, 190): far += L(f'M{x} 1660L{x - 130} 1940', '#5A3A2E', 10)
    far += F(ell(905, 1700, 170, 46), '#3E2A28', 'opacity=".5"')
    o += G(far, extra='filter="url(#far)"')
    # hanging lamps and bokeh: points of light out of focus
    for x, y, rr, c in ((150, 96, 46, '#FFD89A'), (330, 60, 34, '#FFE9C0'), (475, 128, 40, '#FFC877'), (60, 196, 26, '#FFE9C0'), (232, 180, 22, '#FFF2D8'),
                        (404, 214, 28, '#FFD89A'), (530, 40, 20, '#FFF2D8'), (44, 720, 30, '#FFC877'), (150, 815, 18, '#FFE9C0'), (1000, 1020, 24, '#FFE9C0'), (940, 1100, 14, '#FFF2D8')):
        o += F(ell(x, y, rr * 1.9), c, 'opacity=".22" filter="url(#b14)"') + F(ell(x, y, rr), c, 'opacity=".82" filter="url(#b3)"')
    # a soft plant close behind the desk
    leaves = ''
    for a, ln in ((-70, 190), (-38, 250), (-8, 215), (26, 235), (58, 165)):
        ex, ey = 64 + ln * math.sin(math.radians(a)), 1070 - ln * math.cos(math.radians(a))
        leaves += F(f'M64 1070Q{(64 + ex) / 2 - 55:.0f} {(1070 + ey) / 2:.0f} {ex:.0f} {ey:.0f}Q{(64 + ex) / 2 + 55:.0f} {(1070 + ey) / 2 + 18:.0f} 64 1070Z', '#4E7D4C' if a % 4 else '#679A58')
    leaves += F('M8 1060H128L112 1190H24Z', '#B9654A')
    return o + G(leaves, extra='filter="url(#b7)"')


def desk(s, t):
    top = 'M-20 1196H858L882 1262H-20Z'
    o = ''
    for x, w in ((44, 40), (792, 40)): o += F(f'M{x} 1310h{w}l-4 440h-{w - 8}z', 'url(#leg)')
    o += F(top, 'url(#wood)') + F('M-20 1262H882V1316H-20Z', 'url(#edge)')
    if STEP >= 4:
        o += f'<g clip-path="url(#desk)"><rect x="-20" y="1190" width="920" height="130" filter="url(#grain)" opacity=".5" style="mix-blend-mode:multiply"/></g>'
        o += L('M-20 1263H880', '#FFE2B8', 5, 'opacity=".85"') + F('M560 1198H760L840 1260H640Z', '#FFF0CC', 'opacity=".4" filter="url(#b14)"')
        o += F('M-20 1316H882v60H-20Z', '#2A1420', 'opacity=".28" filter="url(#b14)"')
        # contact shadows, thrown to the left by the window
        o += F(ell(225, 1232, 250, 25), '#2A1020', 'opacity=".5" filter="url(#b7)"') + F(ell(546, 1234, 210, 27), '#2A1020', 'opacity=".55" filter="url(#b7)"')
        if t <= 2.22: o += F(ell(s['cx'] - 46, 1233, 100, 17), '#2A1020', 'opacity=".55" filter="url(#b7)"')
    return o


def laptop():
    lid = 'M70 986Q68 966 90 966L428 966Q450 966 452 986L474 1222L96 1228Z'
    if STEP < 3: return T(lid, '#C3C7D4') + T('M82 1220L494 1214L500 1236L90 1242Z', '#E2E4EC', 8)
    o = F(lid, 'url(#metal)') + F('M230 968H318L214 1226H132Z', '#fff', 'opacity=".2" filter="url(#b7)"') + F(ell(270, 1094, 30), '#F4F6FB', 'opacity=".85"')
    return o + L('M90 968H428', '#fff', 4) + F('M82 1220L494 1214L500 1236L90 1242Z', 'url(#metalb)')


# ---------- the cartoons ----------
def person(t, s):
    b, k = s['bob'], s['shock']; done = t > 3.3
    lean = keys(t, (2.25, 0), (2.55, 1), (2.95, 1), (3.45, .1))
    torso = f'M262 {846 + b:.0f}C190 {858 + b:.0f} 128 900 116 990L104 1240H540L530 990C518 900 462 {858 + b:.0f} 392 {846 + b:.0f}Z'
    o = T(f'M290 770H366V{872 + b:.0f}H290Z', SKIN) + lit(torso, BLUE, inner=Fc(f'M262 {840 + b:.0f}L328 {1000 + b:.0f}L394 {840 + b:.0f}Z', TEE) + ('' if STEP < 3 else L(f'M262 {848 + b:.0f}L328 {1000 + b:.0f}L394 {848 + b:.0f}M328 1000V1200M170 {990 + b:.0f}l-6 160', INK, 8)))
    head = 'M170 650C170 540 226 500 326 500C426 500 478 544 480 650C482 740 440 812 326 816C214 812 172 744 170 650Z'
    h = T(ell(168, 668, 32, 42), SKIN) + T(ell(482, 668, 32, 42), SKIN) + lit(head, SKIN, dx=30)
    # short curly hair: one lumpy shape
    curls = [(184, 624, 34), (192, 566, 46), (228, 520, 52), (282, 494, 56), (346, 488, 60), (408, 506, 54), (452, 546, 46), (470, 610, 34), (300, 534, 50), (374, 536, 52), (250, 556, 40), (420, 562, 36)]
    for x, y, r in curls: h += F(ell(x, y, r), '#fff' if STEP == 1 else HAIR, f'stroke="{INK}" stroke-width="20"')
    for x, y, r in curls: h += F(ell(x, y, r), '#fff' if STEP == 1 else HAIR)
    if STEP >= 3:
        for x, y, r in ((282, 494, 30), (346, 488, 34), (408, 506, 28)): h += L(f'M{x - r * .6} {y - r * .3}Q{x} {y - r} {x + r * .6} {y - r * .2}', '#7A4E58' if STEP < 4 else '#B77E66', 9)
    if STEP >= 3:
        gaze = max(0, min(1, s['lx'] / .95))
        fx, fy = -16 + 34 * gaze, 2 + 16 * s['hdown'] * (1 - .5 * done)
        eyes = ''
        for sd in (-1, 1):
            ex, ey = 326 + fx + sd * 68, 660 + fy
            r = 48 + 5 * k
            eyes += F(ell(ex, ey, r, r), '#FFFDF8') + F(ell(ex + s['lx'] * 20, ey + s['ly'] * 19, 19 - 4 * k), INK) + F(ell(ex + s['lx'] * 20 + 6, ey + s['ly'] * 19 - 7, 5.5), '#fff')
            if done: eyes += F(f'M{ex - r} {ey - r}H{ex + r}V{ey - 2}H{ex - r}Z', SKIN) + L(f'M{ex - r} {ey - 2}H{ex + r}', INK, 9)
            eyes += L(ell(ex, ey, r, r), INK, 11)
            up = 34 * k
            eyes += L(f'M{ex - 36} {ey - 66 - up:.0f}q36 {-18 if not done else 0} 72 0', INK, 15)
            eyes += F(ell(ex + sd * 24, ey + 66, 30, 17), '#F2736A', 'opacity=".55"')
        eyes += L(f'M{326 + fx - 20} {658 + fy}q20 -14 40 0', INK, 9) + L(f'M{326 + fx + 4} {690 + fy}q22 30 -10 34', INK, 9)
        mx, my = 326 + fx, 762 + fy
        if done: eyes += L(f'M{mx - 30} {my + 6}l58 -10', INK, 11)
        elif k > .2:
            eyes += F(ell(mx, my + 4, 17 + 10 * k, 8 + 26 * k), '#5C1726', f'stroke="{INK}" stroke-width="9"')
            if k > .6: eyes += F(ell(mx, my + 8 + 16 * k, 16, 9), '#F06A6E')
        else: eyes += L(f'M{mx - 26} {my}q26 10 52 0', INK, 11)
        h += eyes
    o += G(h, f'translate({36 * lean:.1f} {b * .6 + 24 * lean - 16 * k * (1 - lean):.1f}) rotate({9 * lean + 2 * s["hturn"]:.1f} 326 800)')
    return o


def cat(t, s):
    tu, lid, m = s['turn'], s['lid'], s['pleased']
    x = 594
    sw = math.sin(t * math.pi * 1.5)
    d = f'M{x - 96} 1190C{x - 214} 1230 {x - 250} 1096 {x - 172 + 20 * sw:.0f} {1040 - 14 * sw:.0f}'
    o = L(d, INK, 76) + L(d, '#fff' if STEP == 1 else CAT, 56)
    body = f'M{x - 140} 1180C{x - 152} 1054 {x - 90} 976 {x} 976C{x + 92} 976 {x + 152} 1056 {x + 140} 1180C{x + 138} 1226 {x + 104} 1238 {x} 1238C{x - 104} 1238 {x - 138} 1226 {x - 140} 1180Z'
    o += lit(body, CAT, dx=40, inner=Fc(ell(x, 1156, 76, 100), CREAM) + ('' if STEP < 3 else L(f'M{x - 146} 1094q46 6 64 30M{x - 146} 1150q40 0 62 20M{x + 146} 1094q-46 6 -64 30M{x + 146} 1150q-40 0 -62 20', CAT_D, 19)))
    reach = s['px'] > 678
    for sd in (-1, 1):
        if sd == 1 and reach: continue
        o += T(ell(x + sd * 46, 1220, 40, 24), CREAM) + L(f'M{x + sd * 46 - 12} 1228v14M{x + sd * 46 + 12} 1228v14', INK, 6)
    h = ''
    for sd in (-1, 1):
        ear = f'M{sd * 136} -26Q{sd * 148} -126 {sd * 112} -134Q{sd * 72} -122 {sd * 40} -90Z'
        h += lit(ear, CAT, dx=14) + Fc(f'M{sd * 116} -56Q{sd * 124} -100 {sd * 108} -108Q{sd * 88} -100 {sd * 70} -82Z', '#F27680')
    head = 'M-130 -30C-112 -90 -60 -108 0 -108C60 -108 112 -90 130 -30C160 30 156 66 110 84C80 100 40 104 0 104C-40 104 -80 100 -110 84C-156 66 -160 30 -130 -30Z'
    h += lit(head, CAT, dx=30, inner='' if STEP < 3 else L('M0 -112v38M-38 -106l10 34M38 -106l-10 34M-160 26l42 8M160 26l-42 8', CAT_D, 17))
    if STEP >= 3:
        fx = 24 * tu
        h += F(ell(fx - 30, 52, 42, 32), CREAM) + F(ell(fx + 30, 52, 42, 32), CREAM)
        for sd in (-1, 1):
            ex, ey = fx + sd * 60, -16
            if lid > .9: h += L(f'M{ex - 36} {ey + 12}Q{ex} {ey - 36} {ex + 36} {ey + 12}', INK, 15)
            else:
                _n[0] += 1; c = f'c{_n[0]}'; DEFS.append(f'<clipPath id="{c}"><path d="{ell(ex, ey, 40, 42)}"/></clipPath>')
                cut = ey - 44 + 86 * min(.76, lid)
                h += F(ell(ex, ey, 40, 42), '#F7F27C') + f'<g clip-path="url(#{c})">' + F(ell(ex + 15 * tu, ey + 4, 18, 32), INK) + F(ell(ex + 15 * tu + 7, ey - 8, 7), '#fff')
                h += F(f'M{ex - 46} {ey - 48}H{ex + 46}V{cut:.0f}H{ex - 46}Z', '#E57F24') + '</g>' + L(ell(ex, ey, 40, 42), INK, 9) + L(f'M{ex - 42} {cut:.0f}H{ex + 42}', INK, 12)
            if m > .5: h += F(ell(fx + sd * 96, 36, 26, 15), '#F4545C', 'opacity=".7"')
        h += T(f'M{fx - 16} 30h32l-16 17Z', '#D23C52', 6)
        h += L(f'M{fx} 49q-18 {22 + 8 * m:.0f} -{40 + 10 * m:.0f} {4 - 16 * m:.0f}M{fx} 49q18 {22 + 8 * m:.0f} {40 + 10 * m:.0f} {4 - 16 * m:.0f}', INK, 9)
        h += L(''.join(f'M{sd * 98 + fx * .5} 48l{sd * 92} -12M{sd * 96 + fx * .5} 66l{sd * 86} 12' for sd in (-1, 1)), INK, 5)
    o += G(h, f'translate({x + 10 * tu:.1f} {912 - (8 if t > 3.2 else 0)}) rotate({7 * tu:.1f})')
    if reach:
        px, py = s['px'], s['py'] + 6
        d = f'M{x + 56} 1104Q{(x + 56 + px) / 2:.0f} {max(1128, py + 52):.0f} {px - 8:.0f} {py:.0f}'
        o += L(d, INK, 80) + L(d, '#fff' if STEP == 1 else CAT, 60)
        if STEP >= 4: o += L(d, '#7A3A40', 20, 'transform="translate(0 18)" opacity=".35"')
        o += T(ell(px, py, 43, 36), CREAM) + L(f'M{px + 14:.0f} {py - 12:.0f}l24 1M{px + 14:.0f} {py + 10:.0f}l24 1', INK, 7)
    return o


def cup(s):
    g = L('M62 -44C142 -56 142 58 52 46', INK, 46) + L('M62 -44C142 -56 142 58 52 46', '#fff' if STEP == 1 else TEAL, 26)
    g += lit('M-72 -80H72L64 62Q62 84 36 84H-36Q-62 84 -64 62Z', TEAL, dx=36, inner=Fc('M-80 -14H80V16H-80Z', CREAM))
    g += T(ell(0, -80, 72, 21), CREAM, 9) + Fc(ell(0, -80, 56, 12), BROWN)
    return G(g, f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    if s['spill'] is None: return ''
    o = ''
    d = splash(s)
    if d: o += T(d, BROWN, 9) + (L(d, '#D08A4E', 8, 'transform="translate(-6 8)" opacity=".7"') if STEP >= 4 else '')
    for x, y, sz, a in drops(s):
        o += G(T(f'M0 {-sz * 1.6}C{sz * .6} {-sz * .6} {sz} {-sz * .1} {sz} {sz * .3}A{sz} {sz} 0 0 1 {-sz} {sz * .3}C{-sz} {-sz * .1} {-sz * .6} {-sz * .6} 0 {-sz * 1.6}Z', BROWN, 7)
               + Fc(ell(sz * .35, sz * .25, sz * .22, sz * .34), '#F3C48C'), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})')
    return o


def marks(s):
    if s['mark'] < .2: return ''
    d = 'M522 560l34 -30M540 624l48 -10M486 512l14 -44'
    return L(d, INK, 26) + L(d, '#FFF6DC', 11)


def picture(t):
    DEFS.clear(); _n[0] = 0
    s = state(t)
    toons = person(t, s) + laptop() + cat(t, s) + cup(s) + coffee(s) + marks(s)
    if STEP < 3:
        table = T('M-20 1196H858L882 1262V1316H-20Z', '#D29A62') + L('M-20 1262H882', INK, 8) + ''.join(T(f'M{x} 1316h40l-4 434h-32z', '#A96E45') for x in (44, 792))
        art = '<rect width="1080" height="1920" fill="#fff"/>' + table + toons
    else:
        under = person(t, s)
        art = backdrop() + under + desk(s, t) + laptop() + cat(t, s) + cup(s) + coffee(s) + marks(s)
        if STEP >= 4:
            art += F('M1080 120L1080 760L120 1500L-60 1200Z', '#FFE7B0', 'opacity=".13" filter="url(#b30)" style="mix-blend-mode:screen"')
            art += '<rect x="-100" y="-100" width="1280" height="2120" fill="url(#vig)"/><rect width="1080" height="1920" filter="url(#speck)" opacity=".16" style="mix-blend-mode:soft-light"/>'
    lg = lambda i, st, x2=0, y2=1: f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in st) + '</linearGradient>'
    blur = ''.join(f'<filter id="b{v}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{v}"/></filter>' for v in (3, 5, 7, 14, 30))
    defs = (blur + '<filter id="far" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1280" height="2120"><feGaussianBlur stdDeviation="13"/></filter>'
            + lg('wall', ((0, '#8A5F5C'), (.45, '#D9A98A'), (1, '#8E6660')), 1, .3) + lg('outside', ((0, '#BFE6FF'), (.55, '#F4FBFF'), (1, '#CFE6A8')))
            + lg('low', ((0, '#A9786A'), (.45, '#6E4A4C'), (1, '#4C3238'))) + lg('wood', ((0, '#8A5436'), (.5, '#C4844E'), (1, '#E8AE6E')), 1, 0) + lg('edge', ((0, '#B4743F'), (.12, '#9A5C34'), (1, '#57301F')))
            + lg('leg', ((0, '#3E2418'), (1, '#8A5634')), 1, 0) + lg('metal', ((0, '#70778C'), (.55, '#B4BACB'), (1, '#E6E9F1')), 1, .1) + lg('metalb', ((0, '#E9ECF4'), (1, '#8A90A4')))
            + '<clipPath id="desk"><path d="M-20 1196H858L882 1262V1316H-20Z"/></clipPath>'
            + '<filter id="grain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".006 .14" numOctaves="3" seed="8"/><feColorMatrix values="0 0 0 0 .45  0 0 0 0 .24  0 0 0 0 .12  2.4 0 0 0 -.8"/></filter>'
            + '<filter id="speck" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".6" numOctaves="3" seed="3"/><feColorMatrix type="saturate" values="0"/></filter>'
            + '<radialGradient id="vig" cx=".55" cy=".45" r=".7"><stop offset=".55" stop-color="#1A0A10" stop-opacity="0"/><stop offset="1" stop-color="#1A0A10" stop-opacity=".55"/></radialGradient>')
    return f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg"><defs>{defs}{"".join(DEFS)}</defs>{art}</svg>'


if __name__ == '__main__':
    if '--step' in sys.argv:
        i = sys.argv.index('--step'); STEP = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
    run(picture)
