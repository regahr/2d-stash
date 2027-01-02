"""The joke as a moving diagram: thin lines, a gauge, a box and a dot cat on a dark ground.
python3 draw.py --t 2.3 --out still.png [--step 1..4]  |  python3 draw.py --all frames --from 0 --to 60"""
import math, sys
from story import state, drops, splash, run, keys, cup_at, DESK_Y, EDGE

BG, INK, DIM, FAINT = '#0D1117', '#EDF1F7', '#7B8794', '#232B36'
CAT, BOX, YOU, BROWN, RED = '#FF9D3C', '#3FD6C6', '#6EA8FF', '#C98658', '#FF6B6B'
FLOOR = 1640
STEP = 4
CATX, CATY, R = 590, 1140, 96
YX, YY = 324, 690


def L(d, c=INK, w=6, extra=''): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def C(x, y, r, fill='none', c=None, w=6, extra=''): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{c or "none"}" stroke-width="{w}" {extra}/>'
def T(x, y, s, c=INK, size=52, weight=500, anchor='middle', extra=''):
    if STEP < 4: return ''
    return f'<text x="{x}" y="{y}" fill="{c}" font-family="-apple-system, Helvetica Neue, Helvetica" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="1" {extra}>{s}</text>'


def gauge(t, s):
    cx, cy, r = 324, 470, 180
    def P(a, rr): return cx + rr * math.cos(math.radians(a)), cy - rr * math.sin(math.radians(a))
    def arc(a0, a1, rr, c, w):
        x0, y0 = P(a0, rr); x1, y1 = P(a1, rr)
        return L(f'M{x0:.0f} {y0:.0f}A{rr} {rr} 0 0 1 {x1:.0f} {y1:.0f}', c, w)
    now = 'work' if t < 2.22 else 'coffee' if t < 3.2 else 'cat'
    a = keys(t, (0, 150), (2.16, 150), (2.3, 26), (2.38, 34), (2.46, 30), (3.0, 30), (3.45, 90)) + (2.5 * math.sin(t * 19) if t < 2.1 else 0)
    o = arc(172, 8, r, DIM, 5)
    for k in range(9): o += L('M%.0f %.0fL%.0f %.0f' % (*P(172 - k * 20.5, r - 18), *P(172 - k * 20.5, r)), DIM, 4)
    for name, ang, col in (('work', 150, YOU), ('cat', 90, CAT), ('coffee', 30, BOX)):
        o += arc(ang + 17, ang - 17, r + 20, col if now == name else FAINT, 16)
        x, y = P(ang, r + 80)
        x += {'work': -4, 'cat': 0, 'coffee': 40}[name]; y -= {'work': 30, 'cat': 0, 'coffee': 30}[name]
        o += T(f'{x:.0f}', f'{y + 8:.0f}', name, col if now == name else DIM, 46, 700 if now == name else 400)
    x, y = P(a, r - 34)
    o += L(f'M{cx} {cy}L{x:.0f} {y:.0f}', INK, 12) + C(cx, cy, 20, INK)
    return o + T(cx, cy + 72, 'attention', DIM, 42)


def eyes_at(t):
    """what the person looks at"""
    lap, cup_, floor, cat = (250, 1050), (900, 1180), (880, FLOOR - 40), (CATX, CATY - 40)
    pts = ((0, lap), (2.16, lap), (2.29, cup_), (2.5, floor), (2.95, floor), (3.45, cat))
    return keys(t, *[(a, p[0]) for a, p in pts]), keys(t, *[(a, p[1]) for a, p in pts])


def you(t, s):
    k = s['shock']; o = ''
    tx, ty = eyes_at(t)
    dx, dy = tx - YX, ty - YY; n = math.hypot(dx, dy); ux, uy = dx / n, dy / n
    if STEP >= 3:                                                       # the sight line
        stop = n - (130 if t > 3.3 else 90)
        x0, y0, x1, y1 = YX + ux * 112, YY + uy * 112, YX + ux * stop, YY + uy * stop
        col = INK if t < 3.3 else CAT
        o += L(f'M{x0:.0f} {y0:.0f}L{x1:.0f} {y1:.0f}', col, 4, f'stroke-dasharray="3 18" stroke-dashoffset="{-t * 90:.0f}" opacity=".75"')
        o += L(f'M{x1 - ux * 26 - uy * 16:.0f} {y1 - uy * 26 + ux * 16:.0f}L{x1:.0f} {y1:.0f}L{x1 - ux * 26 + uy * 16:.0f} {y1 - uy * 26 - ux * 16:.0f}', col, 5)
    o += C(YX, YY, 96 + 10 * k, BG, YOU, 8)
    ex, ey = YX + 20 * ux, YY - 10 + 18 * uy
    done = t > 3.35
    for sd in (-1, 1):
        x = ex + sd * 34
        o += C(x, ey, 22 + 6 * k, BG, INK, 5) + C(x + ux * 9, ey + uy * 9, 10, INK)
        if done: o += f'<path d="M{x - 27:.0f} {ey - 27:.0f}h54v24h-54z" fill="{BG}"/>' + L(f'M{x - 28:.0f} {ey - 3:.0f}h56', INK, 7)
    if k > .2 and not done: o += C(ex, ey + 52 + 4 * k, 6 + 15 * k, 'none', INK, 6)
    else: o += L(f'M{ex - 18:.0f} {ey + 52:.0f}h36', INK, 6)
    if s['mark'] > .2:
        o += L(f'M{YX + 98} {YY - 76}l34 -34M{YX + 122} {YY - 36}l46 -12M{YX + 72} {YY - 102}l12 -28', INK, 8)
    return o + T(YX - 130, YY + 14, 'you', YOU, 46, 700, 'end')


def table(t, s):
    o = L(f'M40 {DESK_Y}H{EDGE}', INK, 7) + L(f'M120 {DESK_Y}V{FLOOR}', DIM, 4)
    o += L(f'M40 {FLOOR}H1040', DIM, 5) + ''.join(L(f'M{x} {FLOOR + 8}l-26 30', FAINT, 5) for x in range(90, 1060, 62))
    o += C(EDGE, DESK_Y, 13, INK)
    # the work: a laptop in a few lines
    typing = t < 2.05
    o += L(f'M170 {DESK_Y - 8}L140 1070H330L360 {DESK_Y - 8}Z', YOU, 6)
    for i in range(3):
        w = [96, 132, 70][i] * (min(1, (t * 1.7 + i * .25) % 1.15) if typing else .6)
        o += L(f'M{178 + i * 7} {1108 + i * 36}h{w:.0f}', YOU if typing else DIM, 9)
    return o + T(EDGE - 150, DESK_Y + 64, 'edge', DIM, 40) + L(f'M{EDGE - 90} {DESK_Y + 50}Q{EDGE - 30} {DESK_Y + 54} {EDGE - 8} {DESK_Y + 22}', DIM, 4)


def box(x, y, r, ghost=False, label=True):
    if ghost: return f'<rect x="-58" y="-75" width="116" height="150" rx="14" fill="none" stroke="{BOX}" stroke-width="4" stroke-dasharray="10 14" opacity=".45" transform="translate({x:.0f} {y:.0f}) rotate({r:.0f})"/>'
    o = f'<rect x="-58" y="-75" width="116" height="150" rx="14" fill="#123A3A" stroke="{BOX}" stroke-width="8"/>'
    o += L('M-30 -44h60', BROWN, 12)
    if label: o += T(0, 24, 'coffee', INK, 33, 700)
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({r:.1f})">{o}</g>'


def land_u():
    u = 0
    while cup_at(2.2 + u)[1] < FLOOR - 58: u += .005
    return u


def coffee_box(t, s):
    o = ''
    u = s['spill']
    landed = t - 2.2 >= land_u()
    if STEP >= 3:
        if t > .95: o += box(785, DESK_Y - 76, 0, True)
        if t > 2.2:
            pts = [cup_at(2.2 + min(t - 2.2, land_u()) * i / 24) for i in range(25)]
            o += L('M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y, _ in pts), BOX, 4, 'stroke-dasharray="3 16" opacity=".8"')
    if landed:
        k = min(1, (t - 2.2 - land_u()) / .25)
        x = cup_at(2.2 + land_u())[0]
        o += box(x + 6, FLOOR - 62, 90 + 8 * (1 - k))
        o += f'<ellipse cx="{x:.0f}" cy="{FLOOR}" rx="{70 + 75 * k:.0f}" ry="{8 + 8 * k:.0f}" fill="{BROWN}" opacity=".9"/>'
        for i, ang in enumerate((200, 225, 250, 290, 315, 340)):
            d = 70 + 80 * k + (i % 2) * 25
            o += C(x + d * math.cos(math.radians(ang)), FLOOR - abs(d * math.sin(math.radians(ang))) * (1 - .6 * k) - 6, 12 - 4 * k + (i % 3) * 3, BROWN)
    else:
        o += box(s['cx'], s['cy'], s['cr'])
    if u is not None and u < .5:
        for x, y, sz, a in drops(s):
            if y < FLOOR: o += C(min(x, 1045), y, sz * .85, BROWN)
    return o


def cat(t, s):
    o = ''
    tu, m, lid = s['turn'], s['pleased'], s['lid']
    cy = CATY - (6 * min(1, max(0, (t - 3.2) / .2)))
    o += L(f'M{CATX - 70} {DESK_Y - 30}C{CATX - 170} {DESK_Y - 8} {CATX - 150} {cy - 110 - 16 * math.sin(t * math.pi)} {CATX - 118} {cy - 80 - 16 * math.sin(t * math.pi)}', CAT, 16)
    if s['px'] > 678:                                                    # the pushing paw
        px, py = s['px'], s['py'] + 10
        o += L(f'M{CATX + 60} {cy + 30}Q{(CATX + 60 + px) / 2:.0f} {py + 50:.0f} {px:.0f} {py:.0f}', CAT, 18) + C(px, py, 22, CAT)
    for sd in (-1, 1):
        o += f'<path d="M{CATX + sd * 88} {cy - 34}L{CATX + sd * 84} {cy - 140}L{CATX + sd * 22} {cy - 90}Z" fill="{CAT}" stroke="{CAT}" stroke-width="10" stroke-linejoin="round"/>'
    o += C(CATX, cy, R, CAT)
    fx = 30 * tu
    for sd in (-1, 1):
        x, y = CATX + fx + sd * 36, cy - 18
        if lid > .9:
            o += L(f'M{x - 24:.0f} {y + 6:.0f}Q{x:.0f} {y - 30:.0f} {x + 24:.0f} {y + 6:.0f}', BG, 11)
        else:
            o += C(x, y, 25, '#FFF6D8') + C(x + 11 * tu, y + 4, 12, BG)
            cut = y - 27 + 52 * min(.8, lid)
            o += f'<path d="M{x - 30:.0f} {y - 30:.0f}H{x + 30:.0f}V{cut:.0f}H{x - 30:.0f}Z" fill="{CAT}"/>' + L(f'M{x - 27:.0f} {cut:.0f}h54', BG, 7)
    nx = CATX + fx
    o += L(f'M{nx:.0f} {cy + 24}q-14 {16 + 8 * m:.0f} -{30 + 8 * m:.0f} {2 - 10 * m:.0f}M{nx:.0f} {cy + 24}q14 {16 + 8 * m:.0f} {30 + 8 * m:.0f} {2 - 10 * m:.0f}', BG, 8)
    for sd in (-1, 1): o += L(f'M{CATX + sd * 80 + fx * .5:.0f} {cy + 22}l{sd * 62} -10M{CATX + sd * 80 + fx * .5:.0f} {cy + 40}l{sd * 58} 8', INK, 4)
    o += T(CATX, cy - 162, 'cat', CAT, 50, 700)
    return o


def numbers(t, s):
    if STEP < 4: return ''
    pushes = 0 if t < .95 else 1 if t < 1.75 else 2
    have = t < 2.3
    pop = 1 + .35 * max(0, 1 - abs(t - 2.38) / .14)
    o = T(832, 360, 'coffees', DIM, 44) + f'<g transform="translate(832 500) scale({pop:.2f})">' + T(0, 0, '1' if have else '0', INK if have else RED, 150, 800) + '</g>'
    o += T(832, 660, 'pushes', DIM, 44)
    for i in range(2): o += C(806 + i * 52, 712, 18, CAT if i < pushes else 'none', CAT, 5)
    if t > 2.75:                                                          # how pleased the cat is
        k = keys(t, (2.75, .1), (3.45, 1))
        o += T(590, 1372, 'pleased', CAT, 46, 700) + f'<rect x="420" y="1400" width="340" height="38" rx="19" fill="none" stroke="{CAT}" stroke-width="5"/>'
        o += f'<rect x="429" y="1409" width="{322 * k:.0f}" height="20" rx="10" fill="{CAT}"/>'
        o += T(590, 1512, f'{int(100 * k)}%', INK, 56, 800)
    return o


def picture(t):
    s = state(t)
    bg = f'<rect width="1080" height="1920" fill="{BG}"/><defs><pattern id="g" width="54" height="54" patternUnits="userSpaceOnUse"><circle cx="27" cy="27" r="2.6" fill="{FAINT}"/></pattern></defs><rect width="1080" height="1920" fill="url(#g)"/>'
    if STEP == 1:            # only the places: who and what, and one line
        art = (L(f'M40 {DESK_Y}H{EDGE}', INK, 9) + C(YX, YY, 80, YOU) + C(CATX, CATY, 80, CAT) + C(s['cx'], s['cy'], 60, BOX) + C(EDGE, DESK_Y, 16, INK))
    else:
        art = table(t, s) + you(t, s) + cat(t, s) + coffee_box(t, s) + (gauge(t, s) if STEP >= 4 else '') + numbers(t, s)
    if STEP == 2: art = f'<g style="filter: grayscale(1) brightness(.75)">{art}</g>'
    return f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg">{bg}{art}</svg>'


if __name__ == '__main__':
    if '--step' in sys.argv:
        i = sys.argv.index('--step'); STEP = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
    run(picture)
