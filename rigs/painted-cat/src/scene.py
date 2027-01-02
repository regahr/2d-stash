"""The Cat Decides: the desk scene as one still, in any theme. Own shapes, painted with the sample's brush (paint.py)."""
import math, random, sys
from dataclasses import dataclass, field
import skia as sk
import paint as B
from light import Light
from kit import (H, W, Clip, G, P, c4, circle, fill, finish, glow, limb, line, minus, mix, moved, oval, poly, rect, smooth, union, wash)
from paint import brush, fur, haloed, soft, solid, tufts

@dataclass
class Theme:
    L: Light
    sky: list
    orb: str = '#fffbe4'
    orbglow: str = '#ffd070'
    wall: list = field(default_factory=list)
    air: str = '#ff9f45'; air_a: float = .74
    beam: float = 1.0; beamc: tuple = ('#ffd68a', '#ffb055', '#ff9040')
    lamp: float = 0.0
    hill: str = '#59304a'; roof: str = '#8e4a5c'; lights: str = '#ffe29a'
    curtain: str = '#a8503c'; desk: str = '#9a5c38'; jumper: str = '#d9962f'; hair: str = '#3a2028'
    cat: str = '#ee8a2e'; stripe: str = '#b4501c'; cover: str = '#2f7a78'; shade: str = '#2f8a72'
    tint: tuple = ('#ffb060', .12, '#1a0a28', .30)
    vig: float = .55
    lid: float = .46

T = None
def use(t):
    global T
    T = t
    B.L, B.TO = t.L, t.L.to
    B.ORANGE, B.STRIPE = t.cat, t.stripe

WIN = (690, 232, 300, 400)

def sky(c):
    x, y, w, h = WIN
    with Clip(c, rect(x, y, w, h)):
        wash(c, (x, y, w, h), [(p, q, 1) for p, q in T.sky])
        ox, oy = x + 196, y + 196
        glow(c, ox, oy, 240, T.orbglow, .9, inner='#ffffff')
        fill(c, circle(ox, oy, 42), T.orb)
        a, b = mix(T.sky[1][1], T.orbglow, .35), mix(T.sky[0][1], T.sky[1][1], .5)
        for cx, cy, rx, ry, col in [(40, 74, 110, 20, a), (130, 60, 80, 25, a), (262, 120, 120, 22, b), (70, 190, 100, 16, a)]:
            fill(c, union(oval(x+cx, y+cy, rx, ry), oval(x+cx-rx*.2, y+cy-ry*.7, rx*.5, ry)), col, .9)
        fill(c, poly([(x-9, y+h), (x-9, y+318), (x+30, y+318), (x+30, y+290), (x+76, y+260), (x+120, y+290), (x+120, y+338), (x+176, y+338),
                      (x+176, y+300), (x+240, y+300), (x+240, y+346), (x+310, y+310), (x+310, y+h)]), T.roof)
        for a_, b_ in [(50, 306), (84, 306), (196, 318), (216, 318), (266, 350)]:
            fill(c, rect(x+a_, y+b_, 12, 16), T.lights)
        fill(c, union(circle(x+4, y+388, 58), circle(x+70, y+406, 44), circle(x+290, y+400, 60)), T.hill)

def wall(c):
    wash(c, (0, 0, W, H), [(p, q, 1) for p, q in T.wall])
    glow(c, 830, 430, 800, T.air, T.air_a)
    if T.lamp:
        glow(c, 190, 980, 720, '#ffb65a', T.lamp * .75)
    B.dabs(c)

def frame(c):
    x, y, w, h = WIN
    outer = rect(x-26, y-26, w+52, h+52, 8)
    fr = union(minus(outer, rect(x, y, w, h)), rect(x+w/2-9, y, 18, h), rect(x, y+h/2-8, w, 16))
    solid(c, fr, '#8a5a44', deep=6, rim_w=4, seed=2, strokes=60, core=False)
    solid(c, rect(x-44, y+h+22, w+88, 26, 6), '#9a6648', deep=9, seed=3, strokes=30)
    cur = smooth([(1000, 150), (1150, 150), (1170, 760), (1150, 1120), (1010, 1110), (1046, 860), (996, 620), (1020, 380)], k=.7)
    soft(c, moved(cur, -24, 16), '#1a0a18', .4, 22)
    solid(c, cur, T.curtain, deep=30, rim_w=7, seed=30, strokes=100)
    solid(c, rect(620, 168, 560, 14, 7), '#5a3a30', deep=4, rim_w=3, seed=31, strokes=0)

HAND = sk.Typeface('Marker Felt', sk.FontStyle.Bold())
def words(c, s, x, y, size, col, a=1, w=None):
    f = sk.Font(HAND, size)
    if w: f.setSize(size * w / f.measureText(s))
    c.drawString(s, x - f.measureText(s) / 2, y, f, sk.Paint(AntiAlias=True, Color4f=c4(col, a)))

def sheet(c, days='14'):
    if days is None: return
    with G(c, 210, 372, 1, -3):
        p = rect(-140, -152, 280, 310, 4)
        soft(c, moved(p, -12, 18), '#12060f', .5, 12)
        solid(c, p, '#f6ead0', deep=8, rim_w=4, seed=8, strokes=40, core=False)
        fill(c, p, mix(B.L.lit('#f6ead0'), B.L.shade('#f6ead0'), .15), .8)
        fill(c, rect(-44, -172, 88, 34), '#e8c878', .8)
        words(c, 'EXAM', 0, -52, 92, '#b8322a', w=216)
        words(c, days, 0, 78, 138, '#35242c')
        words(c, 'DAY' if days == '1' else 'DAYS', 0, 134, 50, '#35242c')

def woman(c, look=(-.25, .9), worry=1.0, shock=0.0, coat=False, happy=0.0, at=(0, 0, 0), lids=0.0, sure=0.0, puff=0.0, head_only=False, mouth=0.0):
    with G(c, 505+at[0], 1130+at[1], 1, at[2]):
        c.translate(-505, -1130); _woman(c, look, worry, shock, coat, happy, lids, sure, puff, head_only, mouth)

def _woman(c, look, worry, shock, coat, happy, lids, sure, puff, head_only=False, mouth=0.0):
    """Behind the desk, arms down. She looks at the cat."""
    hx, hy, skin = 505, 730, '#eab08c'
    d = .0
    torso = smooth([(hx-44, 900), (hx+44, 900), (hx+118, 926), (hx+206, 990), (hx+240, 1110), (hx+250, 1330), (hx-250, 1330), (hx-240, 1110), (hx-206, 990), (hx-118, 926)], k=.8)
    neck = smooth([(hx-40, hy+70), (hx+40, hy+70), (hx+44, 896), (hx+30, 930), (hx-30, 930), (hx-44, 896)], k=.5)
    face = smooth([(hx, hy-140), (hx+72, hy-126), (hx+114, hy-70), (hx+120, hy+4), (hx+102, hy+68), (hx+58, hy+116), (hx, hy+134), (hx-58, hy+116), (hx-102, hy+68), (hx-120, hy+4), (hx-114, hy-70), (hx-72, hy-126)], k=.5)
    back = smooth([(hx, hy-188), (hx+78, hy-174), (hx+132, hy-122), (hx+148, hy-50), (hx+134, hy+24), (hx+96, hy+70), (hx-96, hy+70), (hx-134, hy+24), (hx-148, hy-50), (hx-132, hy-122), (hx-78, hy-174)], k=.5)
    bun = smooth([(hx+10, hy-296), (hx+66, hy-280), (hx+94, hy-232), (hx+80, hy-182), (hx+30, hy-156), (hx-30, hy-160), (hx-70, hy-190), (hx-76, hy-240), (hx-42, hy-284)], k=.5)
    ears = union(oval(hx-122, hy+14, 20, 29), oval(hx+122, hy+14, 20, 29))
    haloed(c, union(back, bun) if head_only else union(torso, back, bun), .55, 22)
    solid(c, bun, T.hair, deep=18, rim_w=6, seed=59, strokes=40)
    line(c, P(f'M{hx-54} {hy-214} q56 -50 122 -16'), mix(T.hair, '#c07c50', .5), 9, .7)
    line(c, P(f'M{hx-44} {hy-184} q58 -36 110 -4'), mix(T.hair, '#c07c50', .35), 7, .6)
    solid(c, back, mix(T.hair, '#12060f', .35), deep=18, rim_w=6, seed=58, strokes=0)
    solid(c, ears, '#d59470', deep=9, rim_w=4, seed=57, strokes=0)
    if not head_only:
        solid(c, torso, T.jumper, deep=30, rim_w=7, seed=61, strokes=180)
        with Clip(c, torso):
            for k in (-1, 1):
                f = P(f'M{hx+k*120} 1000 Q{hx+k*160} 1100 {hx+k*140} 1200')
                line(c, f, B.L.shade(T.jumper), 15, .7, blur=4)
        if coat:
            for k in (-1, 1):
                side = smooth([(hx+k*60, 900), (hx+k*126, 922), (hx+k*224, 990), (hx+k*262, 1110), (hx+k*272, 1330), (hx+k*70, 1330), (hx+k*62, 1120)], k=.5)
                solid(c, side, '#c98a4a', deep=24, rim_w=6, seed=67, strokes=90)
                lap = poly([(hx+k*56, 900), (hx+k*130, 930), (hx+k*118, 1010), (hx+k*140, 1030), (hx+k*66, 1150)])
                solid(c, lap, '#b87838', deep=10, rim_w=4, seed=68, strokes=20)
        solid(c, neck, '#d29474', deep=16, rim=False, seed=60, strokes=0)
        with Clip(c, neck):
            soft(c, moved(face, -6, 22), '#4a1c2c', .55, 7)
        roll = smooth([(hx-66, 896), (hx, 926), (hx+66, 896), (hx+74, 926), (hx, 966), (hx-74, 926)], k=.8)
        solid(c, roll, T.jumper, deep=9, rim_w=5, seed=62, strokes=20)
    lit, dark = B.L.lit(skin), mix(B.L.shade(skin), B.L.lit(skin), .25)
    fill(c, face, lit)
    with Clip(c, face):
        s = 1 if B.L.to[0] < 0 else -1
        half = smooth([(hx-s*200, hy-200), (hx-s*34, hy-120), (hx-s*62, hy-20), (hx-s*40, hy+44), (hx-s*58, hy+90), (hx-s*4, hy+150), (hx-s*200, hy+190)], k=.7)
        soft(c, half, dark, .7, 9)
        for ex in (-70, 70):
            soft(c, oval(hx+ex, hy+52, 27, 16), '#d8503c', .32, 10)
        soft(c, moved(oval(hx, hy-130, 140, 60), 0, 14), '#5a2430', .35, 9)
    fill(c, minus(face, moved(face, B.L.to[0]*7, B.L.to[1]*7)), B.L.rim, .85)
    gx, gy = look[0]*10, look[1]*10
    for ex in (-50, 50):
        x, y, rx, ry = hx+ex, hy+4, 27+3*shock, 27+4*shock
        white = oval(x, y, rx, ry)
        fill(c, white, '#f8ead8')
        with Clip(c, white):
            fill(c, circle(x+gx, y+gy, 15), '#5a3020'); fill(c, circle(x+gx, y+gy, 9), '#1c0c14')
            fill(c, circle(x+gx+5, y+gy-6, 4.5), '#fff8ec')
            soft(c, rect(x-30, y-32, 60, 12), '#8a4a48', .4, 3)
            if lids: fill(c, rect(x-34, y-38, 68, 7+62*lids), mix(lit, dark, .25)); line(c, P(f'M{x-30} {y-31+62*lids} h60'), '#4a2026', 6, .9)
        line(c, P(f'M{x-rx-1} {y-7} C{x-rx*.8} {y-ry*1.35} {x+rx*.8} {y-ry*1.35} {x+rx+1} {y-7}'), '#4a2026', 6, .9)
        k = 1 if ex > 0 else -1
        brow = limb([(x-k*26, hy-58-10*worry-16*shock), (x+k*2, hy-57-16*shock), (x+k*30, hy-45+4*worry-16*shock)], [6, 6.5, 4])
        fill(c, brow, mix(T.hair, '#1c0c14', .3))
        line(c, circle(x, y+1, 40), '#2a1a24', 6, .95)
        line(c, P(f'M{x-22} {y-24} q12 -10 28 -8'), '#fff6e0', 4, .6)
    line(c, P(f'M{hx-10} {hy} q10 -8 20 0'), '#2a1a24', 6)
    fill(c, smooth([(hx+2, hy+26), (hx-11, hy+48), (hx+3, hy+55), (hx+13, hy+49)], k=.9), dark, .8, blur=1.5)
    if mouth > .05:
        m = oval(hx, hy+88, 20-5*mouth, 3+15*mouth); fill(c, m, '#54181f')
        with Clip(c, m): fill(c, oval(hx, hy+92+14*mouth, 16, 8), '#b85252')
        line(c, m, '#8a3a34', 4, .9)
    elif happy:
        m = smooth([(hx-40, hy+72), (hx, hy+80), (hx+40, hy+72), (hx+24, hy+104), (hx, hy+112), (hx-24, hy+104)], k=.5)
        fill(c, m, '#54181f')
        with Clip(c, m):
            fill(c, rect(hx-40, hy+66, 80, 20), '#fff6e8'); fill(c, oval(hx, hy+112, 20, 12), '#b85252')
        line(c, m, '#8a3a34', 4, .9)
    elif sure:
        line(c, P(f'M{hx-26} {hy+84} Q{hx+6} {hy+100} {hx+32} {hy+74}'), '#8a3a34', 7)
    elif shock:
        m = oval(hx, hy+90, 15+7*shock, 6+17*shock)
        fill(c, m, '#54181f')
        with Clip(c, m): fill(c, oval(hx, hy+90+22*shock, 20, 11), '#b85252')
        line(c, m, '#a85a4c', 4, .9)
    else:
        line(c, P(f'M{hx-22} {hy+92} Q{hx-4} {hy+78} {hx+24} {hy+89}'), '#8a3a34', 7)
    fringe = smooth([(hx-126, hy+26), (hx-144, hy-40), (hx-134, hy-116), (hx-80, hy-172), (hx, hy-190), (hx+80, hy-172), (hx+134, hy-116), (hx+144, hy-40), (hx+126, hy+26),
                     (hx+116, hy-22), (hx+100, hy-60), (hx+60, hy-86), (hx+22, hy-82), (hx-8, hy-96), (hx-44, hy-82), (hx-96, hy-62), (hx-112, hy-16)], k=.5)
    for d, pts in ((-1, [(-126, -60), (-134, 20), (-128, 92), (-112, 118)]), (1, [(126, -60), (135, 20), (132, 84), (118, 104)])):
        lock = limb([(hx+x, hy+y) for x, y in pts], [17, 13, 9, 2])
        solid(c, lock, T.hair, deep=7, rim_w=3, seed=66, strokes=0)
    solid(c, fringe, T.hair, deep=12, rim=False, seed=64, strokes=50)
    fill(c, minus(minus(fringe, moved(fringe, B.L.to[0]*6, B.L.to[1]*6)), oval(hx, hy, 118, 130)), B.L.rim, .9)
    with Clip(c, fringe):
        for q in (f'M{hx-10} {hy-180} Q{hx+80} {hy-150} {hx+122} {hy-60}', f'M{hx-20} {hy-176} Q{hx-96} {hy-140} {hx-124} {hy-56}'):
            line(c, P(q), mix(T.hair, '#c07c50', .55), 12, .55, blur=2)

def paper(c, x=540, y=1300, r=-3, k=1.0):
    """The PASSED paper, lying on the desk."""
    with G(c, x, y, k, r):
        p = poly([(-250, -140), (250, -140), (310, 150), (-310, 150)])
        soft(c, moved(p, -10, 16), '#1a0410', .5, 10)
        fill(c, p, B.L.lit('#fff6e2')); brush(c, p, 97, 60, 30, 4, 5, .05)
        line(c, poly([(-226, -122), (226, -122), (280, 130), (-280, 130)]), B.L.lit('#e0b048'), 7)
        words(c, 'PASSED', 0, 34, 104, '#2f7a52', w=250)
        line(c, P('M-150 86 h180'), '#6a4a48', 5, .5)
        fill(c, circle(190, 84, 34), '#d8503c'); fill(c, circle(190, 84, 22), '#f0943a')
        line(c, poly([(-250, -139), (250, -139)], False), B.L.rim, 4, .8)

def say(c, who, text, x=540, y=1000, size=92):
    """Cat: big cream letters with a dark edge. Woman: a small bubble with a tail to her head."""
    f = sk.Font(HAND, size if who == 'cat' else size * .78)
    w = f.measureText(text)
    if who == 'cat':
        q = sk.Paint(AntiAlias=True, Color4f=c4('#2a0f1c'), Style=sk.Paint.kStroke_Style, StrokeWidth=size*.2, StrokeJoin=sk.Paint.kRound_Join)
        c.drawString(text, x-w/2, y, f, q); c.drawString(text, x-w/2, y, f, sk.Paint(AntiAlias=True, Color4f=c4('#fff2d6')))
    else:
        b = union(rect(x-w/2-38, y-76, w+76, 110, 46), poly([(x-50, y+22), (x+12, y+22), (x-62, y+84)]))
        fill(c, moved(b, -4, 8), '#2a0f1c', .4, blur=6); fill(c, b, '#fff8ea')
        c.drawString(text, x-w/2, y+4, f, sk.Paint(AntiAlias=True, Color4f=c4('#35242c')))

def eyes_dark(c, x=356, y=1232, k=1.22, lid=.4, a=.88):
    """The room after the lamp goes off: only her two green eyes, and a thin line of moon."""
    fill(c, rect(0, 0, W, H), '#07060f', a)
    with G(c, x, y, k):
        for ex in (-50, 50):
            d = 1 if ex > 0 else -1
            eye = smooth([(ex-35, -d*2), (ex-14, -23), (ex+14, -23), (ex+35, d*2), (ex+13, 22), (ex-13, 22)], k=.95)
            glow(c, ex, 0, 90, '#a8d040', .5)
            with Clip(c, eye):
                with Clip(c, rect(ex-50, -24+48*lid, 100, 80)):
                    fill(c, eye, '#d8ec5a'); fill(c, oval(ex, 5, 9, 20), '#0c0a10'); fill(c, circle(ex+6, 2, 4.5), '#ffffff')

import actors as A

def cat_sit(c, x, y, k=1.0, r=0.0, turn=0.0, lid=None, sm=-.75, paw=None, tail=.3, head=(0, 0, 0)):
    """Sitting, front view. x, y: where it sits on the desk. paw: the lifted front paw, in picture places."""
    st = A.state(0); st['tail'] = tail; st['paw'] = A.REST
    p = A.cat(st); L = B.L
    if k > 0: B.contact(c, x, y+2, 150*k, 17*k, .7)
    with G(c, x, y, k, r):
        c.translate(-585, -1240)
        haloed(c, union(p['body']), .5, 16)
        fur(c, p['tail'], 70, 13, 6, 20, 70)
        with Clip(c, p['tail']):
            for a, b, w in [(436, 1226, 15), (378, 1180, 15), (364, 1122, 14)]:
                line(c, poly([(a-34, b-14), (a+34, b+14)], False), T.stripe, w, .75)
            fill(c, circle(*p['tip'], 34), L.lit('#ffe0b0'), .85, blur=4)
        fur(c, p['body'], 71, 40, 7, 78, 320)
        chest = smooth([(557, 966), (633, 964), (655, 1044), (627, 1130), (593, 1180), (557, 1110), (533, 1030)], k=.9)
        with Clip(c, p['body']):
            soft(c, chest, L.lit('#ffe0b0'), .92, 9)
            for a, b in [(481, 1056), (473, 1100), (687, 1076), (699, 1128)]:
                d = 1 if a < 565 else -1
                fill(c, smooth([(a-14*d, b-8), (a+34*d, b+4), (a+62*d, b+22), (a+26*d, b+20), (a-14*d, b+14)], k=.6), L.shade(T.stripe), .75)
        fur(c, p['haunch'], 73, 24, 6, 40, 100)
        soft(c, moved(p['leg'], -9, 6), '#3a1018', .45, 7)
        fur(c, p['leg'], 74, 15, 5, 86, 60); fur(c, p['foot_back'], 75, 8, 4, 10, 20, base=mix(T.cat, '#ffe0b0', .5))
        # the other front leg: on the desk, or reaching
        if paw is None:
            q = (668, 1216)
        else:
            m = sk.Matrix(); m.preTranslate(x, y); m.preRotate(r); m.preScale(k, k); m.preTranslate(-585, -1240)
            inv = sk.Matrix(); m.invert(inv); v = inv.mapPoints([sk.Point(*map(float, paw))])[0]; q = (v.x(), v.y())
        sh = (650, 1050) if q[0] >= 585 else (530, 1040)
        mid = ((sh[0]+q[0])/2 + (14 if paw is None else 0), (sh[1]+q[1])/2 + (0 if paw is None else 26))
        arm = limb([sh, mid, q], [34, 27, 27])
        soft(c, moved(arm, -6, 12), '#3a1018', .4, 9)
        fur(c, arm, 81, 15, 6, 60, 100)
        with Clip(c, arm): soft(c, circle(*q, 30), L.lit('#ffe0b0'), .8, 5)
        soft(c, oval(591, 978, 112, 28), '#5a1c14', .4, 11)
        with G(c, 591+head[0], 883+head[1], 1, head[2]): cat_head(c, 0, 0, turn, T.lid if lid is None else lid, sm)

def cat_loaf(c, x=520, y=1420, k=1.0, lid=None, turn=0.0, up=0.0):
    """A loaf: no legs to see."""
    L = B.L
    with G(c, x, y, k):
        body = smooth([(-330, -40), (-318, -150), (-230, -236), (-90, -262), (90, -262), (230, -236), (318, -150), (330, -40), (270, 16), (0, 28), (-270, 16)], k=.5)
        soft(c, moved(body, -8, 20), '#2a0c18', .6, 14)
        haloed(c, body, .45, 16); fur(c, body, 71, 46, 7, 80, 380); tufts(c, body, 80, 110, L.rim, 14)
        with Clip(c, body):
            for a in (-280, -236, 236, 280):
                d = -1 if a > 0 else 1
                fill(c, smooth([(a-16*d, -170), (a+12*d, -176), (a+40*d, -110), (a+24*d, -60), (a+12*d, -110)], k=.7), L.shade(T.stripe), .7)
            soft(c, oval(0, -110, 130, 60), L.lit('#ffe0b0'), .6, 20)
            soft(c, oval(0, -150, 160, 50), '#4a1414', .45, 18)
        for a in (-62, 62):
            fur(c, oval(a, 8, 56, 26), 75, 8, 4, 10, 20, base=mix(T.cat, '#ffe0b0', .5))
        with G(c, 0, -242, 1.15): cat_head(c, 0, 0, turn, T.lid if lid is None else lid, up=up)

def cat_back(c, x=560, y=1420, k=1.0, lid=None):
    """On its back, paws in the air, head upside down, still strict."""
    L = B.L
    with G(c, x, y, k):
        tail = limb([(250, -60), (330, -30), (400, -50), (450, -110)], [34, 30, 26, 22]); fur(c, tail, 70, 13, 6, 20, 70)
        body = smooth([(-250, -70), (-190, -170), (-60, -200), (120, -200), (260, -150), (320, -60), (250, 10), (40, 30), (-180, 16)], k=.5)
        soft(c, moved(body, -8, 20), '#2a0c18', .6, 14)
        for a, b, s_ in ((-60, -300, 84), (210, -286, 85)):
            fur(c, limb([(a+20, -130), (a+14, -220), (a, b)], [44, 32, 30]), s_, 14, 5, 86, 60)
        haloed(c, body, .4, 16); fur(c, body, 71, 46, 7, 8, 380); tufts(c, body, 80, 90, L.rim, 14)
        with Clip(c, body): soft(c, oval(40, -120, 220, 74), L.lit('#ffe0b0'), .9, 16)
        for a, b, s_ in ((30, -270, 86), (128, -320, 87)):
            leg = limb([(a, -120), (a-4, -200), (a-20, b)], [40, 31, 30]); soft(c, moved(leg, -7, 8), '#3a1018', .35, 8)
            fur(c, leg, s_, 14, 5, 86, 60)
            with Clip(c, leg): soft(c, circle(a-20, b-4, 32), L.lit('#ffe0b0'), .8, 5)
            for q in (-9, 9): line(c, P(f'M{a-20+q} {b-26} v14'), '#8a3a1a', 4, .7)
        with G(c, -260, -60, 1.15, 180): cat_head(c, 0, 0, 0, T.lid if lid is None else lid)

def neck_link(c, x0, y0, x1, y1):
    """The roll neck between her shoulders and a head that bends forward."""
    p = limb([(x0, y0), (x1, y1)], [84, 60]); soft(c, moved(p, -6, 12), '#1a0c18', .35, 9)
    solid(c, p, T.jumper, deep=16, rim_w=5, seed=65, strokes=40)

def bent_back(c):
    """Her shoulders when she bends low over the desk."""
    b = smooth([(300, 1180), (322, 1060), (400, 1000), (520, 984), (740, 984), (860, 1004), (936, 1068), (950, 1180)], k=.5)
    solid(c, b, T.jumper, deep=30, rim_w=7, seed=61, strokes=150)

def head_down(c, x=630, y=1086, r=6):
    """Forehead on the desk: we see only hair, the parting and the bun."""
    with G(c, x, y, 1, r):
        soft(c, oval(0, 90, 170, 40), '#1a0410', .5, 12)
        ears = union(oval(-140, 50, 18, 26), oval(140, 50, 18, 26)); solid(c, ears, '#d59470', deep=9, rim_w=4, seed=57, strokes=0)
        hair = smooth([(0, -120), (84, -104), (138, -48), (150, 30), (128, 110), (0, 140), (-128, 110), (-150, 30), (-138, -48), (-84, -104)], k=.5)
        solid(c, hair, T.hair, deep=18, rim_w=6, seed=58, strokes=60)
        with Clip(c, hair):
            for q in ('M0 -110 Q-70 -60 -100 60', 'M0 -110 Q70 -60 100 60', 'M0 -110 Q-24 0 -30 110', 'M0 -110 Q24 0 30 110'):
                line(c, P(q), mix(T.hair, '#c07c50', .5), 9, .5, blur=1.5)
        bun = smooth([(0, -214), (62, -196), (86, -146), (62, -96), (0, -80), (-62, -96), (-86, -146), (-62, -196)], k=.5)
        solid(c, bun, T.hair, deep=18, rim_w=6, seed=59, strokes=40)
        line(c, P('M-52 -150 q50 -44 110 -8'), mix(T.hair, '#c07c50', .5), 9, .7); line(c, P('M-46 -116 q50 -36 100 -4'), mix(T.hair, '#c07c50', .35), 7, .6)

def sleeve(c, pts, seed, col=None):
    """Upper arm and forearm in the jumper, with a cuff."""
    if col is None:                                             # the green jumper: sleeves pushed up to the elbow
        skin, col = '#eab08c', T.jumper
        (ex, ey), (wx, wy) = pts[1], pts[2]
        m = (ex+(wx-ex)*.08, ey+(wy-ey)*.08)
        fore = limb([pts[1], pts[2]], [33, 24])
        soft(c, moved(fore, -8, 10), '#1a0c18', .4, 9)
        fill(c, fore, B.L.lit(skin))
        with Clip(c, fore): soft(c, minus(fore, moved(fore, 9, -8)), mix(B.L.shade(skin), B.L.lit(skin), .3), .75, 6)
        fill(c, minus(fore, moved(fore, B.L.to[0]*4, B.L.to[1]*4)), B.L.rim, .8)
        arm = limb([pts[0], pts[1], m], [50, 41, 39]); end, w = m, 41
    else:
        arm = limb(pts, [50, 42, 33]); end, w = pts[2], 36
    soft(c, moved(arm, -8, 10), '#1a0c18', .4, 9)
    solid(c, arm, col, deep=18, rim_w=5, seed=seed, strokes=60)
    if end is not pts[2]: return
    (x0, y0), (x1, y1) = pts[1], end; d = math.hypot(x1-x0, y1-y0) or 1
    cuff = limb([(x1-(x1-x0)/d*12, y1-(y1-y0)/d*12), (x1+(x1-x0)/d*8, y1+(y1-y0)/d*8)], [w, w])
    solid(c, cuff, mix(col, '#12301f', .2), deep=8, rim_w=4, seed=seed+1, strokes=0)

def hand(c, x, y, ang, side, kind='open', k=1.0):
    """Wrist at x, y. ang 0 = fingers up, 90 = fingers to the right of the picture. side +1: thumb to the right of the fingers, -1: to the left.
    kind open (palm to us), down (flat on a thing, back to us), grip (fingers in front of a sheet, back to us, thumb behind it)."""
    L, skin = B.L, '#eab08c'
    lit = L.lit(skin); dk = mix(L.shade(skin), lit, .3)
    def put(path, sh=True):
        fill(c, path, lit)
        with Clip(c, path): soft(c, minus(path, moved(path, 7, -7)), dk, .7, 4)
        with Clip(c, rect(-200, -260, 400, 256)): line(c, path, mix(dk, '#4a1c2c', .45), 3.5, .8)
    with G(c, x, y, k, ang, kx=k*side):
        palm = smooth([(-28, 10), (-36, -30), (-38, -64), (-24, -78), (14, -78), (34, -62), (36, -28), (28, 10)], k=.5)
        gap = {'open': 1.0, 'grip': -.15}.get(kind, .45)
        fs = [(-27, -66, -38-10*gap, -122, 11), (-9, -74, -13-4*gap, -144, 12), (10, -74, 11+4*gap, -140, 12), (27, -64, 32+10*gap, -118, 11.5)]
        whole = palm
        for a, b, p, q, w in fs: whole = union(whole, limb([(a, b), ((a+p)/2, (b+q)/2), (p, q)], [w+1.5, w, w-1.5]))
        thumb = limb([(20, -12), (54, -38), (64, -80)], [19, 15, 12]) if kind == 'open' else limb([(18, -14), (56, -34), (80, -66)], [20, 15, 11.5])
        if kind == 'down': palm = union(palm, thumb)
        put(whole if kind == 'grip' else union(whole, thumb))      # grip: the thumb is behind the sheet
        if kind != 'open':
            for a, b, p, q, w in fs: line(c, P(f'M{a-4} {b+4} q4 -5 9 0'), mix(dk, '#4a1c2c', .2), 2.5, .5)
        for a, b, p, q, w in fs[:-1]:
            line(c, P(f'M{a+10} {b+4} l{(p-a)*.25+2} {(q-b)*.3}'), mix(dk, '#4a1c2c', .3), 3, .55)
        if kind == 'open':
            line(c, P('M18 -16 q-20 -14 -18 -44'), mix(dk, '#4a1c2c', .3), 3, .6)
            for a, b, p, q, w in fs: fill(c, oval(p, q, w*.6, w*.6), '#e88a78', .35, blur=3)
        else:
            for a, b, p, q, w in fs: fill(c, oval(p, q+1, w*.55, w*.7), '#f8d8c4', .9)
            if kind == 'down':
                with G(c, 78, -63, 1, 38): fill(c, oval(0, 0, 6, 8), '#f8d8c4', .9)

BACK, FRONT = 1130, 1560
def desk(c):
    top = poly([(0, BACK), (W, BACK), (W, FRONT), (0, FRONT)])
    fill(c, top, mix(B.L.shade(T.desk), B.L.lit(T.desk), .72))
    with Clip(c, top):
        glow(c, 640, 1300, 640, B.L.key, .42, ry=230)
        r = random.Random(42)
        for i in range(46):
            x, y = r.uniform(-100, 1000), r.uniform(BACK+6, FRONT-6)
            line(c, P(f'M{x} {y} q{r.uniform(40,120)} {r.uniform(-5,5)} {r.uniform(160,340)} 0'), B.L.shade(T.desk), r.uniform(2, 5), .4)
    front = rect(-200, FRONT, W+400, 900)
    fill(c, front, mix(B.L.shade(T.desk), '#1a0a18', .35)); brush(c, front, 43, 130, 70, 0, 7, .09)
    solid(c, rect(330, 1632, 420, 190, 10), T.desk, deep=10, rim_w=4, seed=41, strokes=50)
    fill(c, rect(490, 1710, 100, 18, 8), B.L.lit('#e0a460'))
    line(c, poly([(0, FRONT+2), (W, FRONT+2)], False), B.L.rim, 6, .85)

def lamp(c, pull=0):
    soft(c, oval(150, 1204, 96, 18), '#1a0410', .6, 8)
    solid(c, oval(150, 1194, 74, 18), '#b88a3a', deep=8, rim_w=4, seed=52, strokes=0)
    solid(c, rect(142, 960, 16, 234, 6), '#c89a44', deep=4, rim_w=3, seed=53, strokes=0)
    if T.lamp:
        soft(c, poly([(60, 980), (262, 980), (520, 1420), (-120, 1420)]), '#ffce7a', .34*T.lamp, 26, 'screen')
        glow(c, 158, 985, 190, '#ffe2a0', T.lamp, inner='#ffffff')
    sh = smooth([(36, 970), (52, 908), (104, 872), (216, 872), (268, 908), (284, 970), (160, 980)], k=.5)
    solid(c, sh, T.shade, deep=16, rim_w=5, seed=54, strokes=30)
    line(c, P(f'M232 980 v{74+pull}'), '#f0c878', 6); fill(c, circle(232, 1062+pull, 15), '#d8503c'); fill(c, circle(236, 1057+pull, 5), '#ffc0a0')

def cup(c):
    soft(c, oval(930, 1236, 74, 14), '#1a0410', .6, 8)
    line(c, P('M978 1150 c56 -6 54 60 -4 58'), B.L.mid('#c9584a'), 18)
    solid(c, smooth([(876, 1118), (984, 1118), (978, 1222), (930, 1238), (882, 1222)], k=.35), '#d8604e', deep=16, rim_w=5, seed=90, strokes=30)
    fill(c, oval(930, 1119, 54, 15), B.L.lit('#f0a090')); fill(c, oval(930, 1121, 44, 10), '#3a1a10')

def book(c, done=.5, corners=('R',), dim=True, glow_=1.0):
    """done: how much of it lies on the finished (left) side. corners: which corner of the page glows free."""
    hl, hr = 18 + 188*done, 206 - 188*done
    base = 1516
    yl, yr = base - hl, base - hr
    soft(c, poly([(90, 1420), (990, 1400), (1010, 1556), (50, 1560)]), '#16060f', .6, 20)
    solid(c, poly([(190, 1200), (890, 1200), (1016, 1510), (1016, 1542), (64, 1542), (64, 1510)]), T.cover, deep=8, rim_w=5, seed=95, strokes=40)
    fill(c, poly([(64, 1516), (1016, 1516), (1016, 1542), (64, 1542)]), B.L.lit(T.cover), .85)
    for x0, x1, y in ((90, 536, yl), (544, 990, yr)):
        fill(c, rect(x0, y-4, x1-x0, base-y+4), B.L.mid('#e6d0a0', .6))
        for i in range(int((base-y)/6)):
            line(c, poly([(x0+2, y+4+i*6), (x1-2, y+4+i*6)], False), '#6a4630', 2.4, .45+.25*(i % 3 == 0))
    for x0, x1, y in ((90, 536, yl), (544, 990, yr)):                    # darker towards the bottom, and coloured page markers
        wash(c, (x0, y, x1-x0, base-y), [(0, '#5a2a20', 0), (1, '#5a2a20', .5)])
        for j, (u, col) in enumerate([(.18, '#d8503c'), (.42, '#3f8a72'), (.66, '#e0902f'), (.86, '#5a6ab0')]):
            if base-y > 60: fill(c, rect(x1-62-j*13, y+(base-y)*u-7, 58, 13, 3), B.L.mid(col, .8))
    fill(c, rect(534, min(yl, yr)-4, 12, base-min(yl, yr)+4), '#4a2a22', .7)
    left = smooth([(206, yl-236), (400, yl-252), (540, yl-226), (540, yl+2), (360, yl-18), (94, yl)], k=.25)
    right = smooth([(540, yr-226), (680, yr-252), (874, yr-236), (986, yr), (720, yr-18), (540, yr+2)], k=.25)
    for pg, y, sx in ((left, yl, -1), (right, yr, 1)):
        fill(c, pg, B.L.mid('#fbf0d6', .92))
        with Clip(c, pg):
            soft(c, rect(520, y-240, 40, 260), '#8a5a44', .5, 10)
            for i in range(8):
                q = y - 214 + i*28
                a_, b_ = (230-i*13, 500) if sx < 0 else (580, 846+i*13)
                line(c, poly([(a_, q), (b_, q-2)], False), '#6a4a48', 5, .55)
            for k in corners:
                if (k == 'R') == (sx > 0) and k in 'LR':
                    cx = 890 if sx > 0 else 190
                    d_ = 1 if sx > 0 else -1                         # the free corner, as if marked with a yellow pen
                    mk = smooth([(540+d_*236, y-122), (540+d_*398, y-124), (540+d_*440, y-14), (540+d_*226, y-20)], k=.25)
                    fill(c, mk, '#ffd83a', .62*glow_, blur=3); glow(c, cx, y-60, 190, '#fff2a0', .55*glow_, blend='screen')
                    for i, (p0, p1) in enumerate([(812, 920), (806, 926), (800, 934), (794, 944)]):
                        if sx < 0: p0, p1 = 1080-p1, 1080-p0
                        line(c, poly([(p0, y-100+i*25), (p1, y-100+i*25)], False), '#3a242c', 7, .9)

def cat_head(c, hx0, hy, turn=0.0, lid=.46, sm=-.75, up=0.0):
    hx, L = hx0, B.L
    ST = T.stripe
    head = smooth([(hx-100, hy-46), (hx-46, hy-88), (hx+46, hy-88), (hx+100, hy-46), (hx+120, hy+16), (hx+134, hy+52), (hx+94, hy+76), (hx+52, hy+96), (hx, hy+100), (hx-52, hy+96), (hx-94, hy+76), (hx-134, hy+52), (hx-120, hy+16)], k=.8)
    el = smooth([(hx-110, hy-20), (hx-120, hy-96), (hx-106, hy-148), (hx-62, hy-126), (hx-22, hy-82)], k=.45)
    er = smooth([(hx+22, hy-82), (hx+62, hy-126), (hx+106, hy-148), (hx+120, hy-96), (hx+110, hy-20)], k=.45)
    soft(c, moved(head, -8, 20), '#2a0c18', .5, 12)
    haloed(c, union(head, el, er), .5, 14)
    fur(c, union(el, er), 76, 13, 6, -80, 50)
    for i, d in enumerate((-1, 1)):
        ear = poly([(hx+d*94, hy-58), (hx+d*100, hy-122), (hx+d*46, hy-80)])
        fill(c, ear, L.lit('#e8786a'), .95); brush(c, ear, 77+i, 14, 14, -90, 3, .2)
    fur(c, head, 78, 30, 7, -75, 220); tufts(c, head, 79, 90, L.rim, 15)
    with Clip(c, head):
        for dx in (-30, 0, 30):
            fill(c, smooth([(hx+dx-9, hy-96), (hx+dx+9, hy-96), (hx+dx*.75+3, hy-40), (hx+dx*.75-3, hy-40)], k=.6), L.shade(ST), .9)
        for d in (-1, 1):
            for yy in (4, 32):
                fill(c, poly([(hx+d*140, hy+yy-7), (hx+d*86, hy+yy+10), (hx+d*140, hy+yy+12)]), L.shade(ST), .75)
    hx += 20*turn
    soft(c, union(oval(hx-24, hy+50, 42, 32), oval(hx+24, hy+50, 42, 32), oval(hx, hy+70, 34, 24)), L.lit('#ffe0b0'), .96, 3)
    for ex in (hx-50, hx+50):
        ey = hy
        d = 1 if ex > hx else -1
        eye = smooth([(ex-35, ey-d*2), (ex-14, ey-23), (ex+14, ey-23), (ex+35, ey+d*2), (ex+13, ey+22), (ex-13, ey+22)], k=.95)
        fill(c, eye, '#c8d64a')
        with Clip(c, eye):
            glow(c, ex, ey+8, 30, '#fff09a', .9, blend='over')
            fill(c, oval(ex+14*turn, ey+5-9*up, 9, 20-5*up), '#1c0c10')
            fill(c, circle(ex+6+14*turn, ey+2-9*up, 4.5), '#ffffff')
            cut = ey-24+48*lid
            lidp = poly([(ex-42, ey-44), (ex+42, ey-44), (ex+42, cut-5*d), (ex-42, cut+5*d)])
            fill(c, lidp, mix(L.lit(T.cat), L.shade(T.cat), .3))
            line(c, poly([(ex-42, cut+5*d), (ex+42, cut-5*d)], False), '#4a1a10', 9)
        line(c, eye, '#4a1a10', 5)
    nx, ny = hx, hy+38
    fill(c, smooth([(nx-15, ny-5), (nx+15, ny-5), (nx, ny+13)], k=.55), '#b8404a'); fill(c, oval(nx+4, ny-1, 5, 3), '#ffc0b0')
    for d in (-1, 1):
        line(c, P(f'M{nx} {ny+12} q{2*d} 14 {20*d} 16 q{14*d} 0 {22*d} {-6-9*sm}'), '#6a2416', 6)
        for dy, ey in [(44, 26), (56, 58), (66, 90)]:
            line(c, P(f'M{nx+d*46} {hy+dy} Q{nx+d*110} {hy+dy-6} {nx+d*172} {hy+ey}'), '#fff0d0', 2.8, .85)

def cat_flat(c, spread=0.0, hind=None, head=(356, 1232, 0), lid=None, turn=0.0, tail_over=0.0, sm=-.75, no_tail=False, tail_dy=0, over=None, tuck=0.0, up=0.0):
    """Melted over the whole open book. Only the front right corner of the page stays free."""
    L = B.L
    tail = limb([(770, 1270), (850, 1262), (918, 1282), (968, 1326), (990, 1372)], [34, 30, 27, 25, 23])
    tail = limb([(740, 1230), (820, 1190), (884, 1196), (930, 1240), (1000, 1262), (1052, 1236)], [36, 31, 28, 26, 24, 21])
    body = smooth([(150, 1330), (190, 1220), (290, 1150), (430, 1128), (580, 1118), (710+50*spread, 1134), (800+62*spread, 1186), (826+74*spread, 1262), (796+70*spread, 1330), (744+110*spread, 1380), (724+120*spread, 1434), (600, 1452), (420, 1456), (240, 1446), (140, 1404)], k=.9)
    soft(c, moved(body, -10, 20), '#2a0c18', .6, 16)
    if tail_over:
        k = tail_over
        ctl = [(780, 1250), (850, 1214), (930, 1222), (1000, 1266), (1036, 1336+tail_dy*.6), (1014, 1400+tail_dy), (930, 1426+tail_dy), (800, 1426+tail_dy)]
        rest = [(740, 1230), (800, 1198), (850, 1190), (890, 1198), (930, 1236), (965, 1256), (1005, 1262), (1052, 1236)]
        pts = [(p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k) for p, q in zip(rest, ctl)]
        m = sk.PathMeasure(smooth(pts, False, k=.5), False); ln = m.getLength()
        tail = limb([(lambda v: (v.x(), v.y()))(m.getPosTan(ln*i/16)[0]) for i in range(17)], [36-.3*i for i in range(17)])
    def draw_tail():
        fur(c, tail, 70, 13, 6, 20, 70)
        b = tail.getBounds()
        with Clip(c, tail):
            for x in (826, 890, 950):
                line(c, poly([(x-8, b.top()-10), (x+10, b.bottom()+10)], False), T.stripe, 15, .7)
            tx, ty = pts[-1] if tail_over else (1052, 1236)
            fill(c, circle(tx, ty, 34), L.lit('#ffe0b0'), .85, blur=4)
    if not tail_over and not no_tail: draw_tail()
    haloed(c, body, .45, 16)
    fur(c, body, 71, 46, 7, 8, 420); tufts(c, body, 80, 110, L.rim, 14)
    with Clip(c, body):
        for i, x in enumerate([600, 662, 722]):
            fill(c, smooth([(x-12, 1110), (x+14, 1110), (x+30, 1190), (x+16, 1262), (x+2, 1190)], k=.8), L.shade(T.stripe), .7)
    haunch = smooth([(600, 1420), (590, 1320), (650, 1250), (740, 1250), (800, 1310), (770, 1372), (736, 1436), (660, 1448)], k=.9)
    soft(c, moved(haunch, -8, 4), '#3a1018', .35, 9)
    fur(c, haunch, 73, 26, 5, 30, 120)
    with Clip(c, haunch):
        for x in (668, 716):
            fill(c, smooth([(x-10, 1250), (x+10, 1250), (x+22, 1300), (x+10, 1342), (x, 1300)], k=.8), L.shade(T.stripe), .6)
    if hind is not None:                                        # a back leg stretched over the corner; hind 1 = lifted
        f = (922 - 32*hind, 1318 - 170*hind)
        f = (f[0]+(690-f[0])*tuck, f[1]+(1392-f[1])*tuck); kn = (828-90*tuck, 1346 - 54*hind*(1-tuck))
        leg = limb([(720, 1352), kn, f], [52, 38, 35])
        soft(c, moved(leg, -8, 10 + 30*hind), '#2a0c18', .45, 10 + 6*hind)
        fur(c, leg, 83, 16, 5, 10, 90)
        with Clip(c, leg):
            soft(c, circle(f[0]+10, f[1], 40), L.lit('#ffe0b0'), .8, 6)
            line(c, P(f'M830 {1300-60*hind} q16 60 4 110'), L.shade(T.stripe), 11, .6)
        if hind > .25:                                          # the underside: pink pads, so it reads as a paw
            with G(c, f[0]+2, f[1]-4, 1.0, 18):
                big = oval(0, 0, 46, 44); fur(c, big, 88, 10, 5, 80, 30, base=mix(T.cat, '#ffe0b0', .75))
                fill(c, smooth([(-20, 14), (0, -6), (20, 14), (14, 28), (-14, 28)], k=.6), '#d8707a')
                for a_, b_ in ((-28, -8), (-11, -25), (11, -25), (28, -8)): fill(c, oval(a_, b_, 8.5, 10.5), '#d8707a')
        else:
            for k in (-11, 11): line(c, P(f'M{f[0]+14} {f[1]+k} h18'), '#8a3a1a', 4, .8)
    foot = smooth([(560, 1424), (590, 1400), (680, 1398), (716, 1424), (700, 1456), (590, 1460)], k=.9)
    fur(c, foot, 75, 8, 4, 10, 20, base=mix(T.cat, '#ffe0b0', .5))
    # front legs hang over the near edge of the book
    for x, yy, sd in ((262, 1500, 81), (452, 1512, 82)):
        leg = limb([(x+10, 1340), (x+2, 1420), (x, yy)], [44, 36, 35])
        soft(c, moved(leg, -9, 8), '#2a0c18', .5, 9)
        fur(c, leg, sd, 15, 5, 86, 80)
        with Clip(c, leg):
            soft(c, circle(x, yy+12, 40), L.lit('#ffe0b0'), .8, 6)
            line(c, P(f'M{x-50} 1420 q50 18 100 0'), L.shade(T.stripe), 11, .6)
        for k in (-12, 12):
            line(c, P(f'M{x+k} {yy+14} v18'), '#8a3a1a', 4, .8)
    with Clip(c, body):
        soft(c, oval(352, 1340, 150, 60), '#4a1414', .45, 20)
    if tail_over: draw_tail()
    if over: over()
    with G(c, head[0], head[1], 1.22, head[2]):
        cat_head(c, 0, 0, turn, T.lid if lid is None else lid, sm, up)

def picture(theme, woman_kw=None, days='14', dots=None, body='book', extra=None, arms=None, cam=None, air=None):
    use(theme)
    surf = sk.Surface(W, H); c = surf.getCanvas()
    c.save()
    if cam: c.translate(540, 960); c.scale(cam[2], cam[2]); c.translate(-cam[0], -cam[1])
    wall(c); sky(c); frame(c); sheet(c, days)
    woman(c, **(woman_kw or {}))
    desk(c); lamp(c); cup(c)
    if callable(body): body(c)
    elif body == 'book': book(c); cat_flat(c)
    elif body == 'open': book(c)
    elif body == 'paper': paper(c)
    if T.beam:
        a0, a1, a2 = T.beamc
        for quad, a, bl in (([(700, 270), (980, 270), (760, 1420), (150, 1420)], .42, 18), ([(880, 250), (980, 250), (980, 1420), (800, 1420)], .24, 14)):
            p = sk.Paint(AntiAlias=True, Dither=True)
            p.setShader(sk.GradientShader.MakeLinear([sk.Point(840, 330), sk.Point(430, 1420)], [c4(a0, a*T.beam).toColor(), c4(a1, a*.5*T.beam).toColor(), c4(a2, a*.2*T.beam).toColor()], [0, .55, 1]))
            p.setBlendMode(sk.BlendMode.kScreen); p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, bl)); c.drawPath(poly(quad), p)
        B.dust(c, 1.0, 3, 90, 1.4, 3.6, .8*T.beam, 1.0)
    B.near(c, 0)
    c.restore()
    a, k, b, m = T.tint
    wash(c, (0, 0, W, H), [(0, a, k), (.5, a, 0), (1, b, m)])
    if extra: extra(c)
    finish(c, 0, grain=.24, vignette=T.vig)
    for i, q in enumerate(dots or []):
        x = 540 + (i - (len(dots)-1)/2) * 150
        fill(c, circle(x, 1730, 62), '#fff6e4'); fill(c, circle(x, 1730, 54), q)
    return surf

def save(surf, path):
    surf.makeImageSnapshot().save(str(path), sk.kPNG)
