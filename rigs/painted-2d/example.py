"""Eleven seconds that show the whole rig: parallax, the blade that cuts to the next day, slow motion, three memories joined by one light, the crack that starts small.
  python3 example.py film out.mp4 [scale .5] [fps 30]
  python3 example.py stills FOLDER           the pictures for the README"""
import math
import sys
from dataclasses import replace

import camera as cam
import changes as ch
import light as lt
import memories as me
import poses as ps
import world as wd
from camera import key_cam, look_at, px, shake, slow
from figure import act
from kit import H, W, G, clamp, finish, into, out, pixels, surface
from render import film
from world import DAYS

HIT1, HIT2 = 1.10, 2.10                                                  # two days, two strikes
SLOW, M1, M2, M3, EYES, FALL, HIT3, END = 3.00, 3.80, 5.10, 6.30, 7.60, 8.20, 9.10, 11.0
CHANGE = .17                                                             # half of a change by light
WET = dict(wet=1)


def swing(h, quick=.24):
    return [(h - quick - .30, ps.LIFT), (h - quick - .18, ps.OVER, lambda x: x), (h - quick - .08, ps.GUARD, out), (h - quick, ps.GUARD), (h - quick * .66, ps.OVER, into), (h - quick * .33, ps.SWING, lambda x: x), (h, ps.HIT, lambda x: x)]


def pose_days(t):
    return act(t, [(0, ps.GUARD)] + swing(HIT1)[3:] + [(HIT1 + .12, ps.HIT)] + swing(HIT2) + [(HIT2 + .2, ps.HIT), (HIT2 + .75, replace(ps.RIGHT, wet=0), out), (99, replace(ps.RIGHT, wet=0))])


def days(c, t):
    """Two days. The camera glides, so hills, castle and grass slide at their own speed."""
    m = key_cam(t, [(0, look_at(540, 900, 540, 900, 1.0)), (SLOW, look_at(560, 850, 545, 900, 1.24))])
    m = replace(m, x=m.x - 40 + 90 * t / SLOW, shake=shake(t, (HIT1, HIT2)))
    p, late = pose_days(t), pose_days(t - cam.LAG)

    def day(name, n):
        return lambda c_: cam.field(c_, t, m, DAYS[name], replace(p, wet=1.0 if name in ('rain', 'storm') else 0), late=late, cuts=n, fresh=0)
    if t < (HIT1 + HIT2) / 2:
        ch.blade_cut(c, t, HIT1, m, p, day('rain', 6), day('sun', 7))
    else:
        ch.blade_cut(c, t, HIT2, m, p, day('sun', 13), day('storm', 27))


# slow motion: film second -> second of the storm. The strike would take .2 s, here it takes .9
STORM = [(SLOW, 0.0), (M1 + CHANGE, .10), (EYES - CHANGE, .12), (FALL, .30), (HIT3 - .25, .43), (HIT3, .50)]
STRIKE = .50


def pose_storm(u):
    g = replace(ps.RIGHT, brow=(12, -4), clench=1, eye=.95)
    return act(u, [(0, ps.RIGHT), (.12, ps.RIGHT), (.24, g), (.30, g), (.37, replace(ps.OVER, ffoot=(360, 0, 0), **WET), into), (.41, replace(ps.OVER, x=16, sword=(-400, -1660, -20), elbow=(-1, -1), nfoot=(-240, -20, -4), ffoot=(360, 0, 0), **WET), lambda x: x),
                   (.44, replace(ps.SWING, ffoot=(360, 0, 0), **WET), lambda x: x), (STRIKE, ps.LAND, lambda x: x), (STRIKE + .07, ps.LAND), (STRIKE + .42, ps.THROUGH, out)])


def storm(c, t):
    u = slow(t, STORM) if t < HIT3 else STRIKE + (t - HIT3) * .45
    wide, face = look_at(560, 850, 545, 900, 1.24), look_at(585, 650, *px(-150, -1400), 4.3)
    wood = look_at(540, 800, *px(-996, wd.CUT_Y), 3.1)
    m = key_cam(t, [(SLOW, replace(wide, x=wide.x + 50)), (M1 + CHANGE, face, into), (FALL, face), (HIT3, look_at(600, 790, *px(-420, -1090), 1.34)), (HIT3 + .12, look_at(600, 790, *px(-420, -1090), 1.34)), (HIT3 + .95, wood)])
    q = t - HIT3
    d = DAYS['storm']
    if q >= 0:
        line, sides, light = ch.crack_steps(q)
        wd.BREAK[0] = (line, sides, light)
        m = replace(m, shake=shake(t, (HIT3, HIT3 + .28, HIT3 + .76, HIT3 + 1.07, HIT3 + 1.40), .8))
    cam.field(c, u, m, d, pose_storm(u), late=pose_storm(u - .05), cuts=28 if q >= 0 else 27, bolt=.8 * cam.flash(t, EYES - .1, .8), still=clamp(q * 6), crack=1e-4 if q >= 0 else 0, light=1)
    wd.BREAK[0] = None


# where the sun and the moon really stand in the three memories, and the light in his eye
LIGHT = {1: (560, 850, 118, '#fff3cf'), 2: (560, 122, 52, '#e6ecfa'), 3: (610, 940, 250, '#ffcf7a'), 4: (712, 412, 9, '#fff6e0')}


def picture(t, k=1.0):
    s = surface(k)
    c = s.getCanvas()
    c.clear(0xFF000000)
    if t < SLOW:
        days(c, t)
    else:
        marks = [SLOW, M1, M2, M3, EYES]
        draw = [storm] + [None] * 3 + [storm]

        def part(i):
            if draw[i]:
                return lambda c_: draw[i](c_, t)
            a, b = marks[i], marks[i + 1]
            return lambda c_: me.SCENES[i - 1](c_, clamp((t - a + CHANGE) / (b - a + 2 * CHANGE)), t - a + .4)
        n = next((i for i in range(1, 5) if abs(t - marks[i]) < CHANGE), None)
        if n is None:
            part(max(i for i in range(5) if t >= marks[i]))(c)
        elif n == 1:
            ch.flash_to(c, (t - marks[1] + CHANGE) / (2 * CHANGE), part(0), part(1))
        else:
            ch.carried_light(c, (t - marks[n] + CHANGE) / (2 * CHANGE), part(n - 1), part(n), LIGHT[n - 1], LIGHT[n])
    finish(c, int(t * 12), grain=.22, vignette=.66)
    return pixels(s)


def samples(t):
    return 8 if any(h - .20 < t < h + .06 for h in (HIT1, HIT2)) else 4 if HIT3 - .3 < t < HIT3 + .03 else 1


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    if sys.argv[1] == 'film':
        k, fps = float(sys.argv[3]) if len(sys.argv) > 3 else .5, int(sys.argv[4]) if len(sys.argv) > 4 else 30
        film(lambda t: picture(t, k), sys.argv[2], 0, END, round(W * k), round(H * k), fps, samples)
    else:
        import cv2
        import numpy as np
        f = sys.argv[2]
        row = lambda ts, k=.25: np.hstack([picture(t, k)[:, :, 2::-1] for t in ts])
        cv2.imwrite(f'{f}/preview.png', np.vstack([row((.4, 1.02, 1.5, 2.04, 2.6, 3.5)), row((4.3, 5.7, 6.9, 8.0, 8.85, 10.6))]))
        cv2.imwrite(f'{f}/preview-light.png', row([M2 + d for d in (-.16, -.10, -.03, .03, .09, .16)] + [M3 + d for d in (-.03, .05, .12)], .2))
        cv2.imwrite(f'{f}/preview-crack.png', row([HIT3 + d for d in (.02, .34, .70, .90, 1.12, 1.32, 1.7)], .22))
