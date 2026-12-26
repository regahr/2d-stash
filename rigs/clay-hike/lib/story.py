"""Poses and weather pieces on top of colour.py."""
import bpy, sys, os, math, random, time, importlib.util
from mathutils import Vector, Matrix, noise

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "colour.py")
spec = importlib.util.spec_from_file_location("colour", P); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
M = C.M; S = C.S; V = Vector
C.OPT, C.SHOT = "natural", "0"
LIMEMATS = ("flagcloth", "knob")

_mat = S.mat


# the mix: natural everywhere, but two of three pine kinds and some flowers take autumn colours
MIX = dict(pine0="A8431F", pine1="BE8A1E", petal1="D9961C", petal2="BE4A1C", stem="7A8A2A")
MIXING = False


def mat(name, hexcol, *a, **k):
    new = name not in S.MATS
    if name in LIMEMATS: hexcol = C.LIME
    if MIXING: hexcol = MIX.get(name, hexcol)
    m = _mat(name, hexcol, *a, **k)
    if new and name in LIMEMATS:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (.55, 1.0, .0, 1); b.inputs["Emission Strength"].default_value = .34; b.inputs["Specular IOR Level"].default_value = 0
    return m


S.mat = mat


# ------------------------------------------------------------------ small parts
def blob(name, m, balls, parent=None, voxel=.012):
    b = S.Blob()
    for c, r, s in balls: b.ball(c, r, s, 14, 9)
    return b.make(name, m, voxel, parent, 0)


_face = M.face


def face(head, hd, kind):
    if kind != "gasp": return _face(head, hd, kind)
    _face(head, hd, "curious")
    c = V(hd) + V((0, .97 * math.sqrt(.215 ** 2 - .10 ** 2) - .012, -.10))
    blob("gasp", M.mats()["mouth"], [((c.x, c.y, c.z), .042, (1.1, .6, 1.1))], head, .005)


M.face = face
