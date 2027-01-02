"""1930 rubber hose, black and white. python3 draw.py --t 2.3 --out still.png"""
import math, random, re
from lib import *
import story
from story import state, drops, splash, run, DESK_Y, EDGE, CAT_DX

story.EASE = 'snap'
K, W, INK = '#0d0c0b', '#f4f0e4', '#0d0c0b'


import sys
NAME = 'Cartoon from 1930'
SAY = 'Black and white with bendy arms and a bouncy beat, good for silly stories with music.'
LIKE = 433
# one row per making step, in order: (key, title, line, what, why, right, second in sample.mp4)
STEPS = [
    ('lines', 'Draw the ink lines', 'Every shape as one black outline.', 'The man, the cat, the desk and the cup are drawn as round outlines, with arms like bendy tubes.', 'Round shapes without corners read at once and feel friendly.', 'Right when each arm and tail bends in one smooth curve, with no elbow.', None),
    ('tones', 'Fill black and white', 'Only black, white and a few greys.', 'The shapes are filled with deep black, clean white and two or three greys, with the stripes of the cat and a small shine on the black.', 'Strong black against white keeps the faces easy to see.', 'Right when the man and the cat stand apart even when tiny.', None),
    ('faces', 'Cut the pie eyes', 'Each black eye gets a missing slice.', 'Eyes with a wedge cut out, button noses, mouths and a few shock marks are added.', 'The slice in the eye shows where each one looks, and it says old cartoon at once.', 'Right when both eye slices sit on the same side. At first our man looked like a mouse, until he got a full cap of hair and a small light nose.', None),
    ('room', 'Paint a soft room', 'A blurry grey room sits behind.', 'A wall, a window and a floor are painted softly in pale greys, with a soft shadow under the things on the desk.', 'A soft back makes the sharp black figures jump forward.', 'Right when you feel the room but do not look at it.', None),
    ('bounce', 'Make it all bounce', 'Everyone dips and rises to a beat.', 'The man and the cat squash and stretch on a steady beat, and each pose of the beat is held for a moment.', 'The bounce keeps even a quiet moment alive, like moving to music.', 'Right when the desk stays put while the man and the cat dip and rise.', 0.5),
    ('wear', 'Add dust and scratches', 'Specks, hairs, scratches and grain.', 'Old film damage is laid over the picture. It changes every other picture and the whole frame weaves very slightly.', 'It feels like a real old film being shown.', 'Right when you notice the damage but still see every face.', 1.5),
    ('dim', 'Darken the corners', 'A dim edge and a soft flicker.', 'The corners are shaded and the light rises and falls very slightly.', 'The eye is pulled to the middle, where the cup is.', 'Right when the middle glows as if under a lamp.', None),
]
# steps that need more than one picture: (letter, second, caption)
PICS = {'bounce': [('a', 0.5, 'Dipped down'), ('b', 0.8, 'Sprung back up')]}
STEP = len(STEPS)


def on(key):
    return STEP >= 1 + [r[0] for r in STEPS].index(key)


def hose(d, w, col=K, shine=True):
    o = line(d, col, w)
    if shine: o += line(d, '#fff', w * .13, 'opacity=".28" transform="translate(-%d -%d)"' % (w * .2, w * .22))
    return o


def pie(x, y, rx, ry, look=(0, 0), lid=0, cut=-38, face=W):
    """white eye with a black pupil that has a wedge cut out of it"""
    o = path(ell(x, y, rx, ry), W, INK, 8)
    px, py = x + look[0] * rx * .36, y + look[1] * ry * .34
    prx, pry = rx * .58, ry * .6
    a, b = math.radians(cut - 24), math.radians(cut + 24)
    wedge = f'M{px} {py}L{px+math.cos(a)*90} {py+math.sin(a)*90}L{px+math.cos(b)*90} {py+math.sin(b)*90}Z'
    inner = path(ell(px, py, prx, pry), K) + path(wedge, W)
    if lid > 0:
        yy = y - ry + 2 * ry * lid * .8
        inner += path(f'M{x-rx-9} {y-ry-9}H{x+rx+9}V{yy}Q{x} {yy+14} {x-rx-9} {yy}Z', face, INK, 9)
    return o + clipped(ell(x, y, rx, ry), inner) + line(ell(x, y, rx, ry), INK, 8)


def twos(t):
    n = int(round(t * 30))
    return max(0, (n + 1) // 2 * 2 - 1) / 30


def phase(t):
    """the bounce has four poses, each held for four pictures"""
    return (int(round(t * 30)) + 1) // 4 * math.pi / 2


def pose(t):
    s = state(t)
    s['bob'] = 0                  # the beat does the bobbing
    if t > 3.0:                   # one slow, clear blink, then a wide smug grin
        s['lid'] = story.keys(t, (3.0, .48), (3.12, 1), (3.55, 1), (3.68, .5))
        s['pleased'] = story.keys(t, (3.0, 1), (3.2, 1.5))
    return s


def beat(t, lag=0):
    """squash and stretch about the desk line, twice a second"""
    if not on('bounce'): return ''
    k = .035 * math.cos(phase(t))
    return f'translate(0 {DESK_Y}) scale({1 + k * .6:.4f} {1 - k:.4f}) translate(0 {-DESK_Y})'


def room(t):
    o = [rect(-60, -60, 1200, 2040, '#a9a59a')]
    b = blur(7)
    bg = []
    for x in range(-20, 1140, 120):
        bg.append(line(f'M{x} -40V1240', '#b6b2a6', 34))
        for y in range(70 + (x // 120 % 2) * 90, 1200, 180):
            bg.append(path(ell(x + 60, y, 13, 13), '#918d83') + ''.join(path(ell(x+60+24*math.cos(a), y+24*math.sin(a), 9, 9), '#bcb8ac') for a in (0, 1.57, 3.14, 4.71)))
    # window with painted soft clouds
    bg.append(path('M640 250Q800 215 985 252L975 690Q810 670 655 694Z', '#d9d5c8', '#55524b', 26))
    win = rect(660, 270, 300, 400, grad([(0, '#c4c0b4', 1), (1, '#ebe7da', 1)]))
    for cx, cy, r in ((720, 420, 55), (775, 390, 72), (840, 425, 52), (900, 560, 48), (940, 540, 62)):
        win += path(ell(cx, cy, r, r * .8), '#f6f3e8')
    win += path('M650 620Q740 520 830 600T990 590V690H650Z', '#8f8b81')
    bg.append(clipped('M664 272Q800 250 962 274L956 660Q810 646 668 664Z', win))
    bg.append(line('M812 258Q800 460 816 674M660 458Q810 440 968 462', '#d9d5c8', 22))
    # curtains and a framed picture
    for d in ('M600 225Q700 250 690 300Q640 470 668 700Q610 705 580 690Q615 450 600 225Z', 'M1030 225Q930 250 945 300Q985 470 962 700Q1020 705 1060 690Q1015 450 1030 225Z'):
        bg.append(path(d, '#6f6b62'))
    bg.append(line('M570 222H1070', '#4e4b44', 20))
    bg.append(g(rect(-80, -62, 160, 124, '#6d6960', 8) + rect(-62, -45, 124, 90, '#cbc7ba') + path('M-62 45L-10 -20L22 20L40 0L62 45Z', '#8d897f'), 'translate(150 250) rotate(-5)'))
    o.append(g(''.join(bg), '', b))
    o.append(rect(-60, DESK_Y + 120, 1200, 800, '#8b877d'))
    o.append(g(''.join(line(f'M{540+(x-540)*.55} {DESK_Y+120}L{x*1.5-270} 1980', '#6e6a62', 9) for x in range(-200, 1300, 170))
               + line(f'M-60 {DESK_Y+120}H1140', '#55524b', 16), '', blur(3)))
    o.append(path(ell(440, 1790, 560, 60), '#3f3c37', extra='opacity=".4" ' + blur(22)))
    return ''.join(o)


def person(s):
    k = s['shock']; b = s['bob'] * 2.2
    o = []
    # hose arms, no elbows, ending behind the laptop
    o.append(hose(f'M232 {910+b}C130 {900} 30 990 48 1060C60 1130 110 1150 170 1140', 40))
    o.append(hose(f'M412 {910+b}C520 {900} 570 1060 420 1140', 40))
    body = f'M268 {852+b}C180 {870+b} 158 1010 150 1240H500C492 1010 468 {870+b} 380 {852+b}Z'
    o.append(path(body, '#4b4843', INK, 12) + clipped(body, path(f'M360 850C470 900 500 1080 500 1250H400Z', '#2c2a27')))
    for y in (940, 1010): o.append(path(ell(452, y, 17, 20), W, INK, 7))
    neck = f'M292 {790+b}H356L362 {884+b}Q324 {902+b} 286 {884+b}Z'
    o.append(path(neck, W, INK, 10))
    o.append(path(f'M236 {862+b}Q282 {848+b} 322 {892+b}Q362 {848+b} 410 {862+b}Q390 {922+b} 322 {894+b}Q254 {922+b} 236 {862+b}Z', W, INK, 10))
    h = []
    for sd in (-1, 1):
        h.append(path(ell(sd * 170, 34, 30, 40), W, INK, 11) + line(f'M{sd*168} 20q{sd*16} 14 0 30', INK, 7))
    face = 'M-168 -40C-168 -212 168 -212 168 -40C176 90 112 178 0 178C-112 178 -176 90 -168 -40Z'
    h.append(path(face, W, INK, 11))
    tx, ty = 18 * s['hturn'], 14 * (s['hdown'] - .55)
    f = []
    up = 26 * k
    for sd in (-1, 1):
        if on('faces'): f.append(pie(sd * 58, -34, 42 + 4 * k, 66 + 12 * k, (s['lx'], s['ly'])))
        f.append(line(f'M{sd*104} {-108-up}Q{sd*62} {-140-up*1.4} {sd*24} {-112-up*.7}', INK, 15))
        for i in range(3): f.append(line(f'M{sd*(108+i*17)} {62+i*2}l{sd*-8} 20', '#77736a', 7))
    f.append(path(ell(0, 38, 27, 22), W, INK, 9) + path(ell(-8, 30, 7, 5), '#fff'))
    if k < .2:
        f.append(line('M-86 92Q0 168 86 92M-100 104l24 -26M100 104l-24 -26', INK, 13))
    else:
        rx, ry = 32 + 24 * k, 10 + 48 * k
        d = ell(0, 124, rx, ry)
        f.append(path(d, K, INK, 12) + clipped(d, path(ell(0, 124 + ry, rx * .85, ry * .6), '#9b968b')))
    if on('faces'): h.append(g(''.join(f), f'translate({tx:.1f} {ty:.1f})'))
    hair = ('M-174 -10C-204 -150 -118 -222 -22 -220C0 -262 60 -282 108 -262C82 -254 74 -238 78 -222C150 -200 196 -130 174 -10'
            'L150 -20C148 -60 138 -88 120 -104C60 -92 -50 -96 -120 -112C-140 -88 -150 -56 -150 -14Z')
    h[-1] += path(hair, K, INK, 8) + line('M-132 -150Q-90 -196 -20 -196M10 -232q24 -24 56 -26', '#fff', 11, 'opacity=".5"')
    o.append(g(''.join(h), f'translate({324+10*s["hturn"]:.1f} {668+b-22*k:.1f}) rotate({3*k+6*s["hturn"]:.2f} 0 180)'))
    return ''.join(o)


def laptop():
    lid = 'M76 1004Q72 976 104 972Q262 954 424 972Q456 976 456 1004L478 1226H100Z'
    return (path(lid, '#cfcbbe', INK, 13) + clipped(lid, path('M380 940L490 940L500 1240H420Z', '#8f8b81') + path('M130 940H180L150 1240H100Z', '#fff'))
            + path(ell(278, 1095, 40, 40), '#77736a', INK, 9) + path(ell(266, 1083, 10, 10), '#fff')
            + rect(86, 1216, 412, 30, '#8f8b81', 15, f'stroke="{INK}" stroke-width="12"'))


def desk():
    o = []
    for x, bend in ((80, -46), (EDGE - 120, 40)):
        d = f'M{x} 1300C{x+bend} 1440 {x-bend} 1560 {x+bend*.3} 1762'
        o.append(line(d, INK, 62) + line(d, '#5d5a53', 40) + path(ell(x + bend * .3, 1776, 50, 28), K))
    top = f'M-80 {DESK_Y}H{EDGE}Q{EDGE+28} {DESK_Y+6} {EDGE+6} {DESK_Y+36}L{EDGE-14} {DESK_Y+100}Q420 {DESK_Y+128} -80 {DESK_Y+100}Z'
    o.append(path(top, '#6b675f', INK, 14))
    o.append(clipped(top, rect(-90, DESK_Y, 1000, 30, '#c9c5b8')))
    o.append(line(f'M-80 {DESK_Y+32}H{EDGE+4}', INK, 9) + line('M40 1310q80 14 170 2M520 1320q70 10 150 -4M300 1334h60', '#3f3c37', 8))
    return ''.join(o)


FUR, STRIPE, PALE = '#8d887d', '#3b3833', '#eeeade'


def cat(s, t):
    o = []
    bounce = 9 * math.cos(phase(t)) if on('bounce') else 0
    tail = f'M540 1214C470 1236 400 1216 430 1150C458 1100 520 {1070+bounce*3} 486 {1034+bounce*3}'
    o.append(line(tail, INK, 52) + line(tail, FUR, 36) + line(tail, STRIPE, 36, 'stroke-dasharray="22 40" opacity=".9"')
             + path(ell(486, 1036 + bounce * 3, 20, 22), PALE, INK, 7))
    body = f'M512 1232C470 1150 540 1070 558 {990+bounce}H680C700 1070 770 1150 732 1232C680 1256 560 1256 512 1232Z'
    o.append(path(body, FUR, INK, 10))
    o.append(clipped(body, line('M480 1090q50 4 78 34M486 1150q44 0 70 26M760 1090q-50 4 -76 34M756 1150q-44 0 -68 26', STRIPE, 22)))
    o.append(path(ell(626, 1140, 54, 84), PALE))
    for x in (536, 720): o.append(path(ell(x, 1230, 60, 27), FUR, INK, 9))
    o.append(line('M606 1100Q566 1150 590 1200', INK, 52) + line('M606 1100Q566 1150 590 1200', FUR, 36))
    o.append(glove(594, 1210, 70, .9))
    h = []
    for sd in (-1, 1):
        h.append(path(f'M{sd*132} -30Q{sd*152} -130 {sd*122} -172Q{sd*66} -148 {sd*30} -96Z', FUR, INK, 11))
        h.append(path(f'M{sd*112} -74Q{sd*124} -122 {sd*110} -144Q{sd*84} -128 {sd*66} -104Z', PALE))
    head = 'M0 -106C86 -108 140 -60 142 2L168 22L142 34C134 84 78 112 0 112C-78 112 -134 84 -142 34L-168 22L-142 2C-140 -60 -86 -108 0 -106Z'
    h.append(path(head, FUR, INK, 11))
    h.append(clipped(head, line('M0 -112v40M-38 -108l8 36M38 -108l-8 36M-170 0l52 10M-166 40l50 0M170 0l-52 10M166 40l-50 0', STRIPE, 17)))
    m = min(1, s['pleased'])
    wide = max(0, s['pleased'] - 1) * 2
    f = [path(ell(-30, 52, 42, 34), PALE) + path(ell(30, 52, 42, 34), PALE) + path(ell(0, 82, 38, 24), PALE)]
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 52
        if lid > .93:
            f.append(line(f'M{x-42} -10Q{x} -66 {x+42} -10', INK, 18))
        else:
            f.append(pie(x, -30, 35, 48, (s['turn'], .1), lid=lid, face=FUR))
    f.append(path('M-18 30Q0 20 18 30L0 50Z', K, INK, 7))
    f.append(line(f'M0 50v14M{-46-14*m-16*wide} {60-12*m-8*wide}Q{-24} {92+8*m+14*wide} 0 64Q24 {92+8*m+14*wide} {46+14*m+16*wide} {60-12*m-8*wide}', INK, 10))
    if on('faces'): h.append(g(''.join(f), f'translate({16*s["turn"]:.1f} 0)'))
    h.append(line('M-92 46l-96 -14M-90 66l-92 14M92 46l96 -14M90 66l92 14', INK, 6))
    tilt = 7 * s['turn'] + 2 - 9 * max(0, min(1, (t - 3.0) * 6))
    lift = -16 * max(0, math.sin(min(1, max(0, (t - 3.05) / .6)) * math.pi))
    o.append(g(''.join(h), f'translate({622+8*s["turn"]:.1f} {894+bounce+lift:.1f}) rotate({tilt:.2f} 0 100)'))
    return ''.join(o)


def glove(x, y, ang, k=1.0):
    """a fat three-finger white glove with a flared cuff, fingers pointing along +x before turning"""
    o = [path('M-46 -26L-12 -20V20L-46 26Q-34 0 -46 -26Z', W, INK, 9)]
    shapes = [ell(8, 0, 28, 30), ell(34, -20, 25, 13), ell(40, 3, 26, 13), ell(33, 24, 23, 12), ell(6, -32, 12, 19)]
    o += [path(d, INK, INK, 17) for d in shapes] + [path(d, W) for d in shapes]
    o.append(line('M22 -9h30M22 13h28M-6 -12h18M-7 0h20M-6 12h18', INK, 5))
    return g(''.join(o), f'translate({x:.1f} {y:.1f}) rotate({ang:.1f}) scale({k})')


def paw(s):
    px, py = s['px'], s['py']
    sx, sy = 668 + CAT_DX, 1060
    mx, my = (sx + px) / 2, max(sy, py) + 60 - 30 * min(1, (px - sx) / 190)
    d = f'M{sx} {sy}Q{mx:.0f} {my:.0f} {px-34:.0f} {py:.0f}'
    ang = math.degrees(math.atan2(py - my, px - 34 - mx)) * .6
    return line(d, INK, 54) + line(d, FUR, 38) + line(d, STRIPE, 38, 'stroke-dasharray="18 44"') + glove(px - 4, py, ang, 1.08)


def cup(s):
    body = 'M-68 -84H68L58 62Q54 88 0 90Q-54 88 -58 62Z'
    o = [line('M62 -46C142 -62 138 54 52 40', INK, 40) + line('M62 -46C142 -62 138 54 52 40', W, 16), path(body, W, INK, 13),
         clipped(body, path('M30 -100H90V100H20Z', '#bdb9ad') + rect(-80, -34, 160, 40, K) + rect(-80, 20, 160, 12, K)),
         path(ell(0, -82, 70, 20), '#d9d5c8', INK, 11), path(ell(0, -80, 52, 11), K), line('M-46 -60L-42 -44M-40 40L-38 60', '#fff', 11)]
    return g(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    u = s['spill']
    if u is None: return ''
    o = []
    d = splash(s, loose=True)
    if d: o.append(path(d, K, INK, 7) + clipped(d, line(f'M{s["cx"]+6:.0f} {s["cy"]-118:.0f}q-76 -36 -66 -104', '#fff', 13)))
    for x, y, sz, a in drops(s):
        r = sz * 1.15
        o.append(g(path(f'M0 {-r*1.7}C{r*.5} {-r*.7} {r} {-r*.2} {r} {r*.25}A{r} {r} 0 0 1 {-r} {r*.25}C{-r} {-r*.2} {-r*.5} {-r*.7} 0 {-r*1.7}Z', K)
                   + path(ell(-r * .36, r * .2, r * .2, r * .3), '#fff'), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def marks(s):
    m = s['mark']
    if m < .05: return ''
    o = line('M512 520l52 -46M546 596l66 -18M478 452l22 -62', INK, 16)
    o += line('M962 1012q40 24 44 72M990 976q58 34 62 104M792 1286q-16 34 -2 70', INK, 12)
    return g(o, '', f'opacity="{min(1, m):.2f}"')


def film(n):
    """dust and scratches held for two pictures, fine grain, a slow faint flicker; all fixed by the picture number"""
    r = random.Random(1000 + (n + 1) // 2)
    o = []
    for i in range(30):
        x, y = r.uniform(0, 1080), r.uniform(0, 1920)
        o.append(path(ell(x, y, r.uniform(1, 5), r.uniform(1, 5)), r.choice((K, K, W)), extra=f'opacity="{r.uniform(.4,.85):.2f}"'))
    for i in range(3):
        x, y = r.uniform(0, 1080), r.uniform(0, 1700)
        o.append(line(f'M{x:.0f} {y:.0f}q{r.uniform(-60,60):.0f} {r.uniform(-20,60):.0f} {r.uniform(-40,40):.0f} {r.uniform(20,120):.0f}', K, 2, 'opacity=".55"'))
    for i in range(2):
        x = r.uniform(30, 1050)
        o.append(line(f'M{x:.0f} 0L{x+r.uniform(-8,8):.0f} 1920', W, r.uniform(1.2, 2.2), f'opacity=".22" stroke-dasharray="{r.uniform(80,500):.0f} {r.uniform(60,400):.0f}"'))
    if on('dim'): o.append(rect(0, 0, 1080, 1920, radial([(0, '#000', 0), (.55, '#000', 0), (1, '#000', .72)], r=.72)))
    # a smooth breath in the light, over many pictures (joins up at the loop)
    flick = .004 + .004 * (.7 * math.sin(n / 120 * math.tau * 5) + .3 * math.sin(n / 120 * math.tau * 9))
    if on('dim'): o.append(rect(0, 0, 1080, 1920, K, extra=f'opacity="{flick:.4f}"'))
    DEFS.append(f'<filter id="grain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="{(n + 1) // 2 % 97 + 1}"/>'
                '<feColorMatrix type="saturate" values="0"/></filter>')
    o.append(rect(0, 0, 1080, 1920, '#888', extra='filter="url(#grain)" opacity=".14" style="mix-blend-mode:overlay"'))
    return ''.join(o)


def figures(t):
    s = pose(t)
    man = g(person(s), beat(t))
    puss = g(g(cat(s, t), f'translate({CAT_DX} 0)') + paw(s), beat(t, .1))
    return man + laptop() + puss + cup(s) + coffee(s) + (marks(s) if on('faces') else '')


def sheen(s, t):
    """a small smug twinkle beside the cat at the end"""
    a = story.keys(t, (3.15, 0), (3.3, 1), (3.75, 1), (3.95, 0))
    if a <= 0: return ''
    return g(line('M0 -44Q0 0 44 0Q0 0 0 44Q0 0 -44 0Q0 0 0 -44', W, 14) + line('M0 -44Q0 0 44 0Q0 0 0 44Q0 0 -44 0Q0 0 0 -44', INK, 5), f'translate(800 790) scale({a:.2f})')


def picture(t):
    reset()
    n = int(round(t * 30))
    tt = twos(t)
    s = pose(tt)
    figs = desk() + figures(tt)
    paper = rect(-60, -60, 1200, 2040, '#d9d5c8')
    if STEP == 1:
        return svg(paper + outline(re.sub(r'<path[^>]*opacity=[^>]*/>', '', figs), '#f4f0e4', INK, 7))
    contact = path(ell(290, DESK_Y + 8, 250, 14), K, extra='opacity=".35"') + path(ell(600, DESK_Y + 8, 160, 14), K, extra='opacity=".35"')
    back = room(tt) + desk() + contact if on('room') else paper + desk()
    body = back + figures(tt) + sheen(s, tt)
    k = (n + 1) // 4           # the frame weaves a pixel or two, every fourth picture
    wx, wy = 1.2 * math.sin(k * 1.7), 1.6 * math.sin(k * 1.13)
    if not on('wear'):
        return svg(body)
    return svg(g(body, f'translate({wx:.1f} {wy:.1f}) translate(540 960) scale(1.015) translate(-540 -960)') + film(n))


def write_steps_json():
    import json
    out = {'name': NAME, 'say': SAY, 'like': [LIKE], 'steps': []}
    for n, (key, title, line_, what, why, right, at) in enumerate(STEPS, 1):
        d = {'title': title, 'line': line_, 'what': what, 'why': why, 'right': right}
        if at is not None: d['at'] = at
        if key in PICS: d['pics'] = [{'file': f'step-{n}{x}.png', 'say': say} for x, _, say in PICS[key]]
        out['steps'].append(d)
    with open('steps.json', 'w') as f: json.dump(out, f, indent=1)


def step_pictures():
    import subprocess
    for n, row in enumerate(STEPS, 1):
        for x, t, _ in PICS.get(row[0], [('', 2.3, '')]):
            subprocess.run([sys.executable, __file__, '--step', str(n), '--t', str(t), '--out', f'step-{n}{x}.png'], check=True)


if __name__ == '__main__':
    if '--steps-json' in sys.argv:
        write_steps_json(); sys.exit()
    if '--step-pictures' in sys.argv:
        step_pictures(); sys.exit()
    if '--step' in sys.argv:          # 1 .. len(STEPS): the picture as it stands after that making step
        i = sys.argv.index('--step'); STEP = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
    run(picture)
