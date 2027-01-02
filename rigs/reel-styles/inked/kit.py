"""Small SVG helpers, the cat's pushing leg and the loose coffee stream."""
import math, sys
from story import mouth_of_cup, run

DEFS, _n = [], [0]


def reset():
    DEFS.clear(); _n[0] = 0


def clip(d):
    _n[0] += 1; i = f'c{_n[0]}'
    DEFS.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    return i


def inside(d, inner):
    return f'<g clip-path="url(#{clip(d)})">{inner}</g>'


def ell(cx, cy, rx, ry=None):
    ry = ry or rx
    return f'M{cx-rx:.1f} {cy:.1f}a{rx:.1f} {ry:.1f} 0 1 0 {2*rx:.1f} 0a{rx:.1f} {ry:.1f} 0 1 0 {-2*rx:.1f} 0Z'


def path(d, fill='none', sw=0, col='#111', extra=''):
    st = f'stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"' if sw else ''
    return f'<path d="{d}" fill="{fill}" {st} {extra}/>'


def G(inner, tr): return f'<g transform="{tr}">{inner}</g>'


def poly(pts, close=True):
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ('Z' if close else '')


def leg(sh, paw, w0, w1, sag, start_up=.12, start_dn=.3, thin=.74):
    """one flowing front leg from inside the body to the paw: (filled shape, outline that stays open at the shoulder)"""
    cx, cy = (sh[0] + paw[0]) / 2, (sh[1] + paw[1]) / 2 + sag
    n, up, dn = 28, [], []
    for i in range(n + 1):
        u = i / n
        x = (1-u)**2 * sh[0] + 2*u*(1-u) * cx + u*u * paw[0]
        y = (1-u)**2 * sh[1] + 2*u*(1-u) * cy + u*u * paw[1]
        dx = 2*(1-u)*(cx-sh[0]) + 2*u*(paw[0]-cx); dy = 2*(1-u)*(cy-sh[1]) + 2*u*(paw[1]-cy)
        d = math.hypot(dx, dy) or 1
        if u < .75: w = w0 + (w1*thin - w0) * (u/.75) ** .7
        else: w = w1*thin + w1*(1-thin) * ((u-.75)/.25)
        up.append((x + dy/d*w, y - dx/d*w)); dn.append((x - dy/d*w, y + dx/d*w))
    th = math.atan2(paw[1]-cy, paw[0]-cx)
    cap = [(paw[0] + w1*math.cos(th - math.pi/2 + math.pi*i/12), paw[1] + w1*math.sin(th - math.pi/2 + math.pi*i/12)) for i in range(13)]
    fill = poly(up + cap + dn[::-1])
    line = poly(up[int(start_up*n):] + cap + dn[::-1][:n + 1 - int(start_dn*n)], False)
    return fill, line, th


def stream(s, size=1.0, jag=9, wide=30):
    """the loose tongue of coffee leaving the cup ('' when there is none) and the blob at its end"""
    u = s['spill']
    if u is None or u > .3: return '', None
    k = min(1, u / .11) * size
    q = max(.3, 1 - 3 * max(0, u - .14))
    mx, my = mouth_of_cup(s)
    p = [(mx, my + 8), (mx + 90*k, my - 45*k), (mx - 80*k, my - 130*k), (mx + 8*k, my - 205*k)]
    a, b = [], []
    for i in range(25):
        v = i / 24; m = 1 - v
        x = m**3*p[0][0] + 3*m*m*v*p[1][0] + 3*m*v*v*p[2][0] + v**3*p[3][0]
        y = m**3*p[0][1] + 3*m*m*v*p[1][1] + 3*m*v*v*p[2][1] + v**3*p[3][1]
        dx = 3*m*m*(p[1][0]-p[0][0]) + 6*m*v*(p[2][0]-p[1][0]) + 3*v*v*(p[3][0]-p[2][0])
        dy = 3*m*m*(p[1][1]-p[0][1]) + 6*m*v*(p[2][1]-p[1][1]) + 3*v*v*(p[3][1]-p[2][1])
        d = math.hypot(dx, dy) or 1
        w = (wide*(1-v) + 9 + jag*math.sin(v*11)) * q * min(1, k) + 3
        a.append((x + dy/d*w, y - dx/d*w)); b.append((x - dy/d*w, y + dx/d*w))
    return poly(a + b[::-1]), (p[3][0], p[3][1], 25 * q * min(1, k))


def drop_d(x, y, sz):
    return f'M0 {-sz*1.7} C{sz*.6} {-sz*.6} {sz} {-sz*.1} {sz} {sz*.3} A{sz} {sz} 0 0 1 {-sz} {sz*.3} C{-sz} {-sz*.1} {-sz*.6} {-sz*.6} 0 {-sz*1.7}Z'


def svg(body, extra_defs=''):
    return (f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>{extra_defs}{"".join(DEFS)}</defs>{body}</svg>')


def main(mod, picture):
    if '--step' in sys.argv:          # 1 to 4: the picture as it stands after that making step
        i = sys.argv.index('--step'); mod.STEP = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
    run(picture)
