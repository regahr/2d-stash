"""The whole film as one function of time. python film.py --out x.mp4 --k .5 --fps 30"""
import math, sys, os, subprocess, argparse, functools, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, skia as sk
import scene as S, themes as TH, paint as B
from scene import *
from kit import clamp, ease, keys, at, into, out, wobble
K = float(os.environ.get('K', '.5')); END = 31.0
SM = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
TN = dict(E=TH.EVENING, N=TH.NIGHT, M=TH.MORNING)
def at(t, a, b, f=ease): return f(clamp((t-a)/(b-a)))
back = lambda x: 1 + 2.7*(clamp(x)-1)**3 + 1.7*(clamp(x)-1)**2                 # goes a little past, then settles
def L2(a, b, k): return [(p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k) for p, q in zip(a, b)]
def mixn(a, b, k): return a+(b-a)*k
def hit(t, t0, amp=1, f=9, d=7): return 0 if t < t0 else amp*math.exp(-(t-t0)*d)*math.cos((t-t0)*2*math.pi*f/2)

@functools.lru_cache(maxsize=24)
def backdrop(th, days):
    S.use(TN[th]); k = K*1.15; s = sk.Surface(round(W*k), round(H*k)); c = s.getCanvas(); c.scale(k, k)
    wall(c); sky(c); frame(c); sheet(c, days); return s.makeImageSnapshot()
@functools.lru_cache(maxsize=8)
def table(th):
    S.use(TN[th]); k = K*1.15; s = sk.Surface(round(1480*k), round(1000*k)); c = s.getCanvas(); c.scale(k, k); c.translate(200, -1100)
    desk(c); return s.makeImageSnapshot()
def beam(c, t):
    Tm = S.T
    if not Tm.beam: return
    for quad, a, bl in (([(700, 270), (980, 270), (760, 1420), (150, 1420)], .42, 18), ([(880, 250), (980, 250), (980, 1420), (800, 1420)], .24, 14)):
        a0, a1, a2 = Tm.beamc; p = sk.Paint(AntiAlias=True, Dither=True)
        p.setShader(sk.GradientShader.MakeLinear([sk.Point(840, 330), sk.Point(430, 1420)], [c4(a0, a*Tm.beam).toColor(), c4(a1, a*.5*Tm.beam).toColor(), c4(a2, a*.2*Tm.beam).toColor()], [0, .55, 1]))
        p.setBlendMode(sk.BlendMode.kScreen); p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, bl)); c.drawPath(poly(quad), p)
    B.dust(c, t, 3, 90, 1.4, 3.6, .8*Tm.beam, 1.0)

def stage(c, t, th, days, woman_fn, things, cam=(540, 960, 1), shake=0, pull=0, cup_y=0, top=None):
    """One moment: room, her, the desk, what lies on it, the light, the words."""
    S.use(TN[th]); c.save()
    c.translate(540, 960+shake); c.scale(cam[2], cam[2]); c.translate(-cam[0], -cam[1])
    if shake: c.drawImageRect(backdrop(th, days), sk.Rect.MakeLTRB(0, -60, W, H), SM)
    c.drawImageRect(backdrop(th, days), sk.Rect.MakeWH(W, H), SM)
    woman_fn(c)
    c.drawImageRect(table(th), sk.Rect.MakeXYWH(-200, 1100, 1480, 1000), SM)
    lamp(c, pull)
    with G(c, 0, -cup_y): cup(c)
    things(c); beam(c, t); B.near(c, 0); c.restore()
    a, k, b, m = S.T.tint; wash(c, (0, 0, W, H), [(0, a, k), (.5, a, 0), (1, b, m)])
    if top: top(c)

def pop(c, t, t0, t1, who, text, x, y, size):
    if t < t0 or t >= t1: return
    k = .62+.38*back((t-t0)/.14); a = clamp((t1-t)/.08)
    with G(c, x, y, max(.01, k), 0, alpha=a if a < 1 else None): say(c, who, text, 0, 0, size)
def talk(t, t0, t1): return 0 if not t0 <= t <= t1 else .25+.75*abs(math.sin((t-t0)*13))
def blink(t): return max(0, 1-abs((t % 2.9)-1.15)/.07)
def squash(c, k, fn, x=520, y=1516):
    """k 0 = flat after the landing, 1 = itself"""
    with G(c, x, y, k, kx=1+(1-k)*.55): c.translate(-x, -y); fn()
def land(t, t0): return 1-.34*math.exp(-(t-t0)*11)*math.cos((t-t0)*24) if t >= t0 else 1
breath = lambda t: 2.5*math.sin(t*2.1)

UPR, UPL = [(322,1010),(250,1130),(282,1000)], [(690,1010),(770,1130),(736,1000)]
PR, PL = [(352,992),(438,1104),(572,1150)], [(682,992),(752,1120),(752,1236)]
BR, BL = [(318,1030),(222,1150),(262,1262)], [(690,1030),(748,1120),(664,1178)]

def cam_at(t):
    return keys(t, [(0, (540,960,1)), (3.5, (540,960,1)), (4.2, (556,1000,1.06)), (5.5, (556,1000,1.06)), (6.0, (540,960,1)), (8.5, (540,960,1)), (9.2, (556,1000,1.06)), (10.78, (556,1000,1.06)), (11.0, (540,960,1)),
                    (17.8, (540,960,1)), (18.6, (556,985,1.04)), (21.5, (556,985,1.04)), (21.8, (540,960,1)), (31, (540,960,1))])

def first(c, t):                                                              # 0 to 11.0: the evening of day 14
    slam = clamp(t/.24)**2
    fall = clamp((t-1.38)/.5)**2.4
    down = t >= 1.88
    sh = hit(t, .24, 14) + hit(t, 1.9, 26) + sum(hit(t, q, 5) for q in (6.05, 6.75, 7.45))
    up = at(t, 3.45, 3.72, lambda x: back(x)) * (1-at(t, 5.5, 5.66))
    push = at(t, 5.67, 5.9) * (1-at(t, 8.35, 8.6))
    p3 = sum(math.exp(-((t-q-.06)/.1)**2) for q in (6.05, 6.75, 7.45))         # three pushes
    spread = sum(w*(1-math.exp(-max(0, t-q)*9)*math.cos(max(0, t-q)*22)) for q, w in ((1.88, .5), (6.05, .4), (6.75, .42), (7.45, .46)) if t > q)*(1-at(t, 8.4, 8.9)*.72)
    bend = at(t, 8.5, 9.15)*(1-.0)
    got = at(t, 9.5, 9.62)
    jump = hit(t, 1.92, 26, 5, 6)
    look = keys(t, [(0, (.1,.9)), (1.5, (.1,.9)), (1.95, (-.2,1)), (3.4, (-.2,1)), (3.8, (-.3,1)), (4.3, (.6,1)), (5.5, (.6,1)), (6.0, (0,1)), (8.5, (.3,1))])
    if t > 9.1: look = (.1+.6*math.sin((t-9.1)*9), 1) if t < 9.45 else keys(t, [(9.45, (.3,1)), (9.58, (-1,-.05))])
    kw = dict(look=look, lids=max(blink(t), .5*push, .26*(1-at(t,1.85,1.95))), worry=keys(t, [(0,-.7),(1.85,-.7),(2.0,.2),(3.4,.2),(3.9,.9),(5.5,.9),(6,.1),(8.5,.3),(9.45,.3),(9.56,-.2)]),
              shock=keys(t, [(0,0),(1.88,0),(1.98,1),(3.3,1),(3.7,.4),(5.5,.4),(5.8,0),(9.45,0),(9.56,.45)]), sure=1.0 if t < 1.88 or got > .5 else 0, happy=1 if (talk(t,.2,1.5) > .62 or talk(t,10.15,10.95) > .55) else 0, mouth=.9 if 9.58 < t < 9.98 else 0)
    pos = (14*push+26*p3 + 318*bend, breath(t)+26*push+34*p3 - jump + 372*bend, 3*push+5*p3+8*bend)
    def she(c):
        if bend < .4: woman(c, at=pos, **kw)
        else: bent_back(c)
        if up > .02 and t < 5.66:
            for A, sd, x, a, s_ in ((UPR, 70, 286, -8, 1), (UPL, 72, 732, 8, -1)):
                dy = 260*(1-up)-10*math.sin(t*9)*up*.3
                q = [A[0], (A[1][0], A[1][1]), (A[2][0], A[2][1]+dy)]; sleeve(c, q, sd); hand(c, x, 974+dy, a, s_)
    def things(c):
        g_ = at(t, 3.8, 4.2)*(1+.25*math.sin(t*6)*(1 if t < 5.6 else 0))
        book(c, .03 if t < 9 else .06, ('R',) if g_ > 0 else (), glow_=g_)
        if t < .24:                                                            # the cover and its pages slam open
            a = math.pi*clamp(t/.24)**1.6; w = math.cos(a)*440; h = math.sin(a)*330
            pg = smooth([(540, 1270), (540+w*.5, 1250-h*.8), (540+w, 1250-h), (540+w*1.02, 1500-h), (540+w*.5, 1490-h*.7), (540, 1500)], k=.3)
            fill(c, moved(pg, 0, 14), B.L.lit(S.T.cover)); fill(c, pg, B.L.mid('#fbf0d6', .8))
        if .24 < t < .8:
            for i in range(12):
                u = t-.24; d = 1 if i % 2 else -1; r_ = (i*.618) % 1
                fill(c, circle(540+d*(430+380*u*(.5+r_)), 1490-260*u*r_, 14*(1-u/.57)+1), '#ffe6c0', .55*(1-u/.56), blur=5)
        if t < 1.95:                                                           # both hands drop on the book
            dy = -230*(1-slam); o = at(t, 1.75, 1.95)
            for A, sd, (hx, hy), a, s_ in ((BR, 70, (266,1284), 176, -1), (BL, 72, (658,1200), 186, 1)):
                q = [A[0], (A[1][0], A[1][1]+dy*.4), (A[2][0], A[2][1]+dy)]; sleeve(c, q, sd); hand(c, hx, hy+dy, a, s_, 'down')
        if not down:
            cat_sit(c, 880-30*fall, 1300+60*fall, .98, -9-74*fall, turn=keys(t, [(0,-.6),(.5,-.6),(.8,-1)]), tail=0, head=(-16,8,-8+8*fall), lid=keys(t, [(0,.4),(.9,.4),(1.2,.56)]))
            return
        if bend >= .4:
            x, y = 505+pos[0], 730+pos[1]; neck_link(c, 690, 1050, x-20, y+30); woman(c, at=pos, head_only=True, **kw)
        hind = keys(t, [(0,0),(3.7,0),(4.3,1)], back if 0 else ease); tuck = at(t, 5.6, 5.85)
        def arms():
            if push < .03: return
            dy = -60*(1-push)
            for A, sd, (hx, hy), a, s_ in ((PR, 70, (580,1164), 160, -1), (PL, 72, (752,1250), 186, 1)):
                px = 26*p3; q = [A[0], (A[1][0], A[1][1]+dy*.5+px*.6), (A[2][0]+px*.3, A[2][1]+dy+px*1.6)]; sleeve(c, q, sd); hand(c, hx+px*.3, hy+dy+px*1.6, a, s_, 'down', .95)
        squash(c, land(t, 1.88)*(1-.07*p3), lambda: cat_flat(c, spread=spread, hind=hind if t < 5.86 else None, tuck=tuck, no_tail=True, over=arms,
               lid=max(.46, blink(t+1.3)) if t > 2.6 else .5, turn=keys(t, [(0,0),(10.2,0),(10.5,1),(11,1)]), head=(356, 1232+3*math.sin(t*1.7), -2*p3)))
        if 1.88 < t < 2.5:
            for i in range(16):                                                # dust from under the cat
                u = t-1.88; d = 1 if i % 2 else -1; r_ = (i*.618) % 1
                fill(c, circle(540+d*(330+460*u*(.5+r_)), 1480-240*u*r_+120*u*u, 15*(1-u/.62)+1), '#ffe6c0', .5*(1-u/.62), blur=5)
    def top(c):
        pop(c, t, .22, 1.8, 'woman', "I'll read it all tonight.", 672, 420, 86)
        pop(c, t, 2.3, 3.4, 'cat', 'No.', 540, 1030, 150)
        pop(c, t, 4.15, 5.55, 'cat', 'You get this corner.', 520, 968, 90)
        pop(c, t, 6.0, 8.3, 'cat', 'Argue, and it gets smaller.', 540, 965, 78)
        pop(c, t, 9.6, 11.0, 'woman', 'Oh. I get it.', 800, 742, 92)
    stage(c, t, 'E', '14', she, things, cam_at(t), sh, cup_y=max(0, hit(t, .24, 22)+hit(t, 1.9, 40)), top=top)

def bed(c, t):                                                                 # 11.0 to 13.6
    reach = at(t, 11.08, 11.45); paw = at(t, 11.25, 11.62); pull = 34*at(t, 11.8, 11.95, lambda x: x*x); off = t >= 11.95
    lookx = keys(t, [(11,(.6,1)),(11.5,(.6,1)),(11.65,(-.7,.8))])
    def things(c):
        book(c, .1)
        q = L2([(700,1040),(770,1140),(752,1170)], [(700,1040),(790,1146),(812,1232)], reach); sleeve(c, q, 72); hand(c, q[2][0]+2, q[2][1]+16, 176, 1, 'down')
        p = (mixn(300, 236, paw), mixn(1330, 1082+pull, paw)-30*math.sin(math.pi*paw))
        cat_sit(c, 372, 1372, .92, turn=keys(t, [(11,0),(11.2,1),(11.8,1),(12.1,.9)]), lid=keys(t, [(11,.46),(11.65,.46),(11.8,.6)]), paw=p, tail=.2+.3*math.sin(t*2))
    stage(c, t, 'N', '14', lambda c: woman(c, at=(0, breath(t), 0), look=lookx, worry=.6*at(t,11.55,11.7), lids=blink(t)), things, pull=pull if not off else 0)
    if off:
        bl = max(0, 1-abs(t-13.28)/.1)
        eyes_dark(c, 377.5, 1043.6, 1.05, .4+.6*bl, a=.985)
        pop(c, t, 12.05, 13.6, 'cat', 'That was today. Bed.', 540, 1240, 92)

DAYS = [(13.6, 15.15, 'E', '13', 'loaf', .14, 'L'), (15.15, 16.6, 'N', '12', 'back', .22, 'R'), (16.6, 17.0, 'E', '10', 'flat', .36, 'R'), (17.0, 17.4, 'N', '8', 'loaf', .5, 'L'), (17.4, 17.8, 'E', '6', 'back', .66, 'R')]
def days(c, t):
    t0, t1, th, d, pose, done, cor = next(q for q in DAYS if q[0] <= t < q[1])
    k = land(t, t0+.1); y = -130*(1-clamp((t-t0)/.1))**1.0 if t < t0+.1 else 0
    sx = 1 if cor == 'R' else -1
    nod = 5*max(0, math.sin((t-t0)*7))
    def things(c):
        book(c, done, (cor,))
        def cat_():
            with G(c, 0, y):
                if pose == 'loaf': cat_loaf(c, 620, 1440, 1.0, lid=max(.46, blink(t)))
                elif pose == 'back': cat_back(c, 470, 1430, .95, lid=max(.46, blink(t)))
                else:
                    c.translate(-60, 250); c.scale(1.06, .84); cat_flat(c)     # one long stretch
        squash(c, k, cat_)
    i = DAYS.index((t0, t1, th, d, pose, done, cor))
    stage(c, t, th, d, lambda c: woman(c, at=(0, breath(t)+nod, 0), look=(.55*sx+.15*math.sin((t-t0)*8), 1), worry=.4 if i == 0 else 0, sure=1 if i else 0, lids=blink(t)), things, shake=hit(t, t0+.1, 7))
    pop(c, t, 13.66, 15.1, 'cat', 'Monday, this corner.', 540, 985, 92); pop(c, t, 15.2, 16.55, 'cat', 'Tuesday, this one.', 540, 985, 92)

def stuck(c, t):                                                               # 17.8 to 21.8
    sink = at(t, 17.95, 18.55)*(1-at(t, 20.35, 20.8)); tail = at(t, 19.35, 20.05)
    nod = 20*max(0, math.sin((t-21.1)*10)) if 21.1 < t < 21.75 else 0
    flat_ = sink > .55
    pos = (mixn(0, 110, sink) + 90*at(t, 20.7, 21.0), 430*sink+breath(t)+150*at(t, 20.7, 21.0)*.6+nod, 10*sink+5*at(t, 20.7, 21.0))
    def she(c):
        if flat_: bent_back(c)
        else: woman(c, at=pos, look=(.7, 1) if t < 21.45 else (-.5, .8), worry=1 if t < 19 else .1, sure=1 if t > 20 else 0, lids=blink(t))
    def things(c):
        book(c, .75)
        if flat_: neck_link(c, 610, 1000, 628, 1060); head_down(c, 630, 1086+22*(1-clamp((sink-.55)/.45))*-3, 6)
        cat_flat(c, tail_over=max(.001, tail), tail_dy=-12, turn=keys(t, [(17.8,0),(18.5,0),(18.75,1)]), lid=max(.46, blink(t)), head=(356, 1232+3*math.sin(t*1.7), 3*at(t,18.5,18.75)), up=at(t,18.5,18.75)*(1-at(t,19.25,19.4)))
    stage(c, t, 'N', '5', she, things, cam_at(t))
    pop(c, t, 18.58, 19.5, 'cat', 'Too hard?', 560, 760, 100); pop(c, t, 19.68, 21.05, 'cat', 'Then half of it.', 560, 985, 92)

def last(c, t):                                                                # 21.8 to 24.6
    turn = at(t, 22.25, 22.85)
    def things(c):
        with G(c, -22, 1514*.2, .8):
            book(c, .9+.1*turn, ())
            if 0 < turn < 1:                                                   # the last page goes over
                a = math.pi*turn; w = math.cos(a)*440; h = math.sin(a)*150
                pg = smooth([(540, 1250), (540+w*.5, 1236-h*.8), (540+w, 1230-h), (540+w*1.02, 1480-h), (540+w*.5, 1462-h*.7), (540, 1478)], k=.3)
                soft(c, moved(pg, 0, 18), '#3a1a18', .35, 12); fill(c, pg, B.L.lit('#fbf0d6')); fill(c, minus(pg, moved(pg, -5, 4)), B.L.rim, .7)
                with Clip(c, pg):
                    for i in range(8): line(c, poly([(540+w*.12, 1262+i*27-h*.5), (540+w*.9, 1252+i*27-h)], False), '#6a4a48', 5, .5)
        if turn >= 1:
            with G(c, 592, 1408, 1, 1): fill(c, rect(-112, -84, 232, 104, 8), B.L.mid('#fbf0d6', .92)); words(c, 'THE END', 0, -14, 60, '#b8322a', w=196)
        cat_sit(c, 938, 1470, .94, turn=-1, lid=max(.5, blink(t+.4)), tail=.3*max(0, math.sin(t*2.2)), head=(0, 6*at(t,22.0,22.3)*(1-at(t,22.9,23.1)), 0))
    stage(c, t, 'E', '1', lambda c: woman(c, at=(0, breath(t), 0), look=keys(t, [(21.8,(.8,.8)),(22.2,(.3,1)),(22.9,(-.5,1)),(23.3,(-.3,1)),(23.7,(.9,.7))]), worry=.2*(1-at(t,23.5,23.8)), shock=.35*at(t,22.8,23.0)*(1-at(t,23.6,23.8)), sure=1 if t > 23.7 else 0, lids=blink(t)), things)
    pop(c, t, 22.75, 24.6, 'cat', 'Look at that.', 400, 965, 84); pop(c, t, 23.6, 24.6, 'cat', 'No book left.', 400, 1065, 84)

def passed(c, t):                                                              # 24.6 to 31
    up = back((t-24.6)/.34); ar = at(t, 24.85, 25.12, lambda x: x*x); leave = at(t, 26.2, 26.42)
    hop = clamp((t-26.3)/.5); spin = clamp((t-26.8)/.3); loaf = t >= 27.12
    def things(c):
        dy = -210*(1-ar)
        k = leave; x, y, r, s_ = [mixn(a, b, k) for a, b in zip((533, 1306, -1, 1.08), (620, 1392, 12, .72))]
        col = '#c98a4a'
        if t > 24.8:
            if leave < 1:
                o = -130*leave
                sleeve(c, [(300,1020),(206,1178+dy*.5+o*.3),(250+20*leave,1274+dy+o)], 70, col); sleeve(c, [(710,1020),(826,1178+dy*.5+o*.3),(812-20*leave,1274+dy+o)], 72, col)
            paper(c, x, y+dy, r, s_)
            if leave < 1:
                o = -130*leave; kd = 'grip' if leave < .15 else 'down'
                hand(c, 236+20*leave, 1282+dy+o, 90+70*leave, -1, kd, .95); hand(c, 826-20*leave, 1282+dy+o, -90-70*leave, 1, kd, .95)
        if t > 26.3 and not loaf:
            n = hop*3; x_ = mixn(-230, 500, hop); kx = math.cos(2*math.pi*ease(spin))
            with G(c, x_, 0, 1, kx=math.copysign(max(.55, abs(kx)), kx)): cat_sit(c, 0, 1460-70*abs(math.sin(math.pi*n))*(hop < 1), 1.06, 6*math.cos(math.pi*n)*(hop < 1), turn=.9*(1-spin), tail=.6)
        if loaf: squash(c, land(t, 27.12), lambda: cat_loaf(c, 500, 1462, .98, lid=.5-.2*(1-at(t,27.5,27.62)), turn=.35*(1-at(t,27.5,27.62)), up=1-at(t,27.5,27.62)), 500, 1480)
    w_ = keys(t, [(24.6,(0,.3)),(25.2,(0,.5)),(26.2,(0,.5)),(26.45,(-1,.8)),(27.1,(0,1))])
    stage(c, t, 'M', '0' if t < 26.35 else None, lambda c: woman(c, at=(0, 620*(1-up)+breath(t)+10*max(0, math.sin((t-25.1)*11))*(1 if 25.1 < t < 26.15 else 0), 0), coat=True, happy=1 if t < 27.12 else 0, sure=1 if t > 28.3 else 0, shock=.5*at(t,27.1,27.2)*(1-at(t,28.2,28.3)), worry=.5*at(t,27.2,27.4), look=w_, lids=max(blink(t), .3*at(t,28.2,28.4))), things, shake=hit(t, 25.12, 14)+hit(t, 27.12, 15), cup_y=max(0, hit(t, 25.12, 18)))
    pop(c, t, 25.16, 26.3, 'woman', 'I passed!', 740, 440, 112)
    pop(c, t, 27.25, 28.9, 'cat', 'We passed.', 292, 400, 108)
    pop(c, t, 28.95, 99, 'cat', "What's your", 275, 350, 80); pop(c, t, 28.95, 99, 'cat', "cat's name?", 275, 444, 80)
    if t > 29.3:                                                                # a small signature under the question
        a = .01+.99*at(t, 29.3, 29.6); mark(c, 112, 532, 27, a)
        f_ = sk.Font(sk.Typeface('Helvetica Neue', sk.FontStyle.Bold()), 44); c.drawString('halve', 152, 547, f_, sk.Paint(AntiAlias=True, Color4f=c4('#35242c', a)))

def mark(c, x, y, r_, a):
    """The Halve mark, from its own file's shapes."""
    with G(c, x-r_, y-r_, r_/32, alpha=a if a < 1 else None):
        with Clip(c, circle(32, 32, 32)):
            fill(c, rect(0, 0, 64, 64), '#12140f')
            fill(c, P('M0 0H64V12H44V24H30V36H16V48H0Z'), '#F1F2F0'); fill(c, P('M0 52H20V40H34V28H48V16H64V64H0Z'), '#D4FF3F')

PARTS = [(0, 11.0, first), (11.0, 13.6, bed), (13.6, 17.8, days), (17.8, 21.8, stuck), (21.8, 24.6, last), (24.6, END+1, passed)]
def draw(c, t): next(f for a, b, f in PARTS if a <= t < b)(c, t)
FADE = [(11.0, .05), (13.6, .12), (15.15, .12), (21.8, .05), (24.6, .05)]
@functools.lru_cache(maxsize=1)
def lut():
    x = np.linspace(0, 1, 256)
    s = x*x*(3-2*x)*.32 + x*.68                                                                 # a little more depth
    r = np.clip(s*1.015 + .010*np.sin(np.pi*x), 0, 1); g = np.clip(s*1.0, 0, 1); b = np.clip(s*.965 + .030*(1-x)**2, 0, 1)   # warm light, plum shadow
    return [(c*255+.5).astype(np.uint8) for c in (r, g, b)]
def grade(a):
    """The last colour pass: depth, warm light, plum shadows, a little more colour."""
    out = a.copy()
    for i, l in enumerate(lut()): out[..., i] = l[a[..., i]]
    v = out[..., :3].astype(np.float32); m = v.mean(-1, keepdims=True); out[..., :3] = np.clip(m + (v-m)*1.07, 0, 255)
    return out
def image(t):
    s = sk.Surface(round(W*K), round(H*K)); c = s.getCanvas(); c.scale(K, K); c.clear(0xFF000000)
    draw(c, t)
    for j, d in FADE:                                                           # the old evening melts into the new one
        if j <= t < j+d:
            p = sk.Paint(); p.setAlphaf(1-(t-j)/d); c.saveLayer(None, p); draw(c, j-1/120); c.restore()
    finish(c, int(t*30), grain=.22, vignette=S.T.vig)
    a = s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
    return grade(a) if os.environ.get('GRADE', '1') == '1' else a
def part(a):
    import render; i, t0, t1, fps, out, fast = a
    f = f'{out}.p{i:02d}.mp4'; render.film(image, f, t0, t1, round(W*K), round(H*K), fps, samples=(lambda t: 7 if (1.62 < t < 1.9 or 0 < t < .24) else 1) if fast else (lambda t: 1), crf=15); return f
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--out'); a.add_argument('--fps', type=int, default=30); a.add_argument('--sheet', nargs='*', type=float); a.add_argument('--blur', action='store_true'); a.add_argument('--n', type=int, default=8); o = a.parse_args()
    if o.sheet is not None:
        ts = o.sheet; w, h = round(W*K), round(H*K); cols = min(8, len(ts)); rows = -(-len(ts)//cols)
        with cf.ProcessPoolExecutor(o.n) as e: ims = list(e.map(image, ts))
        g = np.zeros((rows*h, cols*w, 4), np.uint8); g[..., 3] = 255
        for i, im in enumerate(ims): g[i//cols*h:(i//cols+1)*h, i % cols*w:(i % cols+1)*w] = im
        sk.Image.fromarray(g, colorType=sk.kRGBA_8888_ColorType).save(o.out, sk.kJPEG, 88)
    else:
        m = 24; cut = [round(END*i/m*o.fps)/o.fps for i in range(m+1)]
        with cf.ProcessPoolExecutor(o.n) as e: fs = list(e.map(part, [(i, cut[i], cut[i+1], o.fps, o.out, o.blur) for i in range(m)]))
        l = o.out+'.txt'; open(l, 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in fs))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', '-movflags', '+faststart', o.out], check=True)
        for f in fs+[l]: os.remove(f)
