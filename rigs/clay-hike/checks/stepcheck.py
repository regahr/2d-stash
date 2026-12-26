"""The climb, film 9.00 to 11.86, from the numbers only.  python3 checks/stepcheck.py
Is a planted boot where its step is (not dragged off by a leg that is too short), does it slide, is at most one boot in the air."""
import math, os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import act2 as F
import hiker as K

H = F.H
off, slide, both, last = (0., 0), (0., 0), [], {}
for n in range(270, 356):                                             # from 11.87 the ledge goes
    T = n / 30; P = F.pose_for(T)[0]; fr = K.solve(P)[0]; air = 0
    for i, s in enumerate("LR"):
        a, ang, d, planted = F.FEET_R7.at(i, T)
        if not planted: air += 1; last.pop(s, None); continue
        at = fr["boot" + s].p
        off = max(off, (math.dist(at, (a[0], a[1], a[2] + H.sag(T))) * 100, n))
        flat = (at[0], at[1], at[2] - H.sag(T))
        if s in last: slide = max(slide, (math.dist(flat, last[s]) * 100, n))
        last[s] = flat
    if air > 1: both.append(n)
print("planted boot away from its step, worst: %.1f cm (picture %d)" % off)
print("planted boot moving from one picture to the next, worst: %.1f cm (picture %d)" % slide)
print("pictures with both boots in the air:", both or "none")
