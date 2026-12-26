"""Ground, steps and camera numbers that timeline.py reads (from the first version of the film's way). Plain Python."""
import bisect, math, sys


def s01(t):
    t = min(1., max(0., t)); return t * t * (3 - 2 * t)


SLOPE = [(0, .03), (8.0, .03), (10.5, .92), (11.7, .92), (13.5, .14), (17.1, .14), (18.9, 1.0), (21.0, 1.0), (22.7, .15), (40, .15)]


def slope(r):
    if r <= 0: return 0.
    for (a, u), (b, v) in zip(SLOPE, SLOPE[1:]):
        if r <= b: return u + (v - u) * s01((r - a) / (b - a))
    return SLOPE[-1][1]


_N, _R0, _R1 = 7000, -30., 40.
_H = [0.]
for _i in range(1, _N + 1): _H.append(_H[-1] + slope(_R0 + (_R1 - _R0) * (_i - .5) / _N) * (_R1 - _R0) / _N)
_z0 = _H[int(round((0 - _R0) / (_R1 - _R0) * _N))]; _H = [h - _z0 for h in _H]


def ground(r):
    u = (r - _R0) / (_R1 - _R0) * _N; i = max(0, min(_N - 1, int(u))); return _H[i] + (_H[i + 1] - _H[i]) * (u - i)


def land(x, r):
    """The hill in two directions. Up on the ledge the ground falls away on the picture's left (x under .95), so the way down is seen."""
    z = ground(r); d = max(0., .95 - x) * s01((r - 16.5) / 2.5); return max(min(z, .05), z - 1.15 * d ** 1.25)


# ------------------------------------------------------------------ the places
POLE = (-.95, 0., 0.); FS = .90                                   # flag 1: pole foot, size (pole 2.0 m, cloth 0.9 x 0.6 m)
PILE_AT = (.45, -.55); PILE_R = .85                               # leaf pile. Not there in the morning: the two gusts blow it together against the flag, seen small from 5.5 s on
FIRE = (.80, 1.15); BAG_OFF = (-1.28, -.22); SEAT = (-.24, .30)
LAKE_Y = (3.5, 26.0); LAKE_Z = -.22


def plants(r0, v, t0, t1, cad=2.0, first=0):
    out = []; k = -3
    while t0 + k / cad < t1 + 3 / cad: out.append(((k + first) % 2, t0 + k / cad, r0 + v * k / cad + v / cad * .52)); k += 1
    return out


WALKS = [dict(name='past the flag', r0=.55, v=1.0, t0=1.5, t1=4.0, hip=.66), dict(name='on the bench', r0=13.6, v=.9, t0=4.0, t1=5.5, hip=.65, first=1)]
for _w in WALKS: _w['P'] = plants(_w['r0'], _w['v'], _w['t0'], _w['t1'], first=_w.get('first', 0))


LIP_H, LIP_L, LIP_AT = .17, .55, 15.55                            # a lip of mud at the end of the bench: it throws him, once, briefly


def _lip(r):
    u = (r - LIP_AT) / LIP_L
    if u >= 0: return LIP_H * max(0., 1 - u) if u < 1 else 0.
    return LIP_H * max(0., 1 + (r - LIP_AT) / .06)                 # the far side drops away sharply


_ground_plain = ground


def ground(r): return _ground_plain(r) + _lip(r)
