"""The whole room as a small cut-open box seen from above, true isometric shapes and soft shadows.
python3 draw.py --t 2.3 --out still.png [--step 1..4]  |  python3 draw.py --all frames --from 0 --to 60"""
import math, sys
from story import state, run, keys

STEP = 4
S, OX, OY, N, WH = 58, 540, 930, 10, 7.4
K = S * .866
INK = '#4A3550'


def P(x, y, z=0): return (OX + (x - y) * K, OY + (x + y) * S * .5 - z * S)
def pts(l): return ' '.join(f'{a:.1f},{b:.1f}' for a, b in l)


def col(c):
    if STEP == 1: return '#FBF6EE'
    if STEP == 2 and c.startswith('#'):
        v = int(.3 * int(c[1:3], 16) + .59 * int(c[3:5], 16) + .11 * int(c[5:7], 16)); v = int(60 + v * .72)
        return f'#{v:02x}{v:02x}{min(255, v + 8):02x}'
    return c


def line(): return f' stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"' if STEP == 1 else ' stroke-linejoin="round"'
def poly(l, c, extra=''): return f'<polygon points="{pts(l)}" fill="{col(c)}"{line()} {extra}/>'
def path(d, c, extra=''): return f'<path d="{d}" fill="{col(c)}"{line()} {extra}/>'
def circ(x, y, r, c, ry=None, extra=''): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{ry or r:.1f}" fill="{col(c)}"{line()} {extra}/>'
def stroke(d, c, w, extra=''):
    if STEP == 1: c, w = INK, min(w, 3.5)
    elif c.startswith('#'): c = col(c)
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def shade(inner): return inner if STEP >= 4 else ''
def det(inner): return inner if STEP >= 3 else ''


def box(x0, y0, z0, x1, y1, z1, top, front, side):
    """front = the face looking down-left, side = the face looking down-right"""
    return (poly([P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0)], front)
            + poly([P(x1, y0, z1), P(x1, y1, z1), P(x1, y1, z0), P(x1, y0, z0)], side)
            + poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], top))


def lw(y0, y1, z0, z1, c, x=0.02): return poly([P(x, y0, z0), P(x, y1, z0), P(x, y1, z1), P(x, y0, z1)], c)   # on the left wall
def rw(x0, x1, z0, z1, c, y=0.02): return poly([P(x0, y, z0), P(x1, y, z0), P(x1, y, z1), P(x0, y, z1)], c)   # on the right wall


def room():
    o = []
    o.append(shade(f'<ellipse cx="540" cy="{OY + N * S + 40}" rx="500" ry="120" fill="#6B3F52" opacity=".28" filter="url(#big)"/>'))
    o.append(box(0, 0, -.6, N, N, 0, '#D99A66', '#8E5A48', '#74463E'))                      # slab
    o.append(box(-.45, 0, -.6, 0, N, WH, '#FFF4E4', '#E9D3BC', '#86B8AE'))                  # left wall with thickness
    o.append(box(-.45, -.45, -.6, N, 0, WH, '#FFF4E4', '#A8D6C9', '#D9C0AA'))               # right wall
    o.append(det(''.join(stroke('M%.0f %.0fL%.0f %.0f' % (*P(i, 0), *P(i, N)), '#C58655', 3) for i in range(1, N))))
    # window on the right wall, daylight
    o.append(rw(5.0, 8.6, 3.0, 6.4, '#FFF4E4') + rw(5.25, 8.35, 3.25, 6.15, '#AEE3F5', .03))
    o.append(det(rw(5.25, 8.35, 3.25, 4.1, '#8FCB8A', .04) + circ(*P(7.6, .05, 5.4), 24, '#FFD45C')
                 + circ(*P(6.0, .05, 5.2), 38, '#FFFFFF', 17) + circ(*P(6.5, .05, 5.35), 30, '#FFFFFF', 22)))
    o.append(rw(6.74, 6.86, 3.25, 6.15, '#FFF4E4', .06) + rw(5.25, 8.35, 4.65, 4.77, '#FFF4E4', .06) + box(4.8, 0, 2.75, 8.8, .35, 3.0, '#FFF4E4', '#E9D3BC', '#D9C0AA'))
    # shelf, books, picture on the left wall
    o.append(box(0, 5.2, 4.2, .7, 8.2, 4.4, '#C98A4B', '#8E5A34', '#A4683A'))
    for y, h, c in ((5.5, 1.1, '#E9607A'), (5.9, .9, '#4774D0'), (6.3, 1.25, '#FFBE5C')):
        o.append(box(.05, y, 4.4, .55, y + .34, 4.4 + h, '#FFF4E4', c, c))
    o.append(circ(*P(.35, 7.5, 4.85), 22, '#C96A44') + circ(*P(.35, 7.5, 5.5), 30, '#4F9A58', 36))
    o.append(lw(2.0, 4.0, 4.2, 6.2, '#FFF4E4') + det(lw(2.2, 3.8, 4.4, 6.0, '#F4A58A', .03) + circ(*P(.05, 3.0, 5.2), 22, '#FFD45C', 25)))
    # daylight on the floor
    if STEP >= 4: o.append(poly([P(5.6, .6), P(8.6, .6), P(9.9, 4.2), P(7.3, 4.6)], '#FFE9B0', 'opacity=".6" filter="url(#soft)"'))
    # rug
    cx, cy = P(5.2, 6.4)
    o.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="270" ry="150" fill="{col("#E9A58C")}"{line()}/>' + det(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="215" ry="116" fill="none" stroke="{col("#FFF0DA")}" stroke-width="9"/>'))
    return ''.join(o)


def plant():
    o = shade(f'<ellipse cx="{P(1.1, 8.9)[0]:.0f}" cy="{P(1.1, 8.9)[1]:.0f}" rx="70" ry="34" fill="#5A2E40" opacity=".35" filter="url(#soft)"/>')
    o += box(.5, 8.3, 0, 1.5, 9.3, 1.1, '#7A4A38', '#D97A52', '#B45C40')
    x, y = P(1.0, 8.8, 1.1)
    for a, l in ((-55, 95), (-20, 135), (12, 150), (45, 105), (-80, 70)):
        ex, ey = x + l * math.sin(math.radians(a)), y - l * math.cos(math.radians(a))
        o += path(f'M{x:.0f} {y:.0f}Q{(x + ex) / 2 - 36:.0f} {(y + ey) / 2:.0f} {ex:.0f} {ey:.0f}Q{(x + ex) / 2 + 36:.0f} {(y + ey) / 2 + 10:.0f} {x:.0f} {y:.0f}Z', '#4F9A58' if a % 2 else '#66B46A')
    return o


def person(t, s):
    k = s['shock']; done = t > 3.3
    gaze = max(0, min(1, s['lx'] / .95))
    lean = keys(t, (2.25, 0), (2.55, 1), (2.95, 1), (3.45, .12))
    o = box(1.6, 2.3, 1.2, 3.2, 3.6, 1.5, '#8E5A78', '#6B4260', '#56344E') + box(1.6, 2.3, 1.5, 3.2, 2.55, 3.4, '#8E5A78', '#6B4260', '#56344E')
    for x in (1.95, 2.8):
        o += stroke('M%.0f %.0fL%.0f %.0fL%.0f %.0f' % (*P(x, 3.2, 1.7), *P(x, 4.3, 1.6), *P(x, 4.4, .25)), '#3D3F66', 30) + circ(*P(x, 4.6, .2), 24, '#2E2438', 13)
    bx, by = P(2.4, 3.3, 1.6); tx, ty = P(2.3, 3.3, 4.2)
    tx += 26 * lean; ty += s['bob'] * .8
    o += path(f'M{bx - 58:.0f} {by:.0f}C{bx - 66:.0f} {by - 80:.0f} {tx - 70:.0f} {ty:.0f} {tx:.0f} {ty - 8:.0f}C{tx + 70:.0f} {ty:.0f} {bx + 66:.0f} {by - 80:.0f} {bx + 58:.0f} {by:.0f}Z', '#4774D0')
    o += shade(path(f'M{tx + 18:.0f} {ty - 4:.0f}C{tx + 70:.0f} {ty:.0f} {bx + 66:.0f} {by - 80:.0f} {bx + 58:.0f} {by:.0f}L{bx + 18:.0f} {by:.0f}Z', '#324F9E'))
    hx, hy = tx + 16 * lean, ty - 60 + 14 * lean - 8 * k * (1 - lean)
    R = 72
    h = [circ(-R + 4, 8, 14, '#F4BD8C', 18), circ(R - 4, 8, 14, '#F4BD8C', 18), circ(0, 0, R, '#F4BD8C', R * .97)]
    h.append(shade(path(f'M{R * .5} {-R * .8}A{R} {R} 0 0 1 {R * .5} {R * .82}A{R * 1.3} {R * 1.3} 0 0 0 {R * .5} {-R * .8}Z', '#DE9970')))
    fx, fy = -17 + 36 * gaze, 8 + 12 * s['hdown'] * (1 - .4 * done)
    if STEP >= 3:
        for sd in (-1, 1):
            ex, ey = fx + sd * 25, fy
            h.append(circ(ex, ey, 17 + 2 * k, '#FFFFFF', 19 + 4 * k))
            h.append(circ(ex + s['lx'] * 6, ey + min(.8, s['ly']) * 7, 8.5 - 1.5 * k, '#2A1830'))
            if done: h.append(path(f'M{ex - 21} {ey - 22}H{ex + 21}V{ey - 2}H{ex - 21}Z', '#F4BD8C') + stroke(f'M{ex - 18} {ey - 2}H{ex + 18}', INK, 6))
            up = 0 if done else 13 * k
            h.append(stroke(f'M{ex - 16} {ey - 27 - up}q16 {-7 if not done else 0} 32 0', '#3A2440', 8))
            h.append(circ(fx + sd * 46, fy + 28, 12, '#EE8A72', 7, 'opacity=".7"'))
        if done: h.append(stroke(f'M{fx - 15} {fy + 41}l30 -3', INK, 6))
        elif k > .2: h.append(circ(fx + 2, fy + 40, 8 + 7 * k, '#6B1F2A', 5 + 15 * k))
        else: h.append(stroke(f'M{fx - 12} {fy + 38}q12 6 24 0', INK, 5))
    h.append(path(f'M{-R - 3} 6C{-R - 16} {-R - 4} {-30} {-R - 30} {18} {-R - 14}C{62} {-R - 14} {R + 14} {-44} {R + 1} 8L{R - 14} -12C{R - 22} -40 {44} -46 {28} -44C{14} -26 {-32} -26 {-44} -44C{-50} -30 {-62} -20 {-R + 8} -16Z', '#3A2440'))
    o += f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({8 * lean + 3 * s["hturn"]:.1f})">{"".join(h)}</g>'
    return o


def desk():
    o = ''
    if STEP >= 4:
        o += poly([P(1.6, 4.3), P(8.5, 4.3), P(8.5, 6.2), P(1.6, 6.2)], '#5A2E40', 'opacity=".3" filter="url(#soft)"')
    for x in (1.45, 7.75):
        for y in (4.05, 5.5):
            o += box(x, y, 0, x + .24, y + .24, 2.2, '#A4683A', '#A4683A', '#7A4730')
    o += box(1.3, 3.9, 2.15, 8.25, 5.9, 2.42, '#E3A766', '#B87B46', '#8E5A34')
    return o


def contact(x, y, r):
    cx, cy = P(x, y, 2.43)
    return shade(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{r}" ry="{r * .5:.0f}" fill="#4A2030" opacity=".35" filter="url(#tight)"/>')


def laptop():
    o = contact(2.6, 4.9, 80)
    o += box(1.7, 4.2, 2.42, 3.5, 5.1, 2.54, '#D7DBE8', '#9AA0BC', '#7D829E')
    o += box(1.7, 5.0, 2.5, 3.5, 5.12, 3.6, '#E4E7F0', '#B9BFD6', '#878CAA')
    o += det(circ(*P(2.6, 5.13, 3.1), 12, '#FFF4E4', 13))
    return o


def cat(t, s):
    tu, lid, m = s['turn'], s['lid'], s['pleased']
    o = contact(5.95, 4.9, 78)
    bx, by = P(5.85, 4.9, 2.45)
    sw = 14 * math.sin(t * math.pi)
    tail = f'M{bx - 40:.0f} {by - 14:.0f}C{bx - 130:.0f} {by + 6:.0f} {bx - 122:.0f} {by - 70:.0f} {bx - 88 + sw:.0f} {by - 80:.0f}'
    o += stroke(tail, '#F39A34', 27)
    o += path(f'M{bx - 56:.0f} {by - 4:.0f}C{bx - 70:.0f} {by - 62:.0f} {bx - 40:.0f} {by - 112:.0f} {bx:.0f} {by - 112:.0f}C{bx + 42:.0f} {by - 112:.0f} {bx + 68:.0f} {by - 56:.0f} {bx + 55:.0f} {by - 2:.0f}Q{bx:.0f} {by + 24:.0f} {bx - 56:.0f} {by - 4:.0f}Z', '#F39A34')
    o += det(circ(bx - 2, by - 40, 27, '#FFE9C4', 44) + stroke(f'M{bx - 58:.0f} {by - 44:.0f}l24 4M{bx - 56:.0f} {by - 22:.0f}l24 0M{bx + 58:.0f} {by - 44:.0f}l-24 6M{bx + 57:.0f} {by - 22:.0f}l-22 2', '#CF6F20', 9))
    reach = t > .5 and t < 3.05
    o += stroke(f'M{bx - 16:.0f} {by - 50:.0f}l-2 46', '#F39A34', 27) + circ(bx - 18, by + 2, 18, '#FFE9C4', 11)
    if reach:
        px = keys(t, (.5, 6.0), (.8, 6.5), (1.3, 6.87), (1.6, 6.87), (2.2, 7.45), (2.3, 8.1), (2.6, 8.0), (3.05, 6.1))
        pz = keys(t, (.5, 2.55), (.8, 2.95), (2.3, 3.05), (2.6, 3.0), (3.05, 2.55))
        ex, ey = P(px + .35, 4.95, pz)
        o += stroke(f'M{bx + 24:.0f} {by - 70:.0f}Q{(bx + ex) / 2 + 6:.0f} {max(by - 54, ey + 8):.0f} {ex:.0f} {ey:.0f}', '#F39A34', 29) + circ(ex, ey, 19, '#FFE9C4', 16)
    else:
        o += stroke(f'M{bx + 24:.0f} {by - 50:.0f}l3 46', '#F39A34', 27) + circ(bx + 29, by + 2, 18, '#FFE9C4', 11)
    hx, hy = bx + 6 + 9 * tu, by - 138
    h = []
    for sd in (-1, 1):
        h.append(path(f'M{sd * 62} -14L{sd * 56} -84Q{sd * 30} -72 {sd * 10} -48Z', '#F39A34') + det(path(f'M{sd * 50} -36L{sd * 49} -66L{sd * 26} -48Z', '#E9607A')))
    h.append(path('M-66 4C-66 -38 -36 -58 0 -58C36 -58 66 -38 66 4C74 24 56 36 46 40C32 52 16 54 0 54C-16 54 -32 52 -46 40C-56 36 -74 24 -66 4Z', '#F39A34'))
    fx = 17 * tu
    if STEP >= 3:
        h.append(stroke('M0 -52v18M-19 -50l4 16M19 -50l-4 16', '#CF6F20', 8) + circ(fx, 27, 29, '#FFE9C4', 20))
        for sd in (-1, 1):
            x, y = fx + sd * 26, -5
            if lid > .9: h.append(stroke(f'M{x - 17} {y + 4}Q{x} {y - 22} {x + 17} {y + 4}', INK, 8))
            else:
                h.append(circ(x, y, 17, '#FFF3A6', 19) + circ(x + 7 * tu, y + 2, 7, '#2A1830', 13))
                cut = y - 20 + 39 * min(.76, lid)
                h.append(path(f'M{x - 21} {y - 22}H{x + 21}V{cut:.0f}H{x - 21}Z', '#DE7B22') + stroke(f'M{x - 19} {cut:.0f}H{x + 19}', INK, 6))
            if m > .5: h.append(circ(fx + sd * 45, 22, 11, '#EE7058', 7))
        h.append(path(f'M{fx - 8} 16h16l-8 9Z', '#C9364A'))
        h.append(stroke(f'M{fx} 26q-9 {10 + 6 * m} {-19 - 6 * m} {1 - 7 * m}M{fx} 26q9 {10 + 6 * m} {19 + 6 * m} {1 - 7 * m}', INK, 5))
        h.append(stroke(''.join(f'M{sd * 46 + fx * .5} 25l{sd * 40} -6M{sd * 45 + fx * .5} 35l{sd * 37} 6' for sd in (-1, 1)), '#FFF4E4', 3.5))
    o += f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({6 * tu:.1f})">{"".join(h)}</g>'
    return o


def mug(x, y, rot):
    g = stroke('M26 -16q34 -2 30 22t-34 20', '#2FBDB4', 12)
    g += path('M-31 -34H31V26Q31 40 14 40H-14Q-31 40 -31 26Z', '#2FBDB4') + shade(path('M10 -34H31V26Q31 40 14 40H8Z', '#1F8288'))
    g += det(circ(-7, 4, 11, '#FFF4E4')) + circ(0, -34, 31, '#FFF4E4', 12) + det(circ(0, -34, 24, '#5A2F1E', 8))
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})">{g}</g>'


def coffee(t, s):
    u = t - 2.2
    y = 4.9
    if u <= 0:
        x = 7.35 + (s['cx'] - 785) / 77 * .95
        sx, sy = P(x, y, 3.1)
        return contact(x, y, 40) + mug(sx, sy, s['cr'])
    o = ''
    uL = .385                                           # the moment it meets the floor
    q = min(u, uL)
    x, z = 8.3 + 1.6 * q, 3.1 - 18 * q * q
    sx, sy = P(x, y, max(.45, z))
    if u > uL:
        k = min(1, (u - uL) / .3)
        px, py = P(x + .2, y, 0)
        o += path(f'M{px - 50 - 45 * k:.0f} {py:.0f}C{px - 60 - 30 * k:.0f} {py - 40 - 8 * k:.0f} {px:.0f} {py - 22} {px + 40:.0f} {py - 40 - 10 * k:.0f}C{px + 80 + 40 * k:.0f} {py - 30:.0f} {px + 50 + 40 * k:.0f} {py + 6:.0f} {px + 90 + 30 * k:.0f} {py + 30 + 14 * k:.0f}C{px + 20:.0f} {py + 20:.0f} {px - 10:.0f} {py + 56 + 14 * k:.0f} {px - 30:.0f} {py + 30:.0f}Z', '#7A4326')
        for i, a in enumerate((195, 235, 285, 330, 20, 150)):
            d = 75 + 55 * k + 14 * (i % 2)
            o += circ(px + d * math.cos(math.radians(a)), py + d * .5 * math.sin(math.radians(a)) - 36 * (1 - k), 9 + i % 3 * 3 - 3 * k, '#7A4326')
        o += mug(sx + 8, sy - 4, 98 + 6 * (1 - k))
    else:
        o += mug(sx, sy, s['cr'])
    if u < .42:                                          # loose stream and drops
        mx, my = P(8.3 + 1.6 * min(u, .1), y, 3.55)
        g = min(1, u / .1); f = max(0, 1 - max(0, u - .2) / .2)
        if u < .3:
            o += stroke(f'M{sx + 10:.0f} {sy - 30:.0f}C{mx + 20:.0f} {my - 90 * g:.0f} {mx - 30:.0f} {my - 96 * g:.0f} {mx - 68 * g:.0f} {my - 68 * g:.0f}', '#6A3620', 24 * f)
        w = max(0, u - .08)
        for vx, vy, sz in ((-230, -420, 12), (-90, -560, 9), (70, -460, 13), (170, -260, 10), (-160, -200, 8), (120, -520, 7), (40, -200, 7)):
            o += circ(mx - 25 + vx * (.2 * g + w), my - 40 * g + vy * (.12 * g + w) + 3400 * w * w, sz, '#6A3620', sz * 1.2)
    return o


def marks(s, t):
    if s['mark'] < .2: return ''
    x, y = P(2.3, 3.3, 4.2); y -= 70
    return stroke(f'M{x + 84:.0f} {y - 52:.0f}l26 -24M{x + 98:.0f} {y - 16:.0f}l36 -8M{x + 54:.0f} {y - 80:.0f}l10 -34', '#4A3550', 9)


def picture(t):
    s = state(t)
    defs = ''.join(f'<filter id="{i}" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="{v}"/></filter>' for i, v in (('big', 34), ('soft', 14), ('tight', 6)))
    bg = {1: '#FBF6EE', 2: '#E9E8EE', 3: '#F6F1EA'}.get(STEP, 'url(#bg)')
    defs += '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBD9BC"/><stop offset="1" stop-color="#D98F9A"/></linearGradient>'
    if STEP == 1:
        art = room() + desk()
        art += ''.join(stroke('M%.0f %.0fL%.0f %.0f' % (*P(i, 0), *P(i, N)), INK, 2) + stroke('M%.0f %.0fL%.0f %.0f' % (*P(0, i), *P(N, i)), INK, 2) for i in range(1, N))
        art = room() + ''.join(stroke('M%.0f %.0fL%.0f %.0f' % (*P(i, 0), *P(i, N)), INK, 2) + stroke('M%.0f %.0fL%.0f %.0f' % (*P(0, i), *P(N, i)), INK, 2) for i in range(1, N)) + desk()
    else:
        art = room() + person(t, s) + desk() + plant() + laptop() + cat(t, s) + coffee(t, s) + marks(s, t)
    return f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs><rect width="1080" height="1920" fill="{bg}"/>{art}</svg>'


if __name__ == '__main__':
    if '--step' in sys.argv:
        i = sys.argv.index('--step'); STEP = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
    run(picture)
