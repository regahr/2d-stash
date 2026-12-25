"""The camera work of "The squire": one camera in a world of flat layers, and a clock that can go slow.
Depth: every layer has a distance D, the hero stands at 1. The camera has a place (x, y) and goes forward (z).
    screen = middle + (place - camera) * S / (D - z)
So no layer has a hand-made speed. Far things hardly move, near things rush past, and a push really goes through the world."""
import math

import figure as fg
import hands as hd
import world as wd
from figure import replace
from kit import H, W, circle, clamp, ease, ink
from world import AX, AY, GROUND, HOME, S, Cam, G, Layer, begin, look_at

LAG = .10                                                                # cloth and hair are this much later than the body


def key_cam(t, ks):
    """Camera between marks (time, Cam, curve). The zoom is even to the eye, and the place follows the zoom, so nothing drifts sideways."""
    if t <= ks[0][0]:
        return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t < b[0]:
            f = b[2] if len(b) > 2 else ease
            u = f((t - a[0]) / (b[0] - a[0]))
            p, q = a[1], b[1]
            mp, mq = 1 / (1 - p.z), 1 / (1 - q.z)
            m = mp * (mq / mp) ** u
            v = u if abs(mq - mp) < 1e-6 else (1 / mp - 1 / m) / (1 / mp - 1 / mq)
            return Cam(p.x + (q.x - p.x) * v, p.y + (q.y - p.y) * v, 1 - 1 / m, p.roll + (q.roll - p.roll) * u)
    return ks[-1][1]


def px(x, y):
    """Figure units to a place in the wide view. look_at(screen x, screen y, *px(...), how big) then aims at a part of the body."""
    return HOME + x * S, GROUND + y * S


def shake(t, hits, k=1.0):
    """A hit goes through the camera and dies within a fifth of a second."""
    x = y = 0.0
    for h in hits:
        u = t - h
        if 0 <= u < .22:
            a = 9 * k * (1 - u / .22) ** 2
            x, y = x + a * math.sin(u * 190), y + a * .8 * math.cos(u * 150)
    return x, y


def slow(t, marks):
    """Slow motion. marks: [(film second, world second)]. Between two marks the world runs evenly. Draw everything (body, rain, cloth) from the world second."""
    if t <= marks[0][0]:
        return marks[0][1] + t - marks[0][0]
    for (a, p), (b, q) in zip(marks, marks[1:]):
        if t < b:
            return p + (q - p) * (t - a) / (b - a)
    return marks[-1][1] + t - marks[-1][0]


def flash(t, at0, dur=.55):
    """Lightning: full at once, a short dip, a second beat, then it dies."""
    u = t - at0
    if u < 0 or u > dur:
        return 0.0
    return 1.0 if u < .07 else .45 if u < .13 else .9 if u < .19 else max(0.0, .9 * (1 - (u - .19) / (dur - .19)) ** 1.7)


def head_place(pose, cam):
    """Middle and size of his face on the screen. Thick drops never cross it."""
    x, y = fg.solve(pose)['skull']
    X, Y = px(x - 60, y)
    k = 1 / (1 - cam.z)
    return AX + (X - AX) * k - cam.x * S * k, AY + (Y - AY) * k - cam.y * S * k, 210 * S * k


def shadow(c, x, w, a):
    """Contact shadow. It ties him to the ground."""
    c.save()
    c.translate(x, 8)
    c.scale(1, .07)
    c.drawCircle(0, 0, w * .62, ink('#02030a', a, blur=40))
    c.restore()


def field(c, t, cam, d, pose=None, late=None, cuts=0, fresh=0.0, bolt=0.0, still=0.0, crack=0.0, light=0.0, L=None, dress=fg.SQUIRE, over=None):
    """The whole field at one moment, back to front: sky 40, hills 8 to 11, castle 6, fence 2.6, ground 1.7 to 1, hero 1, grass .62, rain in four depths between them."""
    L = L or d.L
    free = head_place(pose, cam) if pose else None
    begin(c, cam)
    wd.sky(c, cam, d, t, bolt)
    wd.hills(c, cam, d, t)
    wd.castle(c, cam, d, t)
    wd.rain(c, d, t, 0, 1, still, flash=bolt)
    wd.haze(c, d, 1010 - cam.y * S * .16, .30 + .3 * d.fog)
    wd.field(c, cam, d, t)
    wd.rain(c, d, t, 1, 1, still, flash=bolt)
    wd.ground(c, cam, d, t)
    wd.post(c, cam, d, cuts, new=fresh, crack=crack, L=L, light=light)
    with Layer(c, cam, 1.0):
        with G(c, HOME, GROUND, S):
            if pose:
                shadow(c, pose.x + 20, 520, .62)
                fg.draw(c, L, pose, d=dress, blade=660, late=late, wind=d.wind * (1 - still), t=t)
            if over:
                over(c)
    wd.rain(c, d, t, 2, 1, still, flash=bolt, free=free)
    wd.front(c, cam, d, t)
    c.restore()
    wd.rain(c, d, t, 3, .9, still, flash=bolt, free=free)
