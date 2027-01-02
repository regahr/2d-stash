"""A small glowing figure with a red scarf at a little desk on layered night hills; layers move at different depths.
python3 draw.py --t 2.3 --out still.png [--step 1..4]  |  python3 draw.py --all frames --from 0 --to 60"""
import math, random, sys
from story import state, drops, splash, run, keys, DESK_Y, EDGE

STEP = 4
INK = '#1A1028'
CATX = 594


def F(d, fill, extra=''): return f'<path d="{d}" fill="{fill}" {extra}/>'
def L(d, c, w, extra=''): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def E(cx, cy, rx, ry=None, fill='#fff', extra=''): return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry or rx:.1f}" fill="{fill}" {extra}/>'
def G(inner, tr='', extra=''): return f'<g transform="{tr}" {extra}>{inner}</g>'


def halo(inner, colour, size=26, strength=.9):
    """the glow around a figure: its own shape, blurred, in one colour, behind it"""
    if STEP < 3: return inner
    n = 'w' if colour == '#FFF3E0' else 'o' if colour == '#FFA23C' else 't'
    return f'<g filter="url(#glow{n})" opacity="{strength}">{inner}</g>{inner}'


def hill(t, depth, base, amp, ph, colour, rim=None, drop=0):
    off = depth * 46 * math.sin((t / 4) * math.pi - math.pi / 2)
    pts = []
    for x in range(-120, 1221, 30):
        xx = x + ph
        y = base - amp * (math.sin(xx / 210) * .6 + math.sin(xx / 97 + 1.7) * .25 + math.sin(xx / 431) * .5)
        if drop: y += drop / (1 + math.exp(-(x - 830) / 50))                  # the dark drop below the desk edge
        pts.append((x + off, y))
    d = 'M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in pts)
    o = F(d + 'L1300 2000L-200 2000Z', colour)
    if rim and STEP >= 3: o += L(d, rim, 5, 'opacity=".8"')
    return o


def sky(t):
    o = '<rect width="1080" height="1920" fill="url(#sky)"/>'
    r = random.Random(4)
    for i in range(90):
        x, y = r.uniform(0, 1080), r.uniform(0, 1000)
        o += E(x, y, r.uniform(1.2, 3.4), fill='#FFF3E0', extra=f'opacity="{.25 + .5 * r.random() * (.7 + .3 * math.sin(t * math.pi + i)):.2f}"')
    mx = 830 - 8 * t
    if STEP >= 3: o += E(mx, 390, 210, fill='url(#moonglow)')
    o += E(mx, 390, 100, fill='#FFE9C2') + E(mx - 30, 365, 20, fill='#F2CF9A') + E(mx + 34, 418, 27, fill='#F2CF9A') + E(mx + 20, 348, 11, fill='#F2CF9A')
    return o


def land(t):
    return (hill(t, .25, 1000, 110, 40, '#4C3672', '#A983CC') + hill(t, .45, 1150, 90, 620, '#372861', '#9266B2')
            + hill(t, .7, 1300, 80, 230, '#271C49', '#D58A94'))


def ground(t):
    return (hill(t, 1.0, 1520, 46, 900, '#19122F', '#E8946A', drop=240) + hill(t, 1.5, 1800, 60, 310, '#0E0A1D', '#6A4A80', drop=60))


def desk():
    o = ''
    for x, h in ((90, 320), (790, 450)): o += F(f'M{x} 1262h34l{6 if x > 400 else -4} {h}h-36z', '#4A2C40')
    o += F(f'M20 {DESK_Y}H{EDGE}l-6 40H26Z', '#6B3F4A') + F(f'M26 {DESK_Y + 34}H{EDGE - 6}v12H28z', '#3A2234')
    return o + L(f'M24 {DESK_Y + 3}H{EDGE - 2}', '#FFC98A', 7)


def scarf(t, x, y, k):
    w = math.sin(t * math.pi * 3)
    tail = f'M{x - 56} {y}C{x - 130} {y - 14 + 22 * w - 40 * k} {x - 190} {y + 40 - 18 * w - 60 * k} {x - 250} {y + 6 + 26 * w - 110 * k}C{x - 214} {y + 52 + 18 * w - 80 * k} {x - 214} {y + 66 - 70 * k} {x - 232} {y + 92 + 10 * w - 90 * k}C{x - 170} {y + 74} {x - 120} {y + 40} {x - 50} {y + 44}Z'
    band = f'M{x - 80} {y - 14}Q{x} {y + 28} {x + 80} {y - 14}Q{x + 96} {y + 24} {x + 78} {y + 40}Q{x} {y + 82} {x - 78} {y + 40}Q{x - 96} {y + 14} {x - 80} {y - 14}Z'
    return F(tail, '#E5383B') + F(band, '#F04A45') + (L(f'M{x - 70} {y + 26}Q{x} {y + 66} {x + 70} {y + 26}', '#B7202E', 9) if STEP >= 3 else '')


def person(t, s):
    k = s['shock']; done = t > 3.3
    lean = keys(t, (2.25, 0), (2.55, 1), (2.95, 1), (3.45, .1))
    gaze = max(0, min(1, s['lx'] / .95))
    x, y = 324 + 46 * lean, 660 + 30 * lean + s['bob'] * .7 - 20 * k * (1 - lean)
    body = f'M{x - 70} {y + 130}C{x - 150} {y + 180} {240 - 80} 1000 {222} 1240H{470}C{470} 1000 {x + 150} {y + 180} {x + 70} {y + 130}Z'
    white = F(body, '#F4F1FF')
    o = halo(white, '#FFF3E0', 26, .75)
    if STEP >= 3: o += F(f'M{x + 60} {y + 150}C{x + 140} {y + 200} 470 1000 470 1240H400C420 1040 {x + 110} {y + 240} {x + 60} {y + 150}Z', '#C9C4EC')
    head = E(0, 0, 132, 124, '#FAF8FF')
    h = halo(head, '#FFF3E0', 26, .8)
    if STEP >= 3: h += F('M70 -105C122 -68 142 0 120 56C96 100 46 122 -6 124C74 82 112 0 70 -105Z', '#D5D0F2')
    h += F('M-112 -64C-112 -134 -44 -162 10 -142C24 -176 64 -174 72 -168C56 -156 52 -142 56 -132C100 -118 122 -88 118 -50C96 -78 76 -82 58 -80C44 -98 22 -96 8 -80C-10 -100 -40 -100 -52 -80C-74 -92 -96 -84 -112 -64Z', INK)
    if STEP >= 2:
        fx, fy = -22 + 50 * gaze, 4 + 22 * s['hdown'] * (1 - .55 * done)
        for sd in (-1, 1):
            ex, ey = fx + sd * 46, fy
            if k > .3 and not done:
                h += E(ex, ey, 27 + 5 * k, 30 + 8 * k, '#fff', f'stroke="{INK}" stroke-width="8"') + E(ex + s['lx'] * 10, ey + min(1, s['ly']) * 12, 12, 13, INK)
            else:
                h += E(ex + s['lx'] * 5, ey + s['ly'] * 5, 17, 25, INK) + E(ex + s['lx'] * 5 + 6, ey + s['ly'] * 5 - 9, 5.5)
                if done: h += F(f'M{ex - 32} {ey - 34}H{ex + 32}V{ey}H{ex - 32}Z', '#FAF8FF') + L(f'M{ex - 30} {ey}H{ex + 30}', INK, 11)
            h += E(ex + sd * 28, ey + 46, 22, 12, '#FF8E86', 'opacity=".55"')
        if not done:
            up = 34 * k
            h += L(f'M{fx - 68} {fy - 46 - up}q22 -14 44 -4M{fx + 68} {fy - 46 - up}q-22 -14 -44 -4', INK, 10)
        if done: h += L(f'M{fx - 26} {fy + 66}l50 -8', INK, 10)
        elif k > .2: h += E(fx + 4, fy + 62, 12 + 9 * k, 6 + 24 * k, '#5A1830') + (E(fx + 4, fy + 68 + 12 * k, 11, 8, '#F06A72') if k > .6 else '')
        else: h += L(f'M{fx - 20} {fy + 58}q20 8 40 0', INK, 9)
    o += G(h, f'translate({x:.1f} {y:.1f}) rotate({14 * lean + 3 * s["hturn"]:.1f})')
    o += scarf(t, x - 14 * lean, y + 112, k)
    return o


def laptop(t):
    lid = 'M92 988Q88 964 114 964L424 964Q448 964 450 988L468 1222L112 1230Z'
    o = ''
    if STEP >= 3: o += E(280, 970, 210, 90, 'url(#screen)')
    o += F(lid, '#57508C') + F('M92 988Q88 964 114 964L160 964L188 1228L112 1230Z', '#443C74') + F('M84 1218H500l6 22H90Z', '#8A83C4')
    if STEP >= 3: o += L('M112 966H424', '#BFE4FF', 7)
    return o + E(276, 1094, 24, fill='#FFE9C2')


def cat(t, s):
    tu, lid, m = s['turn'], s['lid'], s['pleased']
    x = CATX
    flick = math.sin(t * math.pi * 1.5)
    tail = L(f'M{x - 74} 1208C{x - 210} 1226 {x - 230} 1100 {x - 165 + 22 * flick:.0f} {1056 - 14 * flick:.0f}', '#FFA23C', 46)
    body = F(f'M{x - 108} 1238C{x - 122} 1110 {x - 66} 990 {x} 984C{x + 72} 990 {x + 124} 1112 {x + 108} 1238Z', '#FFA23C')
    o = halo(tail + body, '#FFA23C', 26, .85)
    if STEP >= 3:
        o += E(x, 1150, 54, 84, '#FFE8C2') + L(f'M{x - 104} 1150l40 12M{x - 108} 1190l40 8M{x + 104} 1150l-40 12M{x + 108} 1190l-40 8', '#D9661F', 15)
    reach = s['px'] > 678
    o += L(f'M{x - 30} 1130L{x - 34} 1216', '#F7962F', 44) + E(x - 36, 1224, 30, 19, '#FFE8C2')
    if not reach: o += L(f'M{x + 34} 1130L{x + 38} 1216', '#F7962F', 44) + E(x + 40, 1224, 30, 19, '#FFE8C2')
    h = ''
    for sd in (-1, 1):
        h += F(f'M{sd * 114} -20Q{sd * 134} -138 {sd * 104} -148Q{sd * 62} -130 {sd * 26} -88Z', '#FFA23C')
    h += E(0, 0, 122, 102, '#FFA23C')
    h = halo(h, '#FFA23C', 26, .85)
    if STEP >= 3:
        for sd in (-1, 1): h += F(f'M{sd * 98} -62Q{sd * 112} -114 {sd * 96} -122Q{sd * 74} -110 {sd * 52} -86Z', '#FF6F7D')
        h += L('M0 -96v30M-32 -90l8 26M32 -90l-8 26', '#D9661F', 14)
    if STEP >= 2:
        fx = 26 * tu
        h += E(fx, 48, 58, 36, '#FFE8C2')
        for sd in (-1, 1):
            ex, ey = fx + sd * 50, -8
            if lid > .9: h += L(f'M{ex - 30} {ey + 8}Q{ex} {ey - 34} {ex + 30} {ey + 8}', INK, 13)
            else:
                h += E(ex, ey, 30, 32, '#FFF7B8') + E(ex + 12 * tu, ey + 4, 13, 23, INK) + E(ex + 12 * tu + 4, ey - 6, 5)
                cut = ey - 34 + 66 * min(.78, lid)
                h += F(f'M{ex - 36} {ey - 38}H{ex + 36}V{cut:.0f}H{ex - 36}Z', '#E07A22') + L(f'M{ex - 33} {cut:.0f}H{ex + 33}', INK, 10)
            if m > .5: h += E(fx + sd * 82, 40, 20, 12, '#FF5E6C', 'opacity=".8"')
        h += F(f'M{fx - 14} 24h28l-14 15Z', '#C9364A') + L(f'M{fx} 40q-16 {18 + 9 * m:.0f} -{34 + 10 * m:.0f} {2 - 13 * m:.0f}M{fx} 40q16 {18 + 9 * m:.0f} {34 + 10 * m:.0f} {2 - 13 * m:.0f}', INK, 8)
        h += L(''.join(f'M{sd * 82 + fx * .5} 40l{sd * 74} -12M{sd * 80 + fx * .5} 58l{sd * 70} 10' for sd in (-1, 1)), '#FFF3E0', 4)
    o += G(h, f'translate({x + 8 + 10 * tu:.1f} {912 - (6 if t > 3.2 else 0)}) rotate({7 * tu:.1f})')
    if reach:
        px, py = s['px'], s['py'] + 4
        leg = L(f'M{x + 40} 1096Q{(x + 46 + px) / 2:.0f} {max(1120, py + 46):.0f} {px - 6:.0f} {py:.0f}', '#FFA23C', 54) + E(px, py, 37, 31, '#FFE8C2')
        o += halo(leg, '#FFA23C', 26, .5) + L(f'M{px + 10:.0f} {py - 10:.0f}l22 1M{px + 10:.0f} {py + 9:.0f}l22 1', '#C45A1C', 6)
    return o


def cup(s):
    g = L('M54 -40C128 -52 130 50 46 40', '#35D9CC', 20)
    g += F('M-64 -74H64L57 56Q55 78 30 78H-30Q-55 78 -57 56Z', '#35D9CC')
    if STEP >= 3: g += F('M26 -74H64L57 56Q55 78 30 78H20Z', '#1D9A9E') + L('M-44 -48L-38 46', '#B5FFF4', 11)
    g += E(0, -74, 64, 19, '#EFFFFB') + E(0, -74, 50, 12, '#7A3A1C')
    return G(halo(g, '#35D9CC', 26, .8), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(t, s):
    if s['spill'] is None: return ''
    o = ''
    d = splash(s)
    if d: o += F(d, '#B0602A', f'stroke="#FFC46B" stroke-width="7" stroke-linejoin="round"')
    for x, y, sz, a in drops(s):
        o += E(x, y, sz * 2, fill='#FFB04A', extra='opacity=".18"') + E(x, y, sz * .9, sz * 1.15, '#C8732F') + E(x - sz * .25, y - sz * .3, sz * .3, fill='#FFE0A0')
    u = s['spill'] - .46                                       # far below: a small burst where it lands
    if u > 0:
        r = random.Random(9)
        for i in range(26):
            a = r.uniform(math.pi * 1.05, math.pi * 1.95); v = r.uniform(90, 300)
            q = min(u, .55)
            o += E(905 + math.cos(a) * v * q * 1.3, 1730 + math.sin(a) * v * q * 2 + 260 * q * q, max(2, 11 - 9 * u), fill='#FFB86B' if i % 3 else '#6BF0E4')
        o += E(905, 1735, 60 + 190 * min(u, .6), 14 + 40 * min(u, .6), 'none', f'stroke="#FFC46B" stroke-width="7" opacity="{max(.25, 1 - u):.2f}"')
    return o


def sparks(t):
    r = random.Random(21); o = ''
    for i in range(46):
        x, y, sp, z = r.uniform(0, 1080), r.uniform(200, 1800), r.uniform(30, 110), r.uniform(2.5, 8)
        x += 24 * math.sin(t * 1.6 + i); y -= sp * t
        if (abs(x - 324) < 150 and 520 < y < 800) or (abs(x - CATX) < 120 and 800 < y < 1000): continue
        o += E(x, y, z * 2.6, fill='#FFB45E', extra='opacity=".14"') + E(x, y, z * .7, fill='#FFE3AE', extra=f'opacity="{.55 + .4 * math.sin(t * 5 + i * 2):.2f}"')
    return o


def marks(s):
    if s['mark'] < .2: return ''
    return L('M488 560l34 -32M508 618l48 -12M452 522l14 -44', '#FFE9C2', 13)


def picture(t):
    s = state(t)
    blur = ''.join(f'<filter id="glow{n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur in="SourceAlpha" stdDeviation="30" result="b"/><feFlood flood-color="{c}"/><feComposite in2="b" operator="in"/></filter>'
                   for n, c in (('w', '#FFF3E0'), ('o', '#FF9A2E'), ('t', '#35D9CC')))
    rg = lambda i, c, a: f'<radialGradient id="{i}"><stop offset="0" stop-color="{c}" stop-opacity="{a}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    defs = blur + ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E0B24"/><stop offset=".45" stop-color="#2C1B4E"/><stop offset=".62" stop-color="#8A3F66"/><stop offset="1" stop-color="#2A1430"/></linearGradient>'
            + rg('moonglow', '#FFE9C2', .4) + rg('screen', '#9FD4FF', .55) + rg('lamp', '#FF9E4A', .38) + rg('vig', '#000', 0).replace('<stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0"/>', '<stop offset=".5" stop-color="#05030C" stop-opacity="0"/><stop offset="1" stop-color="#05030C" stop-opacity=".75"/>'))
    bg = sky(t) + land(t)
    if STEP == 1:                                               # only the hills, one flat layer behind the other
        art = f'<rect width="1080" height="1920" fill="#120E28"/>' + land(t) + ground(t)
    else:
        lamp = E(440, 940, 620, 560, 'url(#lamp)') if STEP >= 4 else ''
        art = bg + lamp + ground(t) + G(desk() + person(t, s) + laptop(t) + cat(t, s) + cup(s) + coffee(t, s) + marks(s), 'translate(500 1238) scale(.86) translate(-500 -1238)')
        if STEP >= 4: art += sparks(t) + '<rect x="-200" y="-100" width="1480" height="2120" fill="url(#vig)"/>'
    return f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{art}</svg>'


if __name__ == '__main__':
    if '--step' in sys.argv:
        i = sys.argv.index('--step'); STEP = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
    run(picture)
