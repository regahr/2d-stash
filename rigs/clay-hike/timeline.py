"""Movement as functions of time: walking with planted boots, weight, falling, sinking, sliding, landing."""
import json, math, os, random, sys
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); PLAN = HERE
sys.dont_write_bytecode = True
import shots as H
import hiker as K
from hiker import add, sub, mul, lerp, mv, mm, Rx, Ry, Rz, F
import evening as E
