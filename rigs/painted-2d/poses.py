"""Every pose he takes. Figure units, the hip is at (x, y), the ground is y 0, he looks to the left. example.py puts some of them on a clock."""
from dataclasses import replace

from figure import Pose

WET = dict(wet=1)

# --- 1. the sword is too heavy
HEAVE = Pose(x=36, y=-800, lean=13, bow=6, neck=-18, head=-4, sword=(-366, -1096, -20), elbow=(-1, -1), nfoot=(-170, 0, 0), ffoot=(230, 0, 0),
             clench=1, eye=1.12, look=(-1, -1), brow=(11, -9), pale=.35, cloak=(300, -400, .4), **WET)
SLIP = replace(HEAVE, x=20, lean=6, neck=-10, sword=(-392, -1070, -46), open_=(1, 1, .8, .5), pale=.8, clench=.0, jaw=.5, eye=1.12, brow=(-2, -8))
EMPTY = Pose(x=30, y=-810, lean=-6, bow=-10, neck=-12, head=-16, hold=(0, 0), near=(-300, -930), far=(-352, -960), elbow=(-1, -1), nfoot=(-170, 0, 0), ffoot=(230, 0, 0),
             jaw=.55, eye=.9, look=(-1, 4), brow=(-10, 4), pale=.5, cloak=(250, -380, 0), sword=(-400, -26, -92), **WET)
GRAB = Pose(x=130, y=-478, lean=-62, bow=-24, neck=34, head=10, sword=(-400, -34, -93), elbow=(-1, -1), nfoot=(-110, 0, 0), ffoot=(330, 0, 0),
            jaw=.2, eye=.9, look=(-1, 3), brow=(4, 0), cloak=(330, -700, .2), **WET)
PULL = Pose(x=170, y=-486, lean=-36, bow=-20, neck=22, head=12, sword=(-414, -318, -114), elbow=(-1, -1), nfoot=(-120, 0, 0), ffoot=(430, 0, 0),
            clench=1, eye=1.06, look=(-2, 2), brow=(13, -6), pale=.6, cloak=(370, -600, .3), **WET)
LOSE = Pose(x=230, y=-455, lean=-34, bow=-26, neck=-2, head=-12, hold=(0, 0), near=(-160, -420), far=(-210, -350), elbow=(-1, -1), nfoot=(-40, 0, 0), ffoot=(440, 0, 0),
            jaw=.6, eye=.62, look=(-1, 4), brow=(-12, 8), pale=.3, cloak=(330, -560, 0), sword=(-400, -28, -92), **WET)

# --- 2. he takes the sword back and listens
LISTEN = Pose(x=282, y=-800, lean=-10, bow=-14, neck=4, head=26, sword=(-262, -900, 180), elbow=(-1, -1), nfoot=(20, 0, 0), ffoot=(420, 0, 0),
              jaw=.16, eye=1.0, look=(-3, -4), brow=(-9, 2), cloak=(300, -430, 0), **WET)

# --- 2 and 3. one strike
GUARD = Pose(x=40, y=-800, lean=5, bow=0, neck=-6, head=2, sword=(206, -1634, 14), elbow=(1, 1), nfoot=(-190, 0, 0), ffoot=(300, 0, 0), clench=1, eye=.98, brow=(9, 0), cloak=(300, -420, .2))
SWING = Pose(x=0, y=-775, lean=-8, bow=-6, neck=0, head=4, sword=(-452, -1318, -44), elbow=(-1, -1), nfoot=(-290, -30, -8), ffoot=(350, 0, 0), clench=1, eye=1, brow=(12, -2), cloak=(420, -470, .8))
HIT = Pose(x=-40, y=-735, lean=-19, bow=-10, neck=12, head=4, sword=(-566, -966, -73), elbow=(-1, -1), nfoot=(-380, 0, 0), ffoot=(400, 0, 0), clench=1, eye=1, brow=(12, -2), cloak=(470, -500, 1))
LIFT = Pose(x=10, y=-790, lean=-4, bow=-4, neck=0, head=3, sword=(-372, -1540, -8), elbow=(-1, -1), nfoot=(-200, 0, 0), ffoot=(320, 0, 0), clench=1, eye=.95, brow=(8, 0), cloak=(320, -430, .3))
OVER = Pose(x=30, y=-792, lean=2, bow=-1, neck=-4, head=2, sword=(-96, -1752, 2), elbow=(1, 1), nfoot=(-190, 0, 0), ffoot=(300, 0, 0), clench=1, eye=.98, brow=(9, 0), cloak=(300, -420, .2))      # the hands pass over his head, never across his face
LOOK = Pose(x=-196, y=-742, lean=-27, bow=-15, neck=16, head=4, sword=(-404, -676, -168), hold=(1, 1), elbow=(-1, -1), nfoot=(-400, 0, 0), ffoot=(110, 0, 0), jaw=.22, eye=1.02, look=(-2, 3), brow=(-10, 0), cloak=(340, -520, 0))      # he leans in to see his first cut
REST = Pose(x=20, y=-815, lean=-4, bow=-10, neck=-2, head=-2, sword=(-330, -900, -122), elbow=(-1, -1), nfoot=(-190, 0, 0), ffoot=(260, 0, 0), jaw=.35, eye=.85, look=(-3, 1), brow=(-6, 2), cloak=(280, -420, 0))
WIPE = Pose(x=30, y=-815, lean=-1, bow=-6, neck=2, head=-6, sword=(-190, -800, -152), hold=(1, 0), near=(-190, -760), far=(-300, -1545), elbow=(-1, -1), nfoot=(-180, 0, 0), ffoot=(250, 0, 0),
            jaw=.25, eye=.6, look=(-1, 2), brow=(-4, 4), cloak=(270, -420, 0))      # the far arm wipes the brow, so the face stays free

# --- 4. stuck
BOUNCE = Pose(x=70, y=-760, lean=12, bow=10, neck=-14, head=-2, sword=(-250, -1330, 6), elbow=(-1, -1), nfoot=(-330, -46, -14), ffoot=(470, 0, 6), jaw=.5, eye=1.1, brow=(-6, -8), cloak=(180, -430, .6), **WET)
SKID = Pose(x=130, y=-610, lean=-36, bow=-18, neck=20, head=6, sword=(-470, -640, -104), elbow=(-1, -1), nfoot=(-250, 0, 0), ffoot=(700, 0, 14), clench=1, eye=1.1, brow=(4, -8), cloak=(470, -640, 1), **WET)
SKID2 = replace(SKID, x=176, y=-560, lean=-40, sword=(-430, -560, -106), ffoot=(790, 0, 20), jaw=.6, clench=0)
KNEES = Pose(x=230, y=-420, lean=-58, bow=-18, neck=34, head=0, hold=(0, 0), near=(-440, -40), far=(-520, -34), elbow=(-1, -1), nfoot=(520, -34, 62), ffoot=(610, -30, 62),
             jaw=.7, eye=1.05, brow=(-6, -4), dig=.2, cloak=(300, -720, .5), sword=(-640, -30, -86), **WET)
MUD = Pose(x=300, y=-404, lean=-71, bow=-16, neck=14, head=18, hold=(0, 0), near=(-520, -40), far=(-600, -34), elbow=(-1, -1), nfoot=(660, -34, 62), ffoot=(740, -30, 62),
           jaw=.18, eye=.62, look=(0, 4), brow=(-12, 8), dig=1, cloak=(330, -800, 0), sword=(-660, -26, -88), **WET)

# --- 5. today: the same body, bone for bone
DESK = replace(MUD, wet=0, dig=0)
DESK_LOOK = replace(DESK, neck=20, head=26, eye=.92, look=(-1, 2), brow=(-13, 7), jaw=.10, lean=-70)

# --- 6. one foot
LISTEN2 = replace(LISTEN, x=40, sword=(-504, -900, 180), nfoot=(-222, 0, 0), ffoot=(178, 0, 10), brow=(-12, 6), eye=.92, jaw=.2)
WRONG = Pose(x=40, y=-792, lean=4, bow=-2, neck=-4, head=0, sword=(206, -1628, 12), elbow=(1, 1), nfoot=(-170, 0, 0), ffoot=(210, 0, 10), eye=.8, brow=(-6, 4), jaw=.2, cloak=(290, -430, .2), **WET)
RIGHT = Pose(x=30, y=-760, lean=2, bow=-2, neck=-2, head=2, sword=(196, -1590, 10), elbow=(1, 1), nfoot=(-200, 0, 0), ffoot=(360, 0, 0), eye=1.02, look=(-4, 0), brow=(7, 0), cloak=(300, -440, .1), **WET)
LAND = Pose(x=-60, y=-715, lean=-22, bow=-12, neck=16, head=5, sword=(-566, -966, -73), elbow=(-1, -1), nfoot=(-400, 0, 0), ffoot=(470, 0, 0), eye=1.08, look=(-4, 0), brow=(6, -2), jaw=.22, cloak=(520, -500, 1), **WET)

THROUGH = replace(LAND, x=-70, y=-690, lean=-26, sword=(-470, -640, -126), jaw=.35, brow=(-4, -4), eye=1.1, cloak=(480, -520, .3))      # the blade went on through the wood

ALL = {k: v for k, v in list(globals().items()) if isinstance(v, Pose)}
