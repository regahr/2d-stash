"""Small SVG helpers."""
import math

DEFS = []
_n = [0]


def reset():
    DEFS.clear(); _n[0] = 0


def uid():
    _n[0] += 1
    return f'i{_n[0]}'


def path(d, fill='none', stroke=None, w=0, extra=''):
    s = f' stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ''
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'


def line(d, col, w, extra=''):
    return path(d, 'none', col, w, extra)


def rect(x, y, w, h, fill, r=0, extra=''):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" {extra}/>'


def ell(cx, cy, rx, ry):
    return f'M{cx-rx:.1f} {cy:.1f}a{rx:.1f} {ry:.1f} 0 1 0 {2*rx:.1f} 0a{rx:.1f} {ry:.1f} 0 1 0 {-2*rx:.1f} 0Z'


def g(inner, tr='', extra=''):
    return f'<g transform="{tr}" {extra}>{inner}</g>'


def clipped(d, inner):
    i = uid()
    DEFS.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    return f'<g clip-path="url(#{i})">{inner}</g>'


def grad(stops, x1=0, y1=0, x2=0, y2=1):
    i = uid()
    s = ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    DEFS.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>')
    return f'url(#{i})'


def radial(stops, cx=.5, cy=.5, r=.5):
    i = uid()
    s = ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    DEFS.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>')
    return f'url(#{i})'


def blur(n):
    i = uid()
    DEFS.append(f'<filter id="{i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{n}"/></filter>')
    return f'filter="url(#{i})"'


def svg(body):
    return ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg">'
            f'<defs>{"".join(DEFS)}</defs>{body}</svg>')


# ---- helpers for the making-step pictures (--step n) ----
import re as _re

_EL = _re.compile(r'<(path|rect)\b([^>]*?)/>')


def _attr(a, name):
    m = _re.search(r'(?<![\w-])%s="([^"]*)"' % name, a)
    return m.group(1) if m else None


def _bare(a):
    return _re.sub(r'\s(fill|stroke|stroke-width|stroke-linejoin|stroke-linecap|opacity|stroke-dasharray|style|filter)="[^"]*"', '', a)


def _figs(svg, fn):
    return _EL.sub(lambda m: fn(m.group(1), m.group(2)), svg)


def outline(svg, paper, ink, lw=5, keep=False):
    """only the lines: every shape in paper colour with an ink edge, every thick stroke as a hollow tube"""
    def f(tag, a):
        fill, w = _attr(a, 'fill'), float(_attr(a, 'stroke-width') or 0)
        b = _bare(a)
        own = (_attr(a, 'stroke') or ink) if keep else ink
        if fill != 'none':
            return f'<{tag}{b} fill="{paper}" stroke="{own}" stroke-width="{lw}" stroke-linejoin="round"/>'
        rnd = 'stroke-linecap="round" stroke-linejoin="round"'
        if w >= 22:
            return (f'<{tag}{b} fill="none" stroke="{ink}" stroke-width="{w}" {rnd}/>'
                    f'<{tag}{b} fill="none" stroke="{paper}" stroke-width="{w - 2 * lw}" {rnd}/>')
        return f'<{tag}{b} fill="none" stroke="{ink}" stroke-width="{min(w, lw)}" {rnd}/>'
    return _figs(svg, f)


def onecolour(svg, col):
    """bare shapes: everything in one colour, thin strokes gone"""
    def f(tag, a):
        fill, w = _attr(a, 'fill'), float(_attr(a, 'stroke-width') or 0)
        b = _bare(a)
        if fill != 'none':
            return f'<{tag}{b} fill="{col}"/>'
        if w >= 22:
            return f'<{tag}{b} fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
        return ''
    return _figs(svg, f)


def noline(svg):
    """flat colour without the edge lines"""
    def f(tag, a):
        if _attr(a, 'fill') != 'none':
            a = _re.sub(r'\s(stroke|stroke-width)="[^"]*"', '', a)
        return f'<{tag}{a}/>'
    return _figs(svg, f)
