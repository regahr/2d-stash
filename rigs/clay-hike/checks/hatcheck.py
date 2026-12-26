"""Hat against head at the fire: points of the hat's surface that lie inside his head, hair, eyes, brows or tuft
(that is where they would show through it).  python3 checks/hatcheck.py
"outer" = crown and brim. "under" = its flat underside, which sits inside the crown while he wears it."""
import math, os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import act2 as F
import hiker as K

H = F.H
PROF = [(.345, .05), (.345, .072), (.29, .095), (.235, .11), (.215, .23), (.14, .30), (0., .315)]


def rings(prof, n=72, fine=8):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for k in range(fine):
            r = r0 + (r1 - r0) * k / fine; z = z0 + (z1 - z0) * k / fine
            for i in range(n): yield (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)


OUTER = list(rings(PROF)); UNDER = list(rings([(0., .085), (.34, .05)], fine=24))


def solids(fr):
    """(frame, middle, half sizes) of every ball of his head, hair, eyes and brows and tuft."""
    out = []
    for part in ("head", "eyes", "browL", "browR", "tuft"):
        for q in K.PARTS[part][1] if part in K.PARTS else K.EYES:
            q = q[1] if q[0] == "h" else q
            if q[0] == "b": out.append((fr[part], q[1], tuple(q[2] * s for s in q[3])))
            elif q[0] == "c":
                for k in range(9):
                    u = k / 8; r = q[3] + (q[4] - q[3]) * u
                    out.append((fr[part], tuple(q[1][i] + (q[2][i] - q[1][i]) * u for i in range(3)), (r, r, r)))
    return out


def inside(points, balls):
    n = 0
    for w in points:
        for f, c, h in balls:
            q = K.mv(K.tr(f.R), K.sub(w, f.p))
            if sum(((q[i] / (f.s[i] or 1) - c[i]) / h[i]) ** 2 for i in range(3)) < .985: n += 1; break
    return n


if __name__ == "__main__":
    print("picture second | hat points inside head/hair/eyes/brow/tuft: outer, under | hat tipped from level (deg)")
    worst, prev, step = 0, None, 0.
    for n in range(858, 880):
        T = n / 30 - .70; P = F.camp(T, H.pose(F.plan(T))); fr = K.solve(P)[0]; hat = fr["hat"]
        balls = solids(fr)
        o = inside([hat.at(q) for q in OUTER], balls); u = inside([hat.at(q) for q in UNDER], balls)
        tip = math.degrees(math.acos(max(-1., min(1., hat.R[2][2]))))
        if prev: step = max(step, abs(tip - prev))
        prev = tip; worst = max(worst, o)
        print(f"{n} {n / 30:.2f} | {o:4d} {u:4d} | {tip:5.1f}")
    print("worst outer:", worst, "| biggest change of tip between two pictures:", round(step, 1), "deg")
