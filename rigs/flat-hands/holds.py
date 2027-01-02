"""Hand holds for Secukupnya. Each: (behind, front) round a thing in its own frame. The arm is drawn by the caller to WRIST."""
K='@ink'
LW=8
def f(p): return f'{p[0]:.1f},{p[1]:.1f}'
def smooth(pts):
    if len(pts)==2: return f'M{f(pts[0])} L{f(pts[1])}'
    d=f'M{f(pts[0])}'
    for i in range(1,len(pts)-1):
        a,b=pts[i],pts[i+1]
        e=b if i==len(pts)-2 else ((a[0]+b[0])/2,(a[1]+b[1])/2)
        d+=f' Q{f(a)} {f(e)}'
    return d
def S(d,w,c,cap='round'): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
def F(d,fill,w=LW): return f'<path d="{d}" fill="{fill}" stroke="{K}" stroke-width="{w}" stroke-linejoin="round"/>' if w else f'<path d="{d}" fill="{fill}"/>'
def fing(pts,w,sk): d=smooth(pts); return S(d,w+2*LW*.8,K)+S(d,w,sk)
def nail(x,y,a,s=1): return f'<g transform="translate({x},{y}) rotate({a}) scale({s})"><path d="M-7,-6 L3,-6 Q9,0 3,6 L-7,6 Q-10,0 -7,-6Z" fill="#F9DCC6" stroke="{K}" stroke-width="3"/></g>'

def jar_hold(sk,sh):
    """jar upside down, mouth at the bottom, middle at 0,0 (92 x 128). Palm to us behind the jar, thumb across the front, wrist at (112,6)"""
    back=F('M124,-24 C104,-36 84,-50 60,-52 L10,-50 L10,42 L58,44 C82,44 104,36 124,30Z',sk)
    fr=''
    for y,w,x in ((-44,18,-30),(-22,20,-25),(1,21,-23),(25,20,-26)):          # tips that come round the far edge
        fr+=fing([(-49,y-2),(-55,y+1),(x,y+3)],w,sk)
    # the ball of the thumb and the thumb, one shape
    fr+=F('M124,30 C104,38 88,48 66,44 C46,42 30,34 12,26 C-4,20 -6,2 10,0 C28,0 44,8 60,6 C74,2 80,-12 92,-22',sk)
    fr+=F('M140,-19 L92,-19 C82,-8 76,6 66,12 L62,36 C84,40 104,33 140,25Z',sk,0)
    fr+=S('M62,6 C74,2 82,-8 88,-16',5,K)+S('M22,22 C40,30 56,36 72,36',6,sh)+nail(8,12,190,1.05)
    return back,fr
def spoon_hold(sk,sh):
    """handle runs through 0,0 along +x (bowl) / -x (tail). Thumb on top, first finger bent under, the rest curled. wrist at (-62,78)"""
    back=fing([(-30,34),(6,28),(24,12)],22,sk)                 # first finger, behind the handle
    fr=''
    fr+=F('M-86,62 C-84,30 -74,2 -50,-10 C-36,-16 -22,-8 -16,4 L18,22 C26,34 24,52 14,60 C6,84 -14,92 -36,92 L-52,96Z',sk)
    fr+=fing([(-20,76),(4,78),(6,66)],17,sk)+fing([(-22,60),(12,62),(15,48)],19,sk)+fing([(-24,40),(16,42),(22,26)],21,sk)
    fr+=F('M-88,64 C-84,34 -72,10 -50,4 C-34,0 -20,20 -18,40 C-16,64 -22,78 -40,84 L-62,104 L-98,76Z',sk,0)
    fr+=fing([(-56,10),(-26,-16),(12,-10)],23,sk)+F('M-74,28 C-68,6 -52,-6 -36,-4 L-30,16 L-46,34Z',sk,0)
    fr+=nail(12,-12,8)+S('M-62,42 C-54,58 -46,68 -38,74',6,sh)
    return back,fr
def pinch(sk,sh,op=0.0):
    """hand hangs from the wrist (0,0; arm comes from +x), thumb and first two tips meet at (-70,92)"""
    g=op
    o=fing([(-50,-6),(-116,2),(-122,44)],16,sk)                      # small finger and ring finger stay loose
    o+=fing([(-50,-4),(-116,14),(-110,64)],18,sk)
    o+=fing([(-46,0),(-108,26),(-84-6*g,88)],20,sk)
    o+=fing([(-14,18),(-14,56),(-40+8*g,72-4*g),(-62+18*g,92-4*g)],22,sk)     # thumb, from under the hand
    o+=fing([(-40,4),(-94,36),(-72-8*g,92)],21,sk)                   # first finger, in front, meets the thumb
    o+=F('M22,-24 C-2,-30 -36,-30 -58,-16 C-70,-6 -72,8 -62,18 C-50,28 -34,36 -20,34 C-8,30 4,24 22,24Z',sk)
    o+=F('M34,-14 L0,-23 L-4,19 L34,20Z',sk,0)+F('M-66,-2 L-44,-14 L-30,24 L-58,22Z',sk,0)
    o+=S('M-50,-6 C-36,-16 -18,-18 0,-16',6,sh)+S('M-24,32 C-20,26 -14,22 -8,20',4,K)
    return o
def knife_hold(sk,sh):
    """handle runs along x through 0,0 (32 thick), blade to -x. Fingers come over the top and close under. wrist at (92,-6)"""
    back=fing([(30,-14),(-20,-34),(-52,-20)],20,sk)            # thumb along the far side
    fr=F('M100,-32 C74,-40 40,-48 4,-44 C-22,-42 -38,-34 -42,-22 L-34,4 L50,16 C68,22 84,20 100,18Z',sk)
    for x,w in ((42,17),(21,20),(-2,21),(-26,21)):
        fr+=fing([(x,-22),(x-7,4),(x+1,24)],w,sk)
    fr+=F('M106,-27 C74,-34 40,-42 4,-38 C-18,-36 -32,-30 -36,-20 L52,-12 L72,12 L126,14 L126,-23Z',sk,0)
    fr+=S('M-28,-26 q7,-5 13,0 M-4,-28 q7,-5 13,0 M19,-26 q7,-5 12,0',4,K)+S('M44,-28 C60,-26 76,-22 90,-16',6,sh)
    return back,fr
def guide(sk,sh):
    """the hand on the food: back up, tips tucked in, wrist at (0,0), arm from -x, tips at y=44"""
    o=fing([(14,14),(26,34),(46,42)],19,sk)
    for kx,w in ((98,17),(84,19),(68,20),(51,19)):
        o+=fing([(kx-34,-12),(kx+2,-14),(kx+3,14),(kx-9,42)],w,sk)
    o+=F('M-20,-23 C4,-32 40,-38 66,-30 C78,-26 84,-20 86,-12 C70,-4 52,6 40,16 C24,22 4,22 -20,22Z',sk)
    o+=F('M-34,-19 L4,-24 L4,18 L-34,18Z',sk,0)+F('M44,-24 L68,-24 L98,-14 L96,6 L42,14Z',sk,0)
    o+=S('M6,-14 C26,-24 44,-26 60,-22',6,sh)
    for kx in (77,60): o+=S(f'M{kx},8 L{kx-3},18',4,K)
    return o


def wrap(sk,sh):
    """fingers round the front of an upright glass or jug, thumb behind it. wrist at 0,0, arm from -x, middle of the thing about (84,4)"""
    back=fing([(14,-10),(40,-46),(74,-60)],22,sk)+nail(74,-61,-12)
    fr=''
    for y,w,x in ((36,17,84),(18,19,98),(-2,20,103),(-22,20,96)):
        fr+=fing([(30,y*.8),(62,y-9),(x-8,y-3),(x,y+7)],w,sk)
    fr+=F('M-18,-22 C2,-32 22,-40 42,-34 C54,-24 52,30 40,44 C26,46 6,32 -18,22Z',sk)
    fr+=F('M-34,-18 L2,-24 L34,-31 L62,-32 L62,-22 L56,-12 L62,-6 L56,8 L62,12 L56,26 L54,38 L38,41 L2,20 L-34,18Z',sk,0)
    for y in (-13,7,26): fr+=S(f'M62,{y-2} L48,{y}',LW*.8,K)
    return back,fr+S('M6,-12 C18,-20 28,-22 38,-20',6,sh)
