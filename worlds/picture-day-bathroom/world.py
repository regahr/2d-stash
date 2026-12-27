"""The bathroom of the braid film on three days, and the school photo backdrop. No people.
python3 world.py            writes day1.svg, day2.svg, day3.svg, school-photo.svg
python3 world.py preview    also writes preview.png (needs Playwright, see the README)"""
import os, random, subprocess, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'sprites', 'picture-day'))
from picture_day import E, N, clip, path, stroke, rect, ellipse, hairbrush, toothbrush_cup, hair_tie_jar, photo_print, text, INK, FILTERS

# wall, tile lines, floor, shadow of the dad, shadow of the girl
WALLS = {1: ('#F0623C', '#E4532F', '#D2482A', '#C93F24', '#A53420'),
         2: ('#D9737A', '#C9636B', '#B9545E', '#B35660', '#95424C'),
         3: ('#8F9FD0', '#7F8FC2', '#6B7BB0', '#6776AC', '#525F92')}
COUNTERS = {1: ('#FFE9CC', '#9E3A2A', '#7E2A1E'),          # top, front, shade under the top
            2: ('#FBE7DA', '#8E3E4C', '#6F2C39'),
            3: ('#EFEBF4', '#4E5C90', '#39456F')}
TURN_FRAMES = 8
# the people and the room sit in this group; the words on top do not
STAGE = 'translate(118.80 127.00) scale(0.7800)'


def wall(day):
    """drawn 300 px wider on every side, so the view can push back"""
    w, lines, floor = WALLS[day][:3]
    d = ' '.join(f'M-300 {y} H1400' for y in range(-180, 1300, 150)) + ' ' + ' '.join(f'M{x} -300 V1270' for x in range(-270, 1400, 150))
    return rect(-300, -300, 1700, 2700, w) + stroke(d, lines, 5) + rect(-300, 1270, 1700, 1130, floor)


def counter(day):
    top, front, dark = COUNTERS[day]
    o = rect(-300, 1815, 1700, 70, top) + rect(-300, 1885, 1700, 900, front) + rect(-300, 1885, 1700, 34, dark, extra='opacity=".75"')
    o += stroke(' '.join(f'M{x} 1960 V2500' for x in (-60, 300, 660, 1020)), dark, 9)
    things = toothbrush_cup() + hair_tie_jar()
    return o + N('brush', hairbrush()) + f'<g id="cup_and_jar" transform="translate(66 0)">{things}</g>'


def turn(draw, day, k):
    """the change to a new day: k = 1..7 film frames, the new tiles run in from the left. k >= 8: done"""
    if day == 1 or k >= TURN_FRAMES: return draw(day)
    edge = -160 + 1400 * k / TURN_FRAMES
    return draw(day - 1) + f'<g clip-path="url(#{clip(f"M-300 -300 H{edge:.0f} V2900 H-300Z")})">{draw(day)}</g>'


def room(day, people='', k=TURN_FRAMES):
    """one frame of the room, people between the wall and the counter"""
    return (f'<g transform="{STAGE}">' + N('wall', turn(wall, day, k)) + N('people', people) + N('counter', turn(counter, day, k)) + '</g>')


def backdrop():
    """the soft blue cloth of a school photo"""
    r = random.Random(2)
    blobs = ''.join(path(ellipse(r.uniform(0, 1080), r.uniform(200, 1700), r.uniform(120, 260), r.uniform(100, 220)),
                         r.choice(('#6FA9DC', '#2C5C9A', '#86BCE4', '#4F8CCB')), 'opacity=".8"') for _ in range(16))
    return rect(0, 0, 1080, 1920, '#3D78B8') + f'<g filter="url(#ramp)">{blobs}</g>'


def school_photo(people=''):
    """the print on the cream table, the word above it"""
    return (rect(0, 0, 1080, 1920, '#F6E2BE') + f'<g transform="translate(540 935) rotate(-2) scale(0.84) translate(-540 -960)">'
            + photo_print(N('backdrop', backdrop()) + N('people', people)) + '</g>' + text(540, 345, 100, 'FRIDAY', INK))


def svg(fn):
    E.DEFS.clear(); E._n[0] = 0
    body = fn()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">'
            f'<defs>{FILTERS}{"".join(E.DEFS)}</defs>{body}</svg>\n')


if __name__ == '__main__':
    pictures = {'day1': lambda: room(1), 'day2': lambda: room(2), 'day3': lambda: room(3), 'school-photo': school_photo}
    for name, fn in pictures.items():
        open(os.path.join(HERE, name + '.svg'), 'w').write(svg(fn))
    print('wrote', ', '.join(n + '.svg' for n in pictures))
    if 'preview' in sys.argv:
        subprocess.run(['node', os.path.join(HERE, 'preview.mjs'), *pictures], check=True)
