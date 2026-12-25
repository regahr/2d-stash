"""Scene changes that belong to the story. Each one has something that goes on from the old picture into the new one."""
import math

from camera import px
from kit import Clip, H, W, circle, clamp, ease, fill, glow, line, mix, moved, poly, rect
from world import AX, AY, S


def blade_side(cam, pose, off):
    """The line of his blade across the whole picture. Returns the side that belongs to the next scene, and the line itself."""
    gx, gy, ga = pose.sword
    k = 1 / (1 - cam.z)
    X, Y = px(gx, gy)
    x, y = AX + (X - AX) * k - cam.x * S * k + cam.shake[0], AY + (Y - AY) * k - cam.y * S * k + cam.shake[1]
    a = math.radians(ga)
    dx, dy, nx, ny = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
    x, y = x + nx * off, y + ny * off
    p, q = (x + dx * 3000, y + dy * 3000), (x - dx * 3000, y - dy * 3000)
    return poly([p, q, (q[0] + nx * 6000, q[1] + ny * 6000), (p[0] + nx * 6000, p[1] + ny * 6000)]), poly([p, q], False)


def blade_cut(c, t, hit, cam, pose, before, after):
    """The strike cuts the picture open, and the next day is behind the cut. .20 s before the hit to .10 s after it. before(c), after(c) draw the two scenes with the SAME pose and camera."""
    if t < hit - .20:
        before(c)
        return
    if t >= hit + .10:
        after(c)
        return
    before(c)
    off = 760 * (1 - (t - hit + .20) / .18) ** 2 if t < hit - .02 else -2600 * ((t - hit + .02) / .12) ** 1.6
    side, ln = blade_side(cam, pose, off)
    with Clip(c, side):
        after(c)
    a = 1 - .5 * clamp((t - hit) / .10)
    line(c, ln, '#fff3cf', 56, .22 * a, blur=18, blend='screen')
    line(c, ln, '#fffaf0', 8, a, cap='butt')
    line(c, moved(ln, 5, 9), '#0a0c18', 6.4, .55 * a, cap='butt')


def carried_light(c, q, before, after, a, b):
    """One light goes on, all else is dark: the evening sun becomes the moon, the moon the red sun, the sun a point in an eye.
    q 0 to 1 over about a third of a second. a, b: (x, y, radius, colour) of the light in the old and in the new scene. They must sit exactly on the drawn sun or moon."""
    (before if q < .5 else after)(c)
    fill(c, rect(0, 0, W, H), '#04050b', clamp((1 - abs(2 * q - 1)) * 2.1))
    e = ease((q - .22) / .56)
    al = clamp(min(q, 1 - q) / .20)
    x, y, r = a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, a[2] * (b[2] / a[2]) ** e
    glow(c, x, y, r * 3.2, mix(a[3], b[3], e), .5 * al)
    fill(c, circle(x, y, r), mix(a[3], b[3], e), al)


def flash_to(c, q, before, after, warm='#ffe2a0'):
    """Lightning goes white, then warm, and it is another time."""
    (before if q < .5 else after)(c)
    fill(c, rect(0, 0, W, H), mix('#ffffff', warm, clamp(q * 1.6)), (1 - abs(2 * q - 1)) ** .7)


def crack_steps(q, steps=((.28, .10, 0, .0), (.76, .25, .12, .18), (1.07, .46, .34, .40), (1.26, .72, .66, .65), (1.40, 1.0, 1.0, 1.0))):
    """After the blow: one little crack, a held breath, more, then all of it. q: seconds after the hit. Give the result to world.BREAK[0] while you draw, then set it back to None.
    steps: (second, how far the line has cracked, side cracks, light). Returns (line, sides, light)."""
    l = s = g = 0.0
    for a, l1, s1, g1 in steps:
        u = 1 - (1 - clamp((q - a) / .06)) ** 3
        l, s, g = l + (l1 - l) * u, s + (s1 - s) * u, g + (g1 - g) * clamp((q - a) / .22)
    return max(1e-4, l), s, g
