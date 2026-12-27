"""A photo lands with a camera flash: white for a frame or two, the print settles and then holds still, a word pops.
No packages. Every function takes the film second t, so any frame can be drawn alone."""
import math

FPS = 30


def clamp(u):
    return min(1.0, max(0.0, u))


def ease_out(u):
    return 1 - (1 - clamp(u)) ** 3


def flash_opacity(t, t0, hold=2, fade=8, peak=1.0, fps=FPS):
    """how white the screen is: peak for `hold` frames from t0, then gone over `fade` frames"""
    f = (t - t0) * fps
    if not -.01 <= f < hold + fade: return 0.0
    return clamp(peak if f < hold - .01 else peak * (1 - (f - hold + 1) / (fade + 1)))


def flash(t, t0, w=1080, h=1920, colour='#FFFDF5', **kw):
    a = flash_opacity(t, t0, **kw)
    return f'<rect x="0" y="0" width="{w}" height="{h}" fill="{colour}" opacity="{a:.2f}"/>' if a else ''


def land(t, t0, t1, scale=(1.12, 1.0), turn=(7.0, 2.0)):
    """(scale, degrees) of a print that drops into place between t0 and t1, fast first, then dead still"""
    u = ease_out((t - t0) / (t1 - t0))
    return scale[0] + (scale[1] - scale[0]) * u, turn[0] + (turn[1] - turn[0]) * u


def pop(t, t0, amp=.12):
    """(sx, sy): a squash that settles, for the word above the print"""
    u = t - t0
    if u < 0 or u > .55: return 1.0, 1.0
    q = amp * math.exp(-u * 7) * math.cos(u * 26)
    return 1 + q, 1 - q


def placed(inner, scale, turn, at=(540, 935), middle=(540, 960)):
    """put the drawing's middle on `at`, scaled and turned"""
    return (f'<g transform="translate({at[0]} {at[1]}) rotate({turn:.2f}) scale({scale:.4f}) '
            f'translate({-middle[0]} {-middle[1]})">{inner}</g>')


def scaled(inner, sx, sy, cx, cy):
    return f'<g transform="translate({cx} {cy}) scale({sx:.4f} {sy:.4f}) translate({-cx} {-cy})">{inner}</g>'
