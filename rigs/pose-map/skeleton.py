"""Reads the body and finger joints of the person in a photo and draws the OpenPose picture ControlNet needs. Runs on this Mac, free.
  uv run --no-project --with rtmlib --with onnxruntime --with opencv-python-headless --with numpy python skeleton.py pictures/*.jpg
Writes joints/<name>.json (picture pixels) and control/<name>.png. DWPose family models, Apache 2.0 (OpenPose itself is not free for business)."""
import json, math, sys
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).resolve().parent
# OpenPose 18 order after rtmlib's to_openpose: nose neck rsho relb rwri lsho lelb lwri rhip rkne rank lhip lkne lank reye leye rear lear
LIMBS = [(1,2),(1,5),(2,3),(3,4),(5,6),(6,7),(1,8),(8,9),(9,10),(1,11),(11,12),(12,13),(1,0),(0,14),(14,16),(0,15),(15,17)]
COL = [(255,0,0),(255,85,0),(255,170,0),(255,255,0),(170,255,0),(85,255,0),(0,255,0),(0,255,85),(0,255,170),(0,255,255),(0,170,255),(0,85,255),(0,0,255),(85,0,255),(170,0,255),(255,0,255),(255,0,170),(255,0,85)]
HAND = [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(0,9),(9,10),(10,11),(11,12),(0,13),(13,14),(14,15),(15,16),(0,17),(17,18),(18,19),(19,20)]


def draw(pts, ok, w, h, hands=True):
    """pts: 134 x 2 in pixels (18 body, 6 feet, 68 face, 21 + 21 hands). Thick limbs, as the model card of the ControlNet asks."""
    c = np.zeros((h, w, 3), np.uint8)
    k = 3 if max(w, h) >= 1000 else 2
    for (a, b), col in zip(LIMBS, COL):
        if not (ok[a] and ok[b]): continue
        p, q = pts[a], pts[b]
        m = (p + q) / 2
        poly = cv2.ellipse2Poly((int(m[0]), int(m[1])), (int(np.linalg.norm(p - q) / 2), 4 * k), int(math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))), 0, 360, 1)
        cv2.fillConvexPoly(c, poly, [int(v * .6) for v in col])
    for i in range(18):
        if ok[i]: cv2.circle(c, tuple(int(v) for v in pts[i]), 4 * k, COL[i], -1)
    if hands:
        for base in (92, 113):
            for n, (a, b) in enumerate(HAND):
                if ok[base+a] and ok[base+b]:
                    rgb = cv2.cvtColor(np.uint8([[[int(n / 20 * 179), 255, 255]]]), cv2.COLOR_HSV2RGB)[0][0]
                    cv2.line(c, tuple(int(v) for v in pts[base+a]), tuple(int(v) for v in pts[base+b]), [int(v) for v in rgb], 2)
            for a in range(21):
                if ok[base+a]: cv2.circle(c, tuple(int(v) for v in pts[base+a]), 4, (0, 0, 255), -1)
    return c


def main(files):
    from rtmlib import Wholebody
    net = Wholebody(to_openpose=True, mode='performance', backend='onnxruntime', device='cpu')
    (HERE / 'joints').mkdir(exist_ok=True); (HERE / 'control').mkdir(exist_ok=True)
    for f in map(Path, files):
        im = cv2.imread(str(f)); h, w = im.shape[:2]
        k = 1216 / max(h, w); im = cv2.resize(im, (round(w*k), round(h*k))); h, w = im.shape[:2]
        P, S = net(im)
        if not len(P): print(f.name, 'nobody found'); continue
        size = [np.ptp(p[:18][s[:18] > .3], axis=0).prod() if (s[:18] > .3).sum() > 3 else 0 for p, s in zip(P, S)]
        i = int(np.argmax(size)); p, s = P[i], S[i]; ok = s > .3
        json.dump({'w': w, 'h': h, 'pts': p.round(1).tolist(), 'score': s.round(2).tolist()}, open(HERE / f'joints/{f.stem}.json', 'w'))
        sk = draw(p, ok, w, h)
        cv2.imwrite(str(HERE / f'control/{f.stem}.png'), sk[..., ::-1])
        over = cv2.addWeighted(im, .55, sk[..., ::-1], 1, 0)
        cv2.imwrite(str(HERE / f'joints/{f.stem}-over.jpg'), over)
        names = dict(rsho=2, relb=3, rwri=4, lsho=5, lelb=6, lwri=7)
        print(f.name, w, h, len(P), 'people', {n: round(float(s[j]), 2) for n, j in names.items()})


if __name__ == '__main__': main(sys.argv[1:])
