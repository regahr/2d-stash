"""Writes every sprite as SVG: python3 export.py svg    Then tight crops and PNG previews (the ice tea cropper):
node ../es-teh/crop.mjs svg png    Then the sheet: node sheet.mjs"""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from picture_day import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'svg'
os.makedirs(OUT, exist_ok=True)


def save(name, title, fn):
    E.DEFS.clear(); E._n[0] = 0
    body_ = fn()
    open(f'{OUT}/{name}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-300 -500 1700 2500"><title>{title}</title>'
                                         f'<defs>{FILTERS}{"".join(E.DEFS)}</defs>{body_}</svg>\n')


BLUE_SHIRT, GREEN, MUSTARD, CORAL = ('#2F6E8E', '#1E4B66'), ('#2E8C7E', '#1D6258'), ('#F2A93B', '#C7811F'), ('#F0623C', '#C9452B')

# Dad
save('dad-braiding', 'Dad, day 1: hands in her hair, tongue out', lambda: dad(RED, BLUE_SHIRT, 'grip', brow='focus', mo='tongue', look=(4, 30), lid=.10))
save('dad-open-hands', 'Dad, day 2: look what I made', lambda: dad(RED, GREEN, 'open', brow='proud', mo='smirk', look=(14, 30)))
save('dad-hands-on-hips', 'Dad, day 3: playing it cool', lambda: dad(RED, MUSTARD, 'hips', brow='proud', mo='smirk', look=(8, 30)))
save('dad-head-scared', 'Dad hears that it is Friday', lambda: N('head', dad_head(RED, brow='fear', mo='grit', look=(0, 34), eh=122, pr=13)))
save('dad-head-laughing', 'Dad laughing', lambda: N('head', dad_head(BLUE, brow='proud', mo='laugh', look=(-26, 14))))
save('dad-head-beard-braid', 'Dad with a braid in his beard', lambda: N('head', dad_head(BLUE, brow='proud', mo='laugh', look=(-26, 14), braided=True)))
save('dad-head-caught', 'Dad in the retake: nothing to see here', lambda: N('head', dad_head(BLUE, mo='flat', look=(0, 20), braided=True)))

# Daughter
save('girl-wild-hair', 'day 1: the hair, and her face', lambda: girl(RED, 'wild'))
save('girl-half-tamed', 'half tamed, one brow up', lambda: girl(RED, 'half', brow='one', look=(0, -6)))
save('girl-braid-sticking-out', 'day 2: one braid that sticks out', lambda: girl(RED, 'sticking'))
save('girl-leaning', 'day 2: she leans until the braid hangs straight', lambda: girl(RED, 'sticking', lean=28, mo='smirk', look=(0, 0)))
save('girl-one-braid', 'day 3: one good braid', lambda: girl(RED, 'one', brow='proud', mo='smirk', lid=.06, look=(0, -6)))
save('girl-two-braids-gap-smile', 'Friday: two braids and a gap in her teeth', lambda: girl(BLUE, 'two', brow='proud', mo='gap', lid=0, look=(0, 0), pr=20))
save('girl-two-braids-retake', 'the retake: bored, a small smile', lambda: girl(BLUE, 'two', mo='smirk', lid=.34, look=(0, -4), pr=20))
save('girl-strings-fist', 'her fist with three strings', lambda: strings_fist(RED))

# hair, braids, strings, bows
for state, title in (('wild', 'hair, day 1'), ('half', 'hair, day 2'), ('tied', 'hair, smooth and tied')):
    save('hair-back-' + state, title, lambda state=state: N('hair_back', hair_back(RED, state)))
save('braid-good', 'a good braid with its bow', lambda: N('braid', braid(RED, STRAIGHT)))
save('braid-sticking-out', 'the day 2 braid', lambda: N('braid', rope(STICKING_OUT, 92, RED['hair'], RED['hair_hi']) + bow(347, 166, .7)))
save('braid-crooked', 'a very crooked braid with loose hairs', lambda: N('braid', braid(RED, CROOKED, stray=True)))
save('braid-beard', 'the beard braid', lambda: N('braid', beard_braid(RED)))
save('bow', 'the lime bow', lambda: N('bow', bow(0, 0)))
save('strings', 'three lime strings', strings)

# the dog
save('dog', 'the dog, with a braid on one ear', lambda: dog(look=(10, -2)))
save('dog-blink', 'the dog, mid blink', lambda: dog(shut=True))

# things
save('comb', 'the comb stuck in the hair', lambda: N('comb', comb()))
save('spoon', 'the spoon stuck in the hair', lambda: N('spoon', spoon()))
save('hairbrush', 'a hairbrush', lambda: N('brush', hairbrush()))
save('toothbrush-cup', 'two toothbrushes in a cup', lambda: N('cup', toothbrush_cup()))
save('hair-tie-jar', 'a jar of hair ties', lambda: N('jar', hair_tie_jar()))
save('photo-frame', 'the school photo print, window left empty', photo_print)
save('bubble-talk', 'a speech bubble with a line', lambda: N('bubble', bubble((95, 100, 985, 222), (560, 50), ['Picture day is Friday.'])))
save('day-plate', 'the first label', lambda: N('plate', day_plate('DAY 1', 'LEARNING TO BRAID AT 43')))
save('day-tag', 'the small day tag', lambda: N('tag', day_tag('DAY 2')))
print(len([f for f in os.listdir(OUT) if f.endswith('.svg')]), 'sprites')
