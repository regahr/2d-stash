"""Two-ink risograph: one plate for blue, one for fluorescent pink, halftone screens, overprint, misregistration, grain.
python3.11 draw.py --t 2.3 --out still.png"""
import math
import numpy as np
from PIL import Image
from base import *
from story import state, mouth_of_cup, splash, drops, DESK_Y, EDGE

PLATE = 0            # 0 = blue drum, 1 = pink drum
CL = Clips()
# an ink is (blue, pink); None = that drum does not touch the spot (the other ink stays under it: overprint)
PAPER, BLUE, PINK, VIOLET = (0, 0), (1, 0), (0, 1), (1, 1)


def grey(d): v = int(round(255 * (1 - d))); return f'rgb({v},{v},{v})'


def F(d, ink, extra=''):
    return '' if ink[PLATE] is None else path(d, grey(ink[PLATE]), extra)


def S(d, ink, w, extra=''):
    return '' if ink[PLATE] is None else line(d, grey(ink[PLATE]), w, extra)


def P(pts, ink, n=10): return F(D(curve(pts, True, n)), ink)
def O(cx, cy, rx, ry, ink, rot=0): return F(D(oval(cx, cy, rx, ry, rot, 48)), ink)


def ramp(i, a, b, x1=0, y1=0, x2=0, y2=1):
    """a tone ramp for one drum: the screen turns it into growing dots"""
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{grey(a)}"/><stop offset="1" stop-color="{grey(b)}"/></linearGradient>'


def G(d, name, plate):
    return path(d, f'url(#{name})') if plate == PLATE else ''


GRADS = ramp('wallb', .0, .42) + ramp('sunp', .78, .12) + ramp('floorb', .25, 1) + ramp('floorp', 0, .65) + ramp('skyp', .05, .7) + ramp('lapb', .25, .7, 0, 0, 1, 1)


def room():
    o = [F('M0 0H1080V1920H0Z', PAPER)]
    o.append(G('M0 420H1080V1250H0Z', 'wallb', 0))
    # one huge pink disc behind the man
    disc = D(oval(300, 640, 420, 420, 0, 90))
    o.append(F(disc, (0, None)) + G(disc, 'sunp', 1))
    # window: arch, blue frame, pink evening
    arch = 'M640 660V400a166 166 0 0 1 332 0V660Z'
    o.append(F(arch, BLUE))
    inner = 'M666 634V400a140 140 0 0 1 280 0V634Z'
    o.append(F(inner, (0, 0)) + G(inner, 'skyp', 1))
    o.append(O(870, 386, 46, 46, PINK))
    o.append(F('M666 634V560Q720 500 776 556Q830 470 946 548V634Z', (.55, None)))
    o.append(F('M795 262h22V634h-22z M666 468h280v20H666z', (1, 0)))
    o.append(F('M616 660h380v30H616z', VIOLET))
    # floor
    o.append(F('M0 1480H1080V1920H0Z', (0, 0)) + G('M0 1480H1080V1920H0Z', 'floorb', 0) + G('M0 1480H1080V1920H0Z', 'floorp', 1))
    o.append(F('M0 1472H1080v16H0Z', (1, None)))
    return ''.join(o)


def man(s):
    b, k = s['bob'], s['shock']
    o = []
    o.append(F(f'M272 740H378V{880+b}H272Z', (.3, 0)) + F('M272 786 378 826V776H272Z', (.62, 0)))
    # shoulders: one broad dome with paper stripes
    body = f'M84 1262V1090C84 {930+b} 180 {838+b} 270 {832+b}Q324 {912+b} 380 {832+b}C476 {838+b} 570 {930+b} 570 1090V1262Z'
    stripes = ''.join(S(f'M60 {y+b}Q324 {y+62+b} 600 {y+b}', (.0, None), 13) for y in range(940, 1260, 46))
    o.append(F(body, BLUE) + CL(body, stripes))
    o.append(S(f'M270 {832+b}Q324 {912+b} 380 {832+b}', (0, 0), 16))
    h = []
    tx, ty = 20 * s['hturn'], 16 * (s['hdown'] - .55)
    for sd in (-1, 1):
        h.append(O(sd * 146, 14, 34, 40, (.3, 0)) + S(f'M{sd*152} 0q{sd*14} 12 0 28', (1, None), 9))
    # squarish head, flat chin
    face = 'M-140 -110C-140 -180 -80 -194 0 -194C80 -194 140 -180 140 -110V70C140 140 86 178 0 178C-86 178 -140 140 -140 70Z'
    h.append(F(face, (.11, 0)) + CL(face, F('M-150 -200H-96C-112 -40 -104 80 -40 190H-150Z', (.38, None))))
    f = []
    px, py = s['lx'] * (20 + 8 * k), s['ly'] * (19 + 9 * k)
    up = 30 * k
    for sd in (-1, 1):
        x = sd * 62
        r = 40 + 12 * k
        d = D(oval(x, -4, r, r + 2 * k, 0, 48))
        lid = .26 * (1 - k)
        f.append(O(x, -4, r + 8, r + 8 + 2 * k, (1, 0)) + F(d, (0, 0)))
        f.append(CL(d, O(x + px, -4 + py, 20 - 3 * k, 20 - 3 * k, (1, 0)) + O(x + px - 7, -11 + py, 6, 6, (0, 0))
                   + (F(f'M{x-70} -70H{x+70}V{-4-r+2*r*lid}H{x-70}Z', (.62, 0)) + S(f'M{x-60} {-4-r+2*r*lid}H{x+60}', (1, None), 10) if lid > .03 else '')))
        f.append(S(f'M{x-sd*(40-10*k)} {-76-up*1.25}Q{x+sd*(6+4*k)} {-100-up*1.5} {x+sd*(50+6*k)} {-74-up*.8}', (1, None), 22 - 3 * k))
        f.append(O(sd * 98, 70, 30, 18, (None, .6)))
    f.append(F('M-6 2 22 56Q2 68 -18 60Z', (.55, None)))
    if k < .2:
        f.append(F('M-40 108Q0 150 42 108Z', VIOLET))
    else:
        rx, ry = 24 + 14 * k, 10 + 34 * k
        d = D(oval(2, 122, rx, ry, 0, 48))
        f.append(F(d, VIOLET) + CL(d, O(4, 122 + ry, rx, ry * .6, (0, 1)) + F(f'M-60 {122-ry-10}H60V{122-ry+15}H-60Z', (0, 0))))
    h.append(g(''.join(f), f'translate({tx:.1f} {ty:.1f})'))
    # hair: a tall solid quiff with one cut of paper
    hair = [(-150, -30, 1), (-168, -140), (-124, -214), (-34, -236), (40, -286), (140, -284), (178, -242, 1), (148, -234), (180, -170), (164, -40, 1), (132, -40, 1),
            (128, -126), (70, -154), (-20, -156), (-96, -170), (-122, -108), (-122, -30, 1)]
    h.append(P(hair, VIOLET if False else BLUE))
    h.append(S('M-96 -170C-46 -222 30 -250 116 -254', (0, 1), 17))
    tilt = 2 * k + 5 * s['hturn'] + b * .15
    o.append(g(''.join(h), f'translate({324 + 10 * s["hturn"]:.1f} {655 + b * .5 - 14 * k:.1f}) rotate({tilt:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    lid = 'M66 976Q66 958 84 958H436Q454 958 458 976L486 1226H94Z'
    o = F(lid, (0, 0), 'stroke="#fff" stroke-width="18"') + G(lid, 'lapb', 0) + S(lid, (1, None), 11)
    o += O(274, 1092, 48, 48, (None, 1)) + O(298, 1092, 48, 48, (.75, None))
    o += F('M74 1218H514V1250H80Z', BLUE) + F('M74 1218H514v9H74Z', (.35, 0))
    return o


def desk():
    o = []
    for x in (54, EDGE - 92):
        o.append(F(f'M{x} 1290h48l-8 520h-32Z', BLUE) + F(f'M{x+28} 1290h20l-8 520h-12Z', (None, 1)))
    o.append(F(f'M-40 {DESK_Y}H{EDGE}V{DESK_Y+34}H-40Z', (0, .5)))
    o.append(F(f'M-40 {DESK_Y+34}H{EDGE}V{DESK_Y+94}H-40Z', VIOLET))
    o.append(S(f'M-40 {DESK_Y+62}H{EDGE-40}', (0, 1), 6, 'stroke-dasharray="120 34 40 34"'))
    return ''.join(o)


def cat(s):
    o = []
    tail = 'M548 1206C440 1236 380 1180 392 1108C402 1050 470 1042 478 1090'
    o.append(S(tail, PAPER, 82) + S(tail, PINK, 62) + S(tail, (1, None), 62, 'stroke-dasharray="20 46" stroke-linecap="butt"'))
    body = 'M474 1240C474 1090 522 984 610 984C698 984 744 1090 744 1240Z'
    chest = D(oval(610, 1150, 62, 110))
    stripes = ''.join(S(f'M{x} {y}q{dx} 4 {dx*1.7} 34', (1, None), 24) for x, y, dx in ((470, 1090, 42), (466, 1150, 40), (468, 1206, 34), (752, 1090, -42), (756, 1150, -40), (752, 1206, -34)))
    o.append(S(body, PAPER, 22) + F(body, PINK) + CL(body, F(chest, (0, .16)) + stripes))
    for x in (574, 646):
        o.append(F(f'M{x-34} 1240v-22a34 30 0 0 1 68 0v22Z', (0, .16), 'stroke="#fff" stroke-width="6"' if PLATE == 0 else 'stroke="#000" stroke-width="6"'))
        o.append(S(f'M{x-11} 1240v-20M{x+11} 1240v-20', (.9, None), 7))
    h = []
    ears = ''
    for sd in (-1, 1):
        ears += F(f'M{sd*132} -10L{sd*128} -164Q{sd*120} -176 {sd*106} -166L{sd*20} -92Z', PINK)
    head = 'M-142 4C-142 -74 -78 -108 0 -108C78 -108 142 -74 142 4C142 72 82 110 0 110C-82 110 -142 72 -142 4Z'
    h.append(S(head, PAPER, 22) + ears + F(head, PINK))
    for sd in (-1, 1):
        h.append(F(f'M{sd*112} -76L{sd*114} -136L{sd*66} -96Z', VIOLET))
    h.append(CL(head, F('M-17 -120H17L0 -56Z', (1, None)) + F('M-58 -116H-30L-36 -66Z M58 -116H30L36 -66Z', (1, None))
                + ''.join(S(f'M{sd*150} {y}L{sd*108} {y+8}', (1, None), 17) for sd in (-1, 1) for y in (-14, 22))))
    f = [O(-28, 52, 42, 34, (0, 0)) + O(28, 52, 42, 34, (0, 0)) + O(0, 78, 30, 22, (0, 0))]
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 58
        if lid > .93:
            f.append(S(f'M{x-36} -6Q{x} -38 {x+36} -6', (1, 0), 15))
        else:
            d = D(oval(x, -14, 38, 37, 0, 48))
            cut = -51 + 74 * lid
            f.append(O(x, -14, 45, 44, (1, 0)) + F(d, (0, 0)) + CL(d, O(x - 13, 0, 14, 27, (1, 0)) + O(x - 18, -3, 4, 7, (0, 0))
                     + F(f'M{x-50} -70H{x+50}V{cut}H{x-50}Z', (.5, 1))) + S(f'M{x-40} {cut}H{x+40}', (1, 0), 11))
    f.append(F('M-19 30Q0 22 19 30L0 52Z', VIOLET))
    m = s['pleased']
    f.append(S(f'M0 50v10M0 60q-18 {18+4*m} {-42-6*m} {4-16*m}M0 60q18 {18+4*m} {42+6*m} {4-16*m}', (1, 0), 10))
    for sd in (-1, 1):
        for dy, ey in ((48, 30), (66, 70)):
            f.append(S(f'M{sd*68} {dy}L{sd*188} {ey}', (1, None), 7))
    h.append(g(''.join(f), f'translate({14 * s["turn"]:.1f} 0)'))
    o.append(g(''.join(h), f'translate({594 + 6 * s["turn"]:.1f} 884) rotate({5 * s["turn"] + 1:.2f} 0 90)'))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx, sy = 662, 1078
    mx, my = (sx + px) / 2, (sy + py) / 2 + 26
    d = f'M{sx} {sy}Q{mx} {my + 20} {px} {py}'
    o = S(d, PAPER, 90) + S(d, PINK, 68) + O(px + 6, py, 40, 34, PINK)
    o += ''.join(S(f'M{mx + dx - 4} {my - 34}q16 24 4 50', (1, None), 17) for dx in (-22, 16))
    o += S(f'M{px+18} {py-11}h28M{px+18} {py+11}h28', (1, None), 7)
    return o


def cup(s):
    body = 'M-72 -84H72L62 60Q60 86 36 86H-36Q-60 86 -62 60Z'
    handle = 'M62 -42C126 -50 128 44 56 42'
    o = [S(handle, (0, 0), 48), S(handle, (1, 0), 22), F(body, (0, 0), 'stroke="#fff" stroke-width="30"'), F(body, (0, 0))]
    o.append(CL(body, F('M-90 -26H90V18H-90Z', (0, .5))))
    o.append(S(body, (1, None), 13))
    o.append(O(0, -84, 72, 20, (0, 0)) + S(D(oval(0, -84, 72, 20)), (1, 0), 9) + O(0, -82, 55, 11, VIOLET))
    return g(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


CUP_IN = 28          # the cup ends a little further from the right edge, so its splash is whole


def placed(t):
    s = state(t)
    s['cx'] -= CUP_IN * max(0, min(1, (s['cx'] - 785) / 77))
    s['px'] -= CUP_IN * max(0, min(1, (s['px'] - 672) / 183))
    return s


def slosh(s):
    """the short wide splash on the rim (story.splash, as in samples/oldcartoon, without its loose dots):
    its outline, and a way to place a point in it"""
    d = splash(s, loose=True).split(' M')[0]
    u = s['spill']
    size = min(1, u / .11) * max(.35, 1 - 3 * max(0, u - .14)) if d else 0
    x, y = mouth_of_cup(s)
    a = math.radians(s['cr'] - 45) * .3
    def P(dx, dy): return (x + (dx * math.cos(a) - dy * math.sin(a)) * size, y + (dx * math.sin(a) + dy * math.cos(a)) * size)
    return d, P


def wide(s, inner):
    """a touch wider and taller than the story's splash, growing from the rim"""
    x, y = mouth_of_cup(s)
    return g(inner, f'translate({x:.0f} {y:.0f}) scale(1.28 1.5) translate({-x:.0f} {-y:.0f})')


def flying(s):
    """five of the story's drops as (x, y, size, angle), plus the ones that trail the falling cup"""
    all_ = drops(s)
    return [(x - CUP_IN, y, sz, a) for x, y, sz, a in (all_[:3] + all_[4:6] + all_[7:])]


def teardrop(r):
    return (f'M0 {-r * 1.7}C{r * .5} {-r * .7} {r} {-r * .2} {r} {r * .25}A{r} {r} 0 0 1 {-r} {r * .25}C{-r} {-r * .2} {-r * .5} {-r * .7} 0 {-r * 1.7}Z')


def coffee(s):
    """the dark mix of both inks with one pale highlight; the drops are single inks, blue and pink"""
    u = s['spill']
    if u is None: return ''
    o = []
    d, P = slosh(s)
    if d:
        inner = S(d, (0, 0), 24) + g(F(d, (1, None)), 'translate(-4 -2)') + g(F(d, (None, 1)), 'translate(4 2)')
        inner += S(D(curve([P(-34, -50), P(-72, -90), P(-82, -130)], False), False), (0, 0), 12)
        o.append(wide(s, inner))
    for i, (x, y, sz, a) in enumerate(flying(s)):
        t = teardrop(sz * 1.45)
        o.append(g(S(t, (0, 0), 16) + F(t, (1, 0) if i % 2 == 0 else (0, 1)), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def extras():
    """poster furniture in the empty corners: dot ring, bars, register cross"""
    o = ''
    o += S('M944 1780h72M980 1744v72', VIOLET, 5) + S(D(oval(980, 1780, 20, 20)), VIOLET, 5)
    return o


def plate(s, which):
    global PLATE
    PLATE = which
    CL.defs.clear(); CL.n = 0
    body = room() + man(s) + desk() + laptop() + cat(s) + paw(s) + cup(s) + coffee(s) + extras()
    return 1 - np.asarray(shoot(body, GRADS + ''.join(CL.defs)).convert('L'), np.float32) / 255


def screen(cell, angle):
    """threshold map of a round-dot screen, flattened so tone d covers a share d of the paper"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    u, v = (xx * c + yy * s) * math.tau / cell, (-xx * s + yy * c) * math.tau / cell
    m = (2 - np.cos(u) - np.cos(v)) / 4
    ref = np.sort(m[::7, ::7], axis=None)
    return (np.searchsorted(ref, m) / len(ref)).astype(np.float32)


TEXTURE = None
FINE = None


def texture():
    global TEXTURE
    if TEXTURE is None:
        global FINE
        scr = screen(13, 15), screen(13, 75)
        FINE = screen(9, 15), screen(9, 75)
        grain = [(noise(2, 2, s), noise(5, 5, s + 1), noise(90, 150, s + 2)) for s in (51, 61)]
        paper = (noise(2, 2, 71) - .5) * .05 + (noise(9, 5, 72) - .5) * .035
        TEXTURE = scr, grain, paper
    return TEXTURE


INKS = np.array([[40, 84, 200], [255, 78, 164]], np.float32) / 255


# pink drum slip per pose, in pixels (0 at 2.3 s): the two inks never land twice the same
SLIP = [(0, 0), (2, -1), (-1, 2), (1, 1), (-2, -1), (0, 2), (2, 1), (-1, -2)]


def pose(i): return i // 2 * 2 + 1          # on twos


# making steps. drums printed; dots: screened; slip: pink off register; press: grain, uneven ink, paper
def st(n, **kw):
    return dict(dict(drums=(0,) if n < 3 else (1,) if n == 3 else (0, 1), dots=n >= 2, slip=n >= 5, press=n >= 7), **kw)


STEPS = {'1': st(1), '2': st(2), '3': st(3), '4': st(4), '5': st(5), '6a': st(6, t=2.3), '6b': st(6, t=2.433), '7': st(7)}


def render(t, step=None):
    step = step or st(7)
    s = placed(t)
    scr, grain, paper = texture()
    base = np.array([243, 237, 222], np.float32) / 255
    out = base * np.ones((H, W, 3), np.float32)
    if step['press']: out = out * (1 + paper)[..., None]
    # finer dots on the man's face, moving with his head
    yy, xx = np.ogrid[0:H, 0:W]
    k = s['shock']
    face = np.hypot((xx - 324 - 10 * s['hturn'] - 20 * s['hturn']) / 150, (yy - 655 + 14 * k - 10) / 188) < 1
    jx, jy = SLIP[(round(t * 30) // 2 - 34) % len(SLIP)]
    for which in step['drums']:
        d = plate(s, which)
        if step['dots']:
            fine_scr = FINE[which]
            thr = np.where(face, fine_scr, scr[which])
            tone = np.clip((d - thr) * np.where(face, 4.0, 5.5) + .5, 0, 1)
            a = np.where(d > .94, 1.0, np.where(d < .025, 0.0, tone)).astype(np.float32)
        else:
            a = d.astype(np.float32)
        fine, mid, broad = grain[which]
        if step['press']:
            a = a * np.clip(.93 + (broad - .5) * .22 + (mid - .5) * .16, 0, 1)      # the drum never lays ink evenly
            a = a * (1 - np.clip((fine - .70) * 2.6, 0, .6))                         # pinholes
            a += ((fine > .93) & (a < .1)) * .25 * (.4 if which else 1) * (d > 0)
        if which == 1 and step['slip']:                                              # pink drum lands a little off
            im = Image.fromarray((a * 255).astype(np.uint8)).rotate(.22, Image.BICUBIC, translate=(7 + jx, -6 + jy))
            a = np.asarray(im, np.float32) / 255
        out = out * (1 - a[..., None] * (1 - INKS[which]))
    return Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    run(render, STEPS, pose)
