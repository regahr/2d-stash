"""Bodies on the heads: torso, two arms of fixed length (elbows from the pose map: down and out), mitt hands, plain legs,
backpack and batik. Root shapes are built once; set(state) only moves them."""
import math
from mathutils import Vector as V, Matrix
import kit as K
import heads as H
import timeline as T

UP, FORE, HAND = .25, .24, .07
# elbow directions (across, down) per arm, taken from my pose map (rigs/pose-map)
POSES = {"rest": {"arms": {"L": {"elbow": [-0.081, 0.763]}, "R": {"elbow": [0.081, 0.692]}}}, "stir": {"arms": {"L": {"elbow": [-0.179, 0.737]}, "R": {"elbow": [0.16, 0.656]}}}, "hold-glass": {"arms": {"L": {"elbow": [-0.027, 0.873]}, "R": {"elbow": [0.122, 0.896]}}}, "hold-spoon": {"arms": {"L": {"elbow": [-0.334, 0.717]}, "R": {"elbow": [0.406, 0.6]}}}}
RING = [(-.02, .236, .205), (.035, .222, .192), (.12, .204, .190), (.24, .212, .205), (.35, .220, .215), (.42, .195, .185), (.47, .120, .115)]   # hiker's jacket
PALM_D, PALM_B = (-.90, -.42, .05), (0, .50, -.86)
REACH = []                                                            # (who, side, share of the whole arm) for the checks


def rot(a, b): return K.along(a, V(a) + (V(b) - V(a)).normalized())


# offered palm, hand space (wrist 0, fingers +y, palm side -z, thumb +x): knuckle, two joints, tip
def _finger(x, sp, ln):
    out = []; p = V((x, .080, 0)); out.append(tuple(p)); bend = 0.
    for part, more in ((.44, .10), (.31, .22), (.25, .20)):
        bend += more; p = p + V((math.sin(sp), math.cos(sp) * math.cos(bend), -math.sin(bend))) * (ln * part); out.append(tuple(p))
    return out


FINGERS = [_finger(x, sp, ln) for x, sp, ln in ((.036, .13, .094), (.0125, .04, .106), (-.0115, -.05, .098), (-.034, -.15, .076))]
THUMB = [(.036, .022, -.004), (.074, .050, -.012), (.092, .084, -.022)]


def hand_mesh(kind, skin):
    """wrist at the origin, fingers +y, palm -z, thumb +x."""
    g = K.G(); g.cap((0, -.005, 0), (0, .035, 0), .031, .040)
    g.ball((0, .040, 0), .046, (1.05, 1.05, .62))
    if kind == 'palm':                  # offered palm: fingers side by side, a little cupped, the thumb lying out to the side
        for a, b, c, d in FINGERS:
            g.cap(V(a), V(b), .0168, .0158, 12, 4).cap(V(b), V(c), .0158, .0148, 12, 4).cap(V(c), V(d), .0148, .0122, 12, 4)
        g.ball((0, .046, .004), .052, (1.0, 1.04, .46))
        g.ball((.026, .026, -.010), .024, (1, 1.3, .7)).ball((-.028, .028, -.008), .021, (.9, 1.4, .7))     # the two soft pads
        t = [V(p) for p in THUMB]
        g.cap(t[0], t[1], .0205, .0180).cap(t[1], t[2], .0180, .0135)
        return g.obj('hand_' + kind, skin, None, melt=.0036, soft=1)
    xs = (.030, .010, -.010, -.030)
    for i, x in enumerate(xs):
        a = V((x, .055, .002))
        if kind == 'fist' or (kind in ('one', 'point') and i > 0): b, c = a + V((0, .022, -.014)), a + V((0, .004, -.034))
        elif kind == 'flat': b, c = a + V((x * .1, .030, -.004)), a + V((x * .2, .055, -.016))
        elif kind == 'open': b, c = a + V((x * .35, .034, 0)), a + V((x * .75, .062, 0))
        elif kind == 'palm': b, c = a + V((x * .2, .032, .004)), a + V((x * .4, .056, .016))
        elif kind in ('one', 'point'): b, c = a + V((0, .045, 0)), a + V((0, .084, 0))
        else: b, c = a + V((0, .026, -.018)), a + V((0, .026, -.046))         # relax / grip
        g.cap(a, b, .0135, .0125, 10, 4).cap(b, c, .0125, .0105, 10, 4)
    if kind in ('fist', 'one', 'point'): g.cap((.040, .020, -.005), (.040, .052, -.028), .018, .012).cap((.040, .052, -.028), (.008, .060, -.038), .012, .011)
    else: g.cap((.034, .014, -.004), (.064, .042, -.012), .018, .013).cap((.064, .042, -.012), (.072, .068, -.020), .013, .010)
    return g.obj('hand_' + kind, skin, None, melt=.0042, soft=1)


def batik(name):
    m = K.mat('7A4A2B', .85, (.0022, 30), name=name)
    N, L = m.node_tree.nodes, m.node_tree.links.new
    tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 24
    L(tc.outputs['Object'], v.inputs['Vector'])
    mt = N.new('ShaderNodeMath'); mt.operation = 'PINGPONG'; mt.inputs[1].default_value = .16
    L(v.outputs['Distance'], mt.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = .085
    L(mt.outputs[0], st.inputs[0])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    L(st.outputs[0], mix.inputs[0]); L(mix.outputs[2], N['Principled BSDF'].inputs['Base Color'])
    m['mix'] = mix.name
    return m


class Person:
    def __init__(s, who):
        s.who = who; c = H.SPEC[who]
        s.head = H.Head(who); s.root = K.empty('body_' + who)
        skin = K.mat(c['skin'], .7, (.0016, 30), sss=.12)
        if who == 'BAPAK': s.shirt = batik('batik')
        else: s.shirt = K.mat({'MAS': 'E9E2D0', 'SOPIR': '3C4A5A'}[who], .85, (.0022, 30), name='shirt' + who)
        belly = 1.1 if who == 'BAPAK' else 1.0
        g = K.G()                                                     # torso built one metre long, stretched from hip to neck
        g.lathe([(z / .47, rx * .93, ry * .80 * (belly if z < .3 else 1)) for z, rx, ry in RING], 36)
        s.torso = g.obj('torso', s.shirt, s.root, melt=.009)
        s.yoke = K.G().cap((-.185, 0, 0), (.185, 0, 0), .082).obj('yoke', s.shirt, s.root, melt=.008)
        cream = K.mat('F6F3EA', .6, None)
        g = K.G()
        for sx in (-1, 1): g.cap((sx * .012, .062, .058), (sx * .078, .052, .040), .017, .006, 10, 3)
        s.collar = g.obj('collar', s.shirt, s.root, melt=.004)
        s.arm = {}
        for side in 'RL':
            u = K.G().cap((0, 0, 0), (0, 0, UP), .066, .050).obj('uarm', s.shirt, s.root)
            f = K.G().cap((0, 0, 0), (0, 0, FORE), .050, .040).obj('farm', s.shirt, s.root)
            cuff = K.G().torus((0, 0, FORE - .012), .036, .012, 'z').obj('cuff', s.shirt, s.root)
            hands = {}
            for kind in ('relax', 'flat', 'open', 'palm', 'one', 'point', 'fist'):
                if who == 'MAS' and kind not in ('flat', 'open', 'relax'): continue
                if who == 'SOPIR' and kind not in ('relax', 'fist'): continue
                hands[kind] = hand_mesh(kind, skin); hands[kind].parent = s.root
            s.arm[side] = (u, f, cuff, hands)
        trou = K.mat('3C4250', .85, (.002, 40))
        s.legs = []
        for sx in (-1, 1):
            th = K.G().cap((0, 0, 0), (0, 0, .30), .082, .068).obj('thigh', trou, s.root)
            sh = K.G().cap((0, 0, 0), (0, 0, .42), .066, .052).obj('shin', trou, s.root)
            s.legs.append((sx, th, sh))
        s.pack = None
        if who == 'MAS':
            y = K.mat('E0A526', .8, (.0018, 45)); d = K.mat('B07C16', .8, (.0018, 45))
            s.pack = K.empty('pack')
            K.G().box((0, 0, 0), (.34, .15, .32)).obj('packbody', y, s.pack, bevel=.06)
            K.G().box((0, -.084, -.055), (.25, .04, .16)).obj('pocket', d, s.pack, bevel=.018)
            K.G().cap((-.09, -.105, .012), (.09, -.105, .012), .006).obj('zip', K.mat('F2E6C9', .4, None), s.pack)
            K.G().cap((-.05, .02, .165), (.05, .02, .165), .012).obj('loop', d, s.pack)
            s.straps = [K.G().cap((0, 0, 0), (0, 0, 1), .015).obj('strap', d, s.root) for _ in range(2)]

    def _arm(s, side, sh, target, kind, chest, inward):
        sx = -1 if side == 'R' else 1                                  # picture side of this arm when he faces the lens
        sd, fw = T.side(chest); sd, fw, down = V(sd), V(fw), V((0, 0, -1))
        if kind in ('open',): d = V((-.12 * sx, -.05, 1)); back = V((0, 1, 0))
        elif kind == 'one': d = V((0, -.05, 1)); back = V((.25, 1, 0))
        elif kind == 'palm': d = V(PALM_D); back = V(PALM_B)        # open, face up, a little tipped to the lens
        elif kind == 'point': d = target - sh; back = V((0, 0, 1))
        elif kind == 'knob': d = V((.05, -.6, -.75)); back = V((0, -.6, .8))
        else: d = inward; back = V((0, 0, 1))
        d = d.normalized(); back = (back - d * back.dot(d)).normalized()
        u, f, cuff, hands = s.arm[side]
        pm = POSES['hold-glass' if kind == 'open' else 'hold-spoon' if kind in ('palm', 'point') else 'stir']['arms']['L' if side == 'R' else 'R']
        ex, ey = pm['elbow']
        pole = sd * (ex + sx * .35) + down * (ey * .7) - fw * .12
        if s.who != 'BAPAK' or kind != 'palm':                         # elbows low and close to the body (pose map 'rest')
            r = POSES['rest']['arms']['L' if side == 'R' else 'R']
            pole = sd * sx * abs(r['elbow'][0]) * 2.0 + down * r['elbow'][1] * 1.6 - fw * .05
        if kind == 'open': pole = sd * (ex + sx * .35) + down * (ey * .7) - fw * .12
        want = target - d * .06
        elbow, wrist, ratio = K.ik(sh, want, UP, FORE, pole)
        fd = (wrist - elbow).normalized()
        REACH.append((s.who, side, round(ratio, 2)))
        u.matrix_world = rot(sh, elbow); f.matrix_world = rot(elbow, wrist); cuff.matrix_world = rot(elbow, wrist)
        if ratio < .42 or d.dot(fd) < -.3: d = (d + fd * 1.2).normalized(); back = (back - d * back.dot(d)).normalized()
        x = d.cross(back)
        if side == 'R': x = -x
        key = {'knob': 'fist'}.get(kind, kind)
        if key not in hands: key = 'relax'
        for k, o in hands.items():
            o.matrix_world = K.basis(x, d, back, wrist - d * .004) @ Matrix.Scale(1.12, 4)
            o.hide_render = o.hide_viewport = k != key

    def set(s, st):
        vis = st.get('visible', True)
        K.show(s.root, vis); K.show(s.head.root, vis)
        if s.pack: K.show(s.pack, vis and not st['out'])
        if not vis: return
        head, hip, chest = V(st['head']), V(st['hip']), st['chest']
        rz = Matrix.Rotation(math.radians(180 + st['yaw']), 4, 'Z')
        s.head.set(st, Matrix.Translation(head) @ rz @ Matrix.Rotation(math.radians(st.get('pitch', 0)), 4, 'X'))
        sd, fw = T.side(chest); sd, fw = V(sd), V(fw)
        neck = head + V((0, .012, -.20)); axis = neck - hip; L = axis.length; z = axis / L
        y = (fw - z * fw.dot(z)).normalized(); x = y.cross(z)                # x = his own right
        s.torso.matrix_world = K.basis(x, y, z * L, hip)
        yc = neck - z * .085
        s.yoke.matrix_world = K.basis(x, y, z, yc)
        s.collar.matrix_world = K.basis(x, y, z, neck - z * .045)
        if s.who == 'BAPAK':
            m = s.shirt.node_tree.nodes[s.shirt['mix']]
            m.inputs[6].default_value = (*K.lin(st['batik'][0]), 1); m.inputs[7].default_value = (*K.lin(st['batik'][1]), 1)
        elif s.who == 'MAS': K.colour(s.shirt, st['shirt'])
        sh = dict(R=yc + x * .212, L=yc - x * .212)
        outm = st.get('out')
        kinds = dict(R='flat', L='flat')
        if s.who == 'BAPAK':
            g = st.get('gesture', 'rest')
            kinds = dict(R=dict(rest='relax', palm='palm', fist='fist', one='one', point='point')[g] if not st['front'] else 'relax', L='relax')
        if s.who == 'SOPIR': kinds = dict(R='fist', L='fist')
        if outm: kinds = dict(R='open', L='relax')
        for side in 'RL':
            tg = V(st['hand' + ({'R': 'L', 'L': 'R'}[side] if s.who == 'SOPIR' else side)]); sx = -1 if side == 'R' else 1
            if s.who == 'MAS' and not outm: tg += V((-.025 if side == 'R' else -.090, .025, 0))      # follows the backpack
            if kinds[side] == 'palm': tg += V((-.045, -.02, 0))                                     # the palm sits under the word
            inward = V((-sx * .9, -.5, -.05))
            if outm: inward = V((0, -.1, -1))
            s._arm(side, sh[side], tg, kinds[side], chest, inward)
        sitting = not outm
        aisle = V((-1 if hip.x > 0 else 1, -.55, 0)).normalized()
        if s.who == 'SOPIR': aisle = V((0, -1, 0))
        for sx, th, shin in s.legs:
            a = hip + x * (sx * .09) + V((0, 0, .0))
            if sitting:
                knee = a + aisle * .29 + V((0, 0, .01)); foot = knee + V((0, -.03, -.42))
            else:
                knee = a + V((0, 0, -.30)); foot = knee + V((0, 0, -.40))
            th.matrix_world = rot(a, knee); shin.matrix_world = rot(knee, foot)
        if s.pack:
            bp = V(st['pack']) + V((-.025, .035, 0))           # a little back and left: the word and the palm stay in view
            s.pack.location = bp; s.pack.scale = (.92, 1, 1)
            for sx, o in zip((-1, 1), s.straps):
                a = sh['R' if sx > 0 else 'L'] * .6 + yc * .4 + y * .075
                b = bp + V((sx * .15, .075, .02))
                o.matrix_world = K.along(a, b) if not outm else K.GONE
