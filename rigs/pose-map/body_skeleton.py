"""The OpenPose picture from the 3D body's <name>-joints.json, for draw_body.py (which runs this itself). Mac, free.
  uv run --no-project --with numpy==2.2.6 --with opencv-python-headless==4.12.0.88 python body_skeleton.py <out folder> <name>-joints.json ...
Writes <out folder>/<name>.png. joints.json: {"w","h","body": 18 x [x,y]|null, "right_hand": 21, "left_hand": 21} (OpenPose order),
or the pose-map shape {"w","h","pts": 134 x [x,y], "score"}."""
import json, math, sys
from pathlib import Path
import cv2, numpy as np

LIMBS = [(1,2),(1,5),(2,3),(3,4),(5,6),(6,7),(1,8),(8,9),(9,10),(1,11),(11,12),(12,13),(1,0),(0,14),(14,16),(0,15),(15,17)]
COL = [(255,0,0),(255,85,0),(255,170,0),(255,255,0),(170,255,0),(85,255,0),(0,255,0),(0,255,85),(0,255,170),(0,255,255),(0,170,255),(0,85,255),(0,0,255),(85,0,255),(170,0,255),(255,0,255),(255,0,170),(255,0,85)]
HAND = [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(0,9),(9,10),(10,11),(11,12),(0,13),(13,14),(14,15),(15,16),(0,17),(17,18),(18,19),(19,20)]
W = 1024


def read_joints(path):
    """-> (body 18, [hand 21, hand 21], w, h); a point is (x, y) or None when missing or outside the picture."""
    j = json.loads(path.read_text())
    w, h = j.get('w', W), j.get('h', W)
    def pt(p, s=1.0):
        if p is None or s <= .3 or not (0 <= p[0] < w and 0 <= p[1] < h): return None
        return (p[0] * W / w, p[1] * W / h)
    if 'pts' in j:
        P, S = j['pts'], j.get('score') or [1.0] * len(j['pts'])
        if len(P) != 134: raise ValueError(f'{path.name}: pts has {len(P)} points, want 134')
        a = [pt(p, s) for p, s in zip(P, S)]
        return a[:18], [a[92:113], a[113:134]]
    body, hands = j['body'], [j.get('right_hand') or [None] * 21, j.get('left_hand') or [None] * 21]
    if len(body) != 18 or any(len(x) != 21 for x in hands): raise ValueError(f'{path.name}: want 18 body points and 21 per hand')
    return [pt(p) for p in body], [[pt(p) for p in x] for x in hands]


def skeleton(body, hands):
    """Standard OpenPose colours, as controlnet_aux draws them: dimmed limbs, full colour joints, rainbow finger bones, blue dots."""
    c = np.zeros((W, W, 3), np.uint8)
    xy = lambda p: (int(p[0]), int(p[1]))
    for (a, b), col in zip(LIMBS, COL):
        p, q = body[a], body[b]
        if not (p and q): continue
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        poly = cv2.ellipse2Poly(xy(m), (int(math.dist(p, q) / 2), 12), int(math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))), 0, 360, 1)
        cv2.fillConvexPoly(c, poly, [int(v * .6) for v in col])
    for p, col in zip(body, COL):
        if p: cv2.circle(c, xy(p), 12, col, -1)
    for hand in hands:
        for n, (a, b) in enumerate(HAND):
            if hand[a] and hand[b]:
                rgb = cv2.cvtColor(np.uint8([[[int(n / 20 * 180) % 180, 255, 255]]]), cv2.COLOR_HSV2RGB)[0][0]
                cv2.line(c, xy(hand[a]), xy(hand[b]), [int(v) for v in rgb], 2)
        for p in hand:
            if p: cv2.circle(c, xy(p), 4, (0, 0, 255), -1)
    return c


def main(out, files):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for f in map(Path, files):
        cv2.imwrite(str(out / f"{f.name.removesuffix('-joints.json')}.png"), skeleton(*read_joints(f))[..., ::-1])


if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
