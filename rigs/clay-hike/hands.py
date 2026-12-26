"""One fixed clay hand per grip (flag, cup and hat brim): a palm, four fingers and a thumb,
narrowing to a wrist in the sleeve. Plain Python, shapes as in hiker.py. A grip hand is built in the space of the thing it holds and
is placed there first; the arm then reaches for its wrist. WRIST says where that is."""
import math


def C(a, b, r0, r1): return ('c', a, b, r0, r1)
def B(c, r, s=(1, 1, 1)): return ('b', c, r, s)


def fingers(roots, mids, tips, r=.0182):
    out = []
    for a, b, c in zip(roots, mids, tips): out += [C(a, b, r, r * .94), C(b, c, r * .94, r * .84)]
    return out


def thumb(a, b, c, r=.023): return [C(a, b, r, r * .9), C(b, c, r * .9, r * .74)]


def wrist_to(w, palm): return [C(w, palm, .038, .050)]


ZS = (.052, .018, -.016, -.050)                                     # the four fingers, top one first
# the flag: four fingers round the cloth's edge onto our side (-y), bent at the knuckles; thumb standing up behind it; wrist low, a little behind
FLAG = (fingers([(.026, -.020, z) for z in ZS], [(-.026, -.044, z + .004) for z in ZS], [(-.076, -.036, z + .006) for z in ZS])
        + [B((.030, .002, -.008), .054, (.62, .50, 1.25)), C((.022, .030, -.035), (.030, .016, .020), .030, .030)]
        + thumb((.030, .032, -.018), (.014, .040, .046), (.000, .036, .104)) + wrist_to((.050, .022, -.112), (.032, .006, -.042)))


def _R(rad, ang, z): return (rad * math.cos(ang), rad * math.sin(ang), z)


AS = (.22, .12, .02, -.08)              # the front brim at his right-hand end, where the arm reaches
# the hat brim (hat space: brim radius .345, height .06): four fingers on top pointing to the crown, thumb under it
BRIM = (fingers([_R(.374, a, .108) for a in AS], [_R(.318, a, .130) for a in AS], [_R(.266, a, .122) for a in AS], .0170)
        + [B(_R(.386, .07, .088), .052, (.75, 1.15, .62))] + thumb(_R(.392, .19, .042), _R(.336, .13, .028), _R(.290, .07, .040))
        + wrist_to(_R(.428, .04, -.015), _R(.398, .06, .070)))


def _flat(sx):
    """Flat on a rock or on the ground: z away from the surface, y the way the fingers point. sx = -1 is the left hand."""
    xs = (-.047, -.015, .017, .049)
    out = fingers([(sx * x, .030, .026) for x in xs], [(sx * x * 1.16, .074, .024) for x in xs], [(sx * x * 1.28, .108, .015) for x in xs], .0172)
    out += [B((0, -.004, .027), .060, (1.05, 1.0, .50))] + thumb((-sx * .046, -.022, .025), (-sx * .084, .008, .019), (-sx * .104, .042, .016))
    return out + wrist_to((0, -.090, .046), (0, -.026, .030))


# a closed fist round the mug's handle (mug space: handle towards +x, its far bar at x .17), seen from its back (-y)
CS = (.036, .012, -.013, -.038)
CUP = (fingers([(.198, -.024, z) for z in CS], [(.152, -.026, z - .002) for z in CS], [(.142, .022, z - .004) for z in CS], .0142)
       + [B((.208, -.005, -.003), .050, (.85, .62, 1.05))] + thumb((.218, -.008, .042), (.174, -.008, .070), (.128, -.008, .068), .020)
       + wrist_to((.272, .0, -.042), (.224, -.002, -.012)))


def _relaxed(sx):
    """Open and easy at his side: the wrist at the origin, the hand along -z, palm to the body (sx = -1 his left: the body is +x)."""
    ys = (.037, .012, -.013, -.037); i = -sx
    out = fingers([(0, y, -.072) for y in ys], [(i * .008, y * 1.08, -.112) for y in ys], [(i * .027, y * 1.10, -.136) for y in ys], .0148)
    out += [B((0, .0, -.047), .049, (.58, 1.08, 1.0))] + thumb((i * .010, .042, -.028), (i * .022, .070, -.062), (i * .030, .072, -.096), .019)
    return out + [C((0, 0, .012), (0, 0, -.040), .038, .046)]


MESHES = {'relaxL': _relaxed(-1), 'relaxR': _relaxed(1), 'flagR': FLAG, 'brimR': BRIM, 'rockL': _flat(-1), 'flatR': _flat(1), 'cupL': CUP}
WRIST = {'flagR': (.050, .022, -.112), 'brimR': _R(.428, .04, -.015), 'rockL': (0, -.090, .046), 'flatR': (0, -.090, .046), 'cupL': (.272, .0, -.042)}
