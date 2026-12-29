"""Puts it all together. apply(t) sets everything at one moment from timeline.py (t is real time)."""
import bpy
from mathutils import Vector as V
import kit as K
import camlight as C
import timeline as T
import angkot, street, people, rooster, letters


class Scene:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        K.MATS.clear(); letters.FONTS.clear(); letters.MESH.clear()
        s.rig = C.Rig(); s.cabin = angkot.Cabin(); s.street = street.Street()
        s.who = {k: people.Person(k) for k in ('MAS', 'BAPAK', 'SOPIR')}
        s.ayam = rooster.Rooster(); s.words = letters.Words()
        letters.label('DOA IBU', .034, '17625F', None, (0, angkot.WALL_BACK - .022, 1.578), cond=True)
        g = K.G()
        g.ball((0, 0, 0), .011); g.cap((0, 0, 0), (0, 0, .032), .0095, .001)
        s.sweat = g.obj('sweat', K.mat('A8DCF0', .1, None, emit=.3), None, melt=.0025)

    def apply(s, t):
        mas, bap, sop, ay = T.mas(t), T.bapak(t), T.sopir(t), T.ayam(t)
        if t < T.NT(4.04):                                             # BAPAK waits outside the first picture, all of him
            dx = bap['head'][0] - T.SEAT_HEAD['S1'][0]
            for k in ('hip', 'handR', 'handL'): bap[k] = (bap[k][0] + dx, *bap[k][1:])    # no hand of his left behind
        s.cabin.set(t); s.street.set(t); s.words.set(t)
        s.who['MAS'].set(mas); s.who['BAPAK'].set(bap)
        sop['visible'] = T.front_on(t) and t >= T.HIT['leave']; sop['out'] = False
        s.who['SOPIR'].set(sop)
        s.ayam.set(ay, bag=bap.get('bag'))
        s.sweat.hide_render = not mas.get('sweat')
        if mas.get('sweat'): s.sweat.location = s.who['MAS'].head.root.matrix_world @ V((.135, .105, .055))
        focus, stop = s.focus(t, mas, bap, ay)
        s.rig.set(t, focus, stop)

    def focus(s, t, mas, bap, ay):
        head, other = V(mas['head']), V(bap['head'])
        if t < T.NT(2.1): return head * .55 + V(ay['head']) * .45, 4.0
        if t < T.NT(12.4): return (head + other) / 2, 4.0
        if t < T.HIT['leave']: return (head + other) / 2, 2.8
        if t >= T.T_OUT: return other.lerp(V((.55, 4.0, 1.0)), .35), 11.0   # MAS outside stays readable
        if t < T.HIT['cap'] + .6:
            f = max(0, min(1, (t - T.HIT['leave']) / (T.HIT['cap'] - T.HIT['leave'])))
            return head.lerp(V((0, -1.62, 1.17)), f), 2.8
        return other, 2.8
