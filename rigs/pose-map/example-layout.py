"""Every arm pose of Secukupnya, taken from the pose map and fitted to our two people. Picture pixels of the 1080 x 1920 film.
The counter sits D lower than in film v5: at chest height there was no room for a real elbow."""
import json, sys
from pathlib import Path
import numpy as np
import posemap as PM
HERE = Path(__file__).resolve().parent
D = 150
WHO = {'him':     dict(L=(152, 1112), R=(528, 1112), k=.80, head=(340, 748, 1.42)),
       'ibu':     dict(L=(742, 1150), R=(1002, 1150), k=1.0, head=(872, 905, .98)),
       'ibu-sun': dict(L=(545, 1232), R=(855, 1232), k=1.0, head=(700, 936, 1.18)),
       'him-sun': dict(L=(140, 922), R=(304, 922), k=.95, head=(222, 762, .60))}
# scene: person, (pose, mirror) for the arm on the left of the picture, the same for the right
SCENE = {
 'him-spoon':  ('him', ('taste-bent', 0), ('rest', 0)),
 'him-jar':    ('him', ('taste-bent', 0), ('tip-jar', 1)),
 'him-catch':  ('him', ('hold-spoon', 0), ('rest', 0)),
 'him-glass':  ('him', ('rest', 0), ('hold-glass', 0)),
 'ibu-chop':   ('ibu', ('chop', 0), ('chop', 0)),
 'ibu-taste':  ('ibu', ('taste', 0), ('chop', 0)),
 'ibu-throw':  ('ibu', ('throw-salt', 0), ('rest', 0)),
 'ibu-pour':   ('ibu', ('pour', 0), ('rest', 0)),
 'ibu-sunday': ('ibu-sun', ('taste-bent', 0), ('rest', 0)),
 'him-door':   ('him-sun', ('tip-jar', 0), ('rest', 0)),
}


def joints(scene):
    who, l, r = SCENE[scene]; w = WHO[who]; o = {}
    for sd, (n, m) in (('L', l), ('R', r)):
        o[sd] = PM.fit(PM.get(n, bool(m)), w['L'], w['R'], w['k'])[sd]
    return who, o


def control(scene, size=1024):
    """OpenPose picture of our own cartoon person, square crop round them -> (png array, x0, y0, side)"""
    from skeleton import draw
    who, a = joints(scene); w = WHO[who]; x, y, s = w['head']
    p = np.zeros((134, 2)); ok = np.zeros(134, bool)
    def put(i, q): p[i] = q; ok[i] = True
    put(0, (x, y + 20*s)); put(14, (x-51*s, y-12*s)); put(15, (x+51*s, y-12*s)); put(16, (x-116*s, y+8*s)); put(17, (x+116*s, y+8*s))
    put(1, ((w['L'][0]+w['R'][0])/2, w['L'][1]-6))
    for sd, (i, h) in {'L': (2, 92), 'R': (5, 113)}.items():
        put(i, a[sd]['shoulder']); put(i+1, a[sd]['elbow']); put(i+2, a[sd]['wrist'])
        for k, q in enumerate(a[sd]['hand'] or []): put(h+k, q)
    W = w['R'][0]-w['L'][0]
    put(8, (w['L'][0]+W*.18, w['L'][1]+W*1.5)); put(11, (w['R'][0]-W*.18, w['L'][1]+W*1.5))
    side = max(900*s, W*2.35); x0 = (w['L'][0]+w['R'][0])/2-side/2; y0 = y-215*s
    k = size/side
    return draw((p-[x0, y0])*k, ok, size, size), x0, y0, side


if __name__ == '__main__':
    import cv2
    act = {'him-spoon': 'holding up a big cooking spoon full of salt', 'him-jar': 'holding a spoon in one hand and tipping a small salt jar with the other hand',
           'him-catch': 'holding a small spoon in front of his belly', 'him-glass': 'holding up an empty drinking glass', 'ibu-chop': 'cutting vegetables on a board with a knife',
           'ibu-taste': 'tasting soup from a spoon at her mouth, a knife in the other hand', 'ibu-throw': 'throwing a pinch of salt out of her raised hand', 'ibu-pour': 'pouring milk out of a glass jug held out to the side',
           'ibu-sunday': 'tasting soup from a long spoon', 'him-door': 'standing with a bag strap over his shoulder, one hand on the strap'}
    per = {'him': 'young Indonesian man, short black hair, blue t-shirt', 'him-sun': 'young Indonesian man, short black hair, open green shirt over a blue t-shirt',
           'ibu': 'Indonesian mother of fifty, hair in a bun, purple short sleeve house dress', 'ibu-sun': 'Indonesian mother of fifty, hair in a bun, purple short sleeve house dress'}
    neg = 'photo, realistic, 3d render, shading, gradient, extra arms, extra hands, missing arm, long sleeves, extra fingers, deformed hands, text, cropped, two people, sketch'
    js = []; pos = {}
    for n in SCENE:
        im, x0, y0, side = control(n); cv2.imwrite(str(HERE/f'control/{n}.png'), im[..., ::-1]); pos[n] = [x0, y0, side]
        who = SCENE[n][0]
        js.append(dict(name=n, control=f'control/{n}.png', w=1024, h=1024, seeds=[11, 12, 13], cfg=7, scale=.95, negative=neg,
                       prompt=f'flat 2D vector cartoon, thick black outlines, flat bright colors, simple shapes, {per[who]}, {act[n]}, waist up, front view, big head, bare forearms, plain light yellow background'))
    json.dump(js, open(HERE/'jobs-scenes.json', 'w'), indent=1); json.dump(pos, open(HERE/'crops.json', 'w'))
    for n in SCENE:
        who, a = joints(n); print(n, {sd: [tuple(round(v) for v in a[sd][j]) for j in ('shoulder', 'elbow', 'wrist')] for sd in a})
