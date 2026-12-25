"""Light for the squire film. One key light, one dark colour that fills the shadows, one thin rim.
Every drawing asks the light for its colours, so the same drawing works in lightning, lantern, sun, fog, moon and phone light."""
from dataclasses import dataclass, replace
from functools import lru_cache

from kit import mix, mul


@dataclass(frozen=True)
class Light:
    key: str = '#f7efdd'            # colour of the light
    amb: str = '#33457f'            # colour inside the shadows
    gain: float = 1.0               # strength of the light
    fill: float = .55               # strength inside the shadows
    bleach: float = .12             # how far the light washes the colour of the thing itself
    rim: str = '#f4ead2'
    face: str = 'front'             # where the light meets a face: front, below, back, top
    to: tuple = (.92, .38)          # the way the light travels on the screen (unit vector)
    haze: str = '#1f3a78'           # colour of the air far away

    def lit(self, base):
        return _lit(self, base)

    def shade(self, base):
        return _shade(self, base)

    def mid(self, base, k=.5):
        return mix(self.shade(base), self.lit(base), k)

    def gold(self):
        """Gold stays warm in the dark, also under a blue sky."""
        return self.lit('#d9a441'), mix(self.shade('#d9a441'), '#3a2412', .72)

    def far(self, base, d):
        """The same colour further away: 0 is near, 1 is lost in the air."""
        return mix(self.shade(base), self.haze, d)


@lru_cache(maxsize=16384)
def _lit(l, base):
    return mix(mix(mul(base, l.key, l.gain), mul(base, '#ffffff', l.gain), .38), l.key, l.bleach)      # blue stays blue in gold light


@lru_cache(maxsize=16384)
def _shade(l, base):
    return mul(base, l.amb, l.fill * 2)


def blend(a, b, k):
    """A light between two lights."""
    if k <= 0:
        return a
    if k >= 1:
        return b
    return replace(a, key=mix(a.key, b.key, k), amb=mix(a.amb, b.amb, k), rim=mix(a.rim, b.rim, k), haze=mix(a.haze, b.haze, k),
                   gain=a.gain + (b.gain - a.gain) * k, fill=a.fill + (b.fill - a.fill) * k, bleach=a.bleach + (b.bleach - a.bleach) * k,
                   face=a.face if k < .5 else b.face, to=a.to if k < .5 else b.to)


# the lights of the film, in story order
BOLT = Light(key='#fdf6e4', amb='#2c4187', gain=1.05, fill=.50, bleach=.34, rim='#fffaf0', face='front', haze='#4a67b4')
NIGHTFALL = Light(key='#8ea6de', amb='#1a2450', gain=.62, fill=.34, bleach=.10, rim='#8ea6de', face='back', haze='#152048')
LANTERN = Light(key='#ffd98a', amb='#3a2338', gain=1.06, fill=.40, bleach=.10, rim='#ffe0a0', face='below', to=(.90, -.42), haze='#101a3c')
DAY_RAIN = Light(key='#cfdcf2', amb='#2d4180', gain=.92, fill=.48, bleach=.10, rim='#dfe8f6', face='front', haze='#4c68a8')
DAY_SUN = Light(key='#ffd68a', amb='#5b2f3c', gain=1.08, fill=.46, bleach=.10, rim='#fff0c4', face='front', haze='#c98a4a')
DAY_FOG = Light(key='#efe6d2', amb='#6f7690', gain=.90, fill=.50, bleach=.14, rim='#fbf4e4', face='front', haze='#cfc8b8')
MORNING = Light(key='#fff0cc', amb='#6e6478', gain=1.0, fill=.50, bleach=.14, rim='#fffaf0', face='front', haze='#ead8b0')
DAY_NIGHT = Light(key='#a9c0f2', amb='#182250', gain=.86, fill=.42, bleach=.10, rim='#c9d8fa', face='front', haze='#1b2a60')
STORM = Light(key='#c6d4f4', amb='#212f66', gain=.84, fill=.42, bleach=.12, rim='#dbe5fb', face='front', haze='#26386f')
PHONE = Light(key='#cfdaf2', amb='#232c56', gain=.92, fill=.44, bleach=.14, rim='#cddaf8', face='front', to=(.92, -.24), haze='#0b1024')
GOLDEN = Light(key='#ffdf9a', amb='#4a2418', gain=1.10, fill=.44, bleach=.10, rim='#fff0c8', face='front', haze='#7a4a16')
HALL = Light(key='#f3c56a', amb='#3a1a10', gain=.92, fill=.34, bleach=.06, rim='#ffe2a0', face='back', to=(0, 1), haze='#4a2a10')
DARK = Light(key='#2a2f4a', amb='#0a0c18', gain=.20, fill=.10, bleach=0, rim='#f4ead2', face='back', haze='#04050a')
