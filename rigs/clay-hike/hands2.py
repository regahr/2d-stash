"""The new hands (plan 17.4): pointing and open for balance, left and right. Same space as hands._relaxed:
the wrist at the origin, the hand along -z, y = thumb side (forward), x = thickness. sx = -1 is his left hand."""
import hands as HD


def point(sx):
    i = -sx
    out = [HD.B((0, .004, -.046), .052, (.70, 1.05, 1.0))]
    out += [HD.C((0, .030, -.070), (0, .036, -.130), .0185, .0165), HD.C((0, .036, -.130), (0, .038, -.186), .0165, .0140)]     # the index finger, straight
    for y in (.006, -.018, -.040):                                                                                            # three fingers, rolled into the palm
        out += [HD.C((0, y, -.076), (i * .020, y, -.110), .0158, .0150), HD.C((i * .020, y, -.110), (i * .046, y, -.078), .0150, .0135)]
    out += HD.thumb((i * .012, .046, -.028), (i * .040, .038, -.066), (i * .050, .014, -.092), .020)
    return out + [HD.C((0, 0, .012), (0, 0, -.040), .038, .046)]


def spread(sx):
    """Open, fingers apart, the palm towards +y (towards us when his arm is out to the side), the thumb up."""
    out = [HD.B((0, 0, -.050), .052, (1.05, .58, 1.0))]
    for k, (x, ang) in enumerate(((.036, .36), (.012, .10), (-.014, -.15), (-.038, -.42))):
        a = (sx * x, 0, -.078); ln = (.092, .104, .096, .074)[k]
        b = (a[0] + sx * math.sin(ang) * ln * .52, 0, a[2] - math.cos(ang) * ln * .52); c = (a[0] + sx * math.sin(ang) * ln, .004, a[2] - math.cos(ang) * ln)
        out += [HD.C(a, b, .0165, .0150), HD.C(b, c, .0150, .0128)]
    out += HD.thumb((sx * .040, .006, -.030), (sx * .082, .008, -.052), (sx * .112, .012, -.082), .020)
    return out + [HD.C((0, 0, .012), (0, 0, -.040), .038, .046)]


import math
NEW = {'pointL': point(-1), 'pointR': point(1), 'openL': spread(-1), 'openR': spread(1)}


def add():
    HD.MESHES.update(NEW)


H_ = .109                                                            # half width of the lantern post


def post(side_y, sx=-1):
    """His hand on the square post, in post space (post axis = z through the origin, his arm comes from -x).
    The palm lies flat on the near face, four fingers bend round the corner on to the face on side_y (-1 or 1), the thumb goes round behind."""
    s = side_y
    out = [HD.B((-(H_ + .030), s * -.004, -.004), .056, (.55, 1.05, 1.15))]
    for k, z in enumerate((.048, .016, -.017, -.050)):
        ln = (.90, 1.0, .96, .82)[k]
        a = (-(H_ + .026), s * .040, z); b = (-(H_ + .012), s * (H_ + .012), z); c = (-(H_ - .085 * ln), s * (H_ + .022), z - .006)
        out += [HD.C(a, b, .0182, .0170), HD.C(b, c, .0170, .0145)]
    out += [HD.C((-(H_ + .030), -s * .030, -.030), (-(H_ + .018), -s * (H_ * .90), .012), .025, .022), HD.C((-(H_ + .018), -s * (H_ * .90), .012), (-(H_ - .045), -s * (H_ + .020), .040), .021, .017)]
    return out + HD.wrist_to((-(H_ + .105), s * .0, -.085), (-(H_ + .045), s * -.004, -.030))


NEW.update(postaL=post(-1), postbL=post(1))
WRISTS = dict(postaL=(-(H_ + .105), .0, -.085), postbL=(-(H_ + .105), .0, -.085))


def add():
    HD.MESHES.update(NEW); HD.WRIST.update(WRISTS)
