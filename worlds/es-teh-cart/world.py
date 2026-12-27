"""The hot street, and the cool shade when the cart's umbrella arrives. No people.
python3 world.py            writes hot.svg, turning.svg, shade.svg
frame(u): u 0 = full sun, 1 = settled in the shade. Call it once per film frame for the change (0.75 s in the film)."""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'sprites', 'es-teh'))
import es_teh as E
from es_teh import *

FILTERS = ('<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>'
           '<filter id="spot" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="6"/></filter>'
           '<filter id="edge" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1300" height="2120"><feGaussianBlur stdDeviation="11"/></filter>'
           '<filter id="ramp" filterUnits="userSpaceOnUse" x="-600" y="-200" width="3400" height="2320"><feGaussianBlur stdDeviation="30"/></filter>')


def hot():
    return wall(HOT) + street('#D64B2D', '#BA3D25', '#8E2A1E', '#8A7370', '#B89A92')


def shade_back():
    return wall(SHADE) + sun_dots() + street('#478064', '#32634B', '#2E1A26', '#6F7478', '#9AA0A3')


def cart(glasses=1):
    return (counter() + wheels(50, 0) + serbet() + sirup() + cup(575, 1335) + ICE_IN(ice(675, 1290, 230, 150))
            + baskom() + cups_stack(glasses))


def slant(top, bot):
    """what is left of the sun: a soft slanted strip at the left, never a hard upright seam"""
    return (f'<g filter="url(#edge)"><path d="M-80 -80 H{top:.0f} L{bot:.0f} 1340 H-80Z" fill="{HOT["wall"]}"/>'
            f'<path d="M-80 1330 H{bot:.0f} L{bot - 6:.0f} 1990 H-80Z" fill="{HOT["low"]}"/></g>')


def frame(u):
    """-> (defs, body)"""
    E.DEFS.clear(); E._n[0] = 0
    roll = 1 - (1 - cl(u)) ** 3                       # the cart rolls in fast and settles slowly
    dx = 1120 * (1 - roll)
    settle = ph(u, .73, 1.0)
    top = dx + lerp(0, 90, settle)
    bot = top - lerp(408, 80, settle)
    o = [hot()]
    if roll > 0:
        E.DEFS.append(f'<mask id="sweep" maskUnits="userSpaceOnUse" x="-100" y="0" width="1280" height="1920">'
                      f'<path d="M{top:.0f} -100 L{bot:.0f} 2020 H2600 V-100Z" fill="#fff" filter="url(#ramp)"/></mask>')
        o.append(f'<g mask="url(#sweep)">{shade_back()}</g>')
        o.append(g(umbrella(0, es=False) + pole() + sign() + cart(), f'translate({dx:.1f} 0)'))
    if u >= 1:
        o = [shade_back(), slant(90, 10), umbrella(0, es=False) + pole() + sign() + cart()]
    return FILTERS + ''.join(E.DEFS), ''.join(o)


def svg(u):
    defs, body = frame(u)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>{defs}</defs>{body}</svg>\n'


if __name__ == '__main__':
    for name, u in (('hot', 0), ('turning', .25), ('shade', 1)):
        open(os.path.join(HERE, name + '.svg'), 'w').write(svg(u))
    print('hot.svg turning.svg shade.svg')
