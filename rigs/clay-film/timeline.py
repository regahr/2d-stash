"""The long film as numbers: one source of truth for picture, words and sound. Plain Python, no Blender.
Seconds, metres, degrees. 30 pictures a second, 120 beats a minute (one beat = 15 pictures)."""
import math
FPS=30; LEN=31.85; N=int(round(LEN*FPS)); BPM=120

E=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(max(0.,min(1.,x)))          # smooth 0..1
S=lambda x:(lambda x:x*x*(3-2*x))(max(0.,min(1.,x)))
def K(t,k):                                                             # eased steps between (time,value) marks
    if t<=k[0][0]: return k[0][1]
    for a,b in zip(k,k[1:]):
        if t<b[0]: return a[1]+(b[1]-a[1])*E((t-a[0])/(b[0]-a[0]))
    return k[-1][1]
def KV(t,k): return [K(t,[(a,v[i]) for a,v in k]) for i in range(len(k[0][1]))]
pulse=lambda t,a,b,r=.12:E((t-a)/r)*(1-E((t-b+r)/r))
sh=lambda t,f,p=0:math.sin(2*math.pi*f*t+p)
ramp=lambda t,a,b:E((t-a)/(b-a))

# ---------------------------------------------------------------- two clocks
# The acting below keeps the times of the first 31 s version ("acting time"). Film time -> acting time:
CUT=14.15; OFF=-.50                                                      # from CUT on, acting time = film time - half a second
D=7.45                                                                    # everything after the long-neck part moved by this much
_CK=[(0,0),(1.45,1.45),(2.42,2.72),(3.60,3.90),(4.65,5.70),(5.90,6.95),(8.05,9.15),(9.65,10.75),(11.30,12.40),(11.55,12.62),(CUT,13.65),(16,15.5)]
def _lin(t):
    for a,b in zip(_CK,_CK[1:]):
        if t<=b[0]: return a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0])
    return _CK[-1][1]
def _early(t):                                                           # speed changes are eased over a quarter second
    r=min(.13,max(0,t),max(0,CUT-t)); return sum(_lin(t+r*q/4) for q in range(-4,5))/9
def old(t): return _early(t) if t<CUT else t+OFF
def film(o):                                                             # acting time -> film time
    if o>=CUT+OFF: return round(o-OFF,3)
    lo,hi=0.,CUT
    for _ in range(40):
        m=(lo+hi)/2
        if _early(m)<o: lo=m
        else: hi=m
    return round(lo,3)

# ---------------------------------------------------------------- the ride
# cart path: the people's centre on the ground, x (+ right), y (+ forward)
PATH=[(0.0,-5.2),(-0.02,-3.95),(-0.03,-2.76),(1.2,-3.3),(3.5,-0.9),(4.2,2.2),(3.4,4.8),(2.0,7.6),
      (0.8,9.6),(0.45,11.2),(1.9,13.8),(4.8,17.4),(6.5,20.0)]
PATH1=[(0.0,-5.2),(.35,-4.25),(1.30,-3.20),(2.4,-2.1)]+PATH[4:]                       # the first ride swings round the desk; PATH itself is the way back to it and away again
def _catmull(p,u):                                                      # point at u in [0, len(p)-1]
    i=min(int(u),len(p)-2); f=u-i
    a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
    return tuple(.5*((2*b[k])+(-a[k]+c[k])*f+(2*a[k]-5*b[k]+4*c[k]-d[k])*f*f+(-a[k]+3*b[k]-3*c[k]+d[k])*f**3) for k in (0,1))
class Track:                                                              # a path measured by its length
    def __init__(self,p):
        self.p=p; self.tab=[]; self.L=0.; a=_catmull(p,0)
        for i in range(1,2401):
            u=i/2400*(len(p)-1); q=_catmull(p,u); self.L+=math.dist(a,q); a=q; self.tab.append((self.L,u))
    def u(self,s):
        T=self.tab; lo,hi=0,len(T)-1
        if s<=0: return 0.
        if s>=self.L: return float(len(self.p)-1)
        while lo<hi:
            m=(lo+hi)//2
            if T[m][0]<s: lo=m+1
            else: hi=m
        s1,u1=T[lo]; s0,u0=T[lo-1] if lo else (0.,0.)
        return u0+(u1-u0)*(s-s0)/max(1e-9,s1-s0)
    def at(self,s): return _catmull(self.p,self.u(s))
    def s_of(self,i): return next((s for s,v in self.tab if v>=i-1e-9),self.L)
_A=Track(PATH1); _B=Track(PATH); _SH=_A.L-_B.L                           # lengths on the way back are shifted, so the wheels never jump
S1=0.0; SF=_B.s_of(2)+_SH; S2=_A.s_of(9); S3=_A.L
def trap(u,T,ta,tb=None):                                                # 0..1: speed up over ta, steady, brake over tb
    tb=tb or ta; u=max(0.,min(T,u)); v=1./(T-ta/2-tb/2)
    if u<ta: return v*u*u/(2*ta)
    if u>T-tb: return 1-v*(T-u)**2/(2*tb)
    return v*(u-ta/2)
LEAVE,STOP2,LEAVE2,ARRIVE,BACK,HOME,GO=5.90,8.05,14.40,16.05,13.00+D,15.55+D,22.55+D; SIGNPOP=13.70                      # film time: rolls off, at the egg, reverses, at the desk again, drives away for good
MOVES=((LEAVE,STOP2,S1,S2,.50,.55),(LEAVE2,ARRIVE,S2,S3,.40,.50),(BACK,HOME,S3,SF,.45,.95),(GO,GO+2.4,SF,SF+9.0,.85,.4))
def dist(t):                                                             # how far along the path the cart is, film time
    s=S1
    for t0,t1,a,b,ta,tb in MOVES:
        if t>t0: s=a+(b-a)*trap(t-t0,t1-t0,ta,tb)
    return s
def path_point(s,back): return _B.at(s-_SH) if back else _A.at(s)
def _heading(s,back):                                                         # turn of the path here, degrees, + = left, softened
    a=path_point(s+.6,back); b=path_point(s-.6,back)
    hd=math.degrees(math.atan2(-(a[0]-b[0]),a[1]-b[1])) if a!=b else 0.
    return max(-60,min(60,hd))*.5
def cart(t):
    back=t>(ARRIVE+BACK)/2; s=dist(t); p=path_point(s,back); v=(dist(t+1/120)-dist(t-1/120))*60
    yaw=sum(_heading(dist(t+q),back)*w for q,w in ((-.24,.1),(-.16,.15),(-.08,.15),(0,.2),(.08,.15),(.16,.15),(.24,.1)))*min(1,sum(pulse(t,t0,t1,.55) for t0,t1,*_ in MOVES))
    yaw=yaw+K(t,[(HOME-1.25,0),(HOME-.15,31),(GO+.2,31),(GO+1.0,0)])              # in the finale the cart faces the desk squarely
    bob=(.018*sh(t,3.4)+.008*sh(t,7.3,1.0))*min(1,abs(v)/2.5)
    kick=.05*pulse(t,STOP2-.2,STOP2+.05,.1)-.05*pulse(t,LEAVE2-.03,LEAVE2+.2,.1)+.05*pulse(t,ARRIVE-.2,ARRIVE+.05,.1)-.05*pulse(t,LEAVE-.03,LEAVE+.2,.1)-.04*pulse(t,BACK-.05,BACK+.15,.08)+.07*pulse(t,HOME-.05,HOME+.25,.12)-.06*pulse(t,GO-.02,GO+.3,.1)
    return dict(x=p[0],y=p[1],yaw=yaw,v=v,s=s,bob=bob,kick=kick)

# ---------------------------------------------------------------- camera: offset from the cart, never cuts
# each framing: (dx, dy, z, look_dx, look_dy, look_z, fov_vertical, focus)
FR=dict(rex=(-.17,-4.30,3.60, -.12,5.20,3.15, 34.0, 8.2),
        travel=(-.05,-4.55,4.20, 0.0,5.0,2.85, 40.0, 8.0),
        neck=(-.05,-4.55,3.85, -.10,4.6,3.72, 39.0, 5.6),
        egg=(-.05,-4.20,4.05, -.05,3.1,3.00, 36.0, 6.9),
        finale=(0.0,-4.40,3.66, -.20,3.0,3.04, 35.0, 6.0),
        doom=(0.0,-4.45,3.62, -.18,3.0,3.50, 40.0, 7.0))
def camera(t):
    names=[(0,'rex'),(5.75,'rex'),(6.6,'travel'),(7.2,'travel'),(8.2,'neck'),(14.35,'neck'),(14.95,'travel'),(15.4,'travel'),(ARRIVE+.35,'egg'),(BACK-.05,'egg'),(BACK+.65,'travel'),(BACK+1.2,'travel'),(HOME+.05,'finale'),
           (19.95+D,'finale'),(21.05+D,'doom'),(LEN,'doom')]
    f=[K(t,[(a,FR[n][i]) for a,n in names]) for i in range(8)]
    c=cart(min(t,GO)); shake=.012*pulse(t,20.05+D,LEN+.6,.6)                   # at the end the camera stays with the T-rex and the cart drives out of the picture
    pos=(c['x']+f[0]+shake*sh(t,11.3), c['y']+f[1], f[2]+c['bob']*.6+shake*sh(t,13.7,1))
    look=(c['x']+f[3], c['y']+f[4], f[5])
    return dict(pos=pos,look=look,fov=f[6],focus=f[7])

# ---------------------------------------------------------------- meteor: defined on screen (1080x1920), placed far in 3D
def meteor(t):                                                           # grows from the first second on
    return dict(x=K(t,[(0,850),(5.8,838),(14.3,846),(16.5,822),(12.9+D,842),(HOME,888),(20.0+D,900),(21.4+D,850),(22.6+D,770),(23.5+D,650),(24.1+D,545)]),
                y=K(t,[(0,322),(5.8,325),(14.3,318),(16.5,332),(12.9+D,318),(HOME,300),(20.0+D,310),(21.4+D,400),(22.6+D,500),(23.5+D,640),(24.1+D,800)]),
                r=K(t,[(0,12),(5.8,19),(14.3,27),(16.5,30),(12.9+D,38),(HOME,50),(20.0+D,72),(21.4+D,115),(22.6+D,165),(23.5+D,250),(24.1+D,430)]))
def doom(t): return K(t,[(0,0),(8.6,0),(12.9+D,.08),(HOME,.16),(19.9+D,.28),(20.85+D,.75),(23.3+D,1.0)])   # 0 = calm sky, 1 = orange
FL0=23.95+D
def flash(t): return S((t-FL0)/.16)                                      # white frame at the hit

# ---------------------------------------------------------------- the HR T-rex (station 1)
BUMP=3.00
def _rex_first(t):                                                      # the seed film's acting, head turn kept to three-quarter
    d={}
    d['lean']=K(t,[(0,13),(.22,13),(.42,17),(.60,15.5),(.80,20),(.98,18.5),(1.18,23),(1.42,23),(1.80,4),(2.42,5),(2.76,-4),(3.06,25.95),(3.30,24),(3.95,23),(4.52,22.5),(5.22,-3),(5.60,0),(9,0)])+.35*sh(t,8.5)*pulse(t,1.12,1.44)
    d['head']=K(t,[(0,2),(1.18,-6),(1.42,-6),(1.78,16),(2.40,18),(2.76,-9),(3.02,8),(3.14,-3),(3.44,8),(4.40,8),(4.95,-12),(5.40,2),(5.92,1),(6.08,-2),(6.30,7),(6.55,1),(6.80,3),(7.05,1),(9,1)])
    d['turn']=K(t,[(0,13),(.6,17),(1.2,11),(1.8,12),(2.05,5),(2.32,19),(2.70,10),(3.06,4),(4.44,8),(5.05,30),(5.45,27),(9,27)])
    d['tilt']=K(t,[(0,4),(1.2,10),(1.5,8),(1.85,0),(4.6,0),(5.2,3),(6.1,3),(6.35,-4),(7.0,-3),(9,-3)])
    d['neck']=K(t,[(0,4),(1.42,8),(1.8,2),(2.76,-6),(3.06,13),(3.3,11),(4.4,10),(5.2,-2),(9,0)])
    d['arm']=K(t,[(0,30),(1.2,42),(1.42,42),(1.80,2),(2.10,20),(2.42,20),(2.76,-6),(3.06,44),(3.92,40),(4.30,12),(5.30,6),(9,6)])
    d['fore']=K(t,[(0,6),(1.42,10),(1.80,25),(2.12,74),(2.42,74),(2.76,34),(3.06,8),(3.92,4),(4.35,26),(5.30,20),(9,20)])
    d['close']=K(t,[(0,0),(4.9,0),(5.45,1),(9,1)])
    d['claw']=16*sh(t,4.2)*pulse(t,-1,1.42)+13*sh(t,3.6)*pulse(t,3.26,3.90)-14*pulse(t,2.0,2.42)
    d['tail']=K(t,[(0,14),(1.2,24),(1.42,24),(1.85,0),(2.76,-6),(3.1,30),(3.9,26),(5.2,-3),(5.7,0),(9,0)])+3*sh(t,.45)
    d['look']=K(t,[(0,0),(1.5,0),(1.78,1),(2.42,1),(2.60,0),(4.18,0),(4.30,2),(9,2)])
    d['up']=K(t,[(0,.30),(1.2,.44),(1.42,.44),(1.65,.24),(2.42,.24),(2.76,.12),(3.02,.55),(3.14,.05),(4.2,.05),(4.9,.14),(5.5,.46),(9,.46)])
    d['lo']=K(t,[(0,.20),(1.2,.36),(1.5,.10),(3.1,0),(5.0,0),(5.5,.42),(9,.42)])
    for b in (2.02,4.62,5.62): d['up']=max(d['up'],pulse(t,b,b+.17,.07))
    d['up']=max(d['up'],pulse(t,BUMP-.05,BUMP+.12,.05))
    d['brow']=K(t,[(0,-.035),(1.42,-.045),(1.8,.045),(2.42,.05),(2.76,-.03),(3.12,.07),(4.3,.07),(5.5,.03),(9,.03)])
    d['browt']=K(t,[(0,17),(1.42,20),(1.8,-18),(2.42,-18),(2.76,14),(3.12,-16),(4.4,-14),(5.5,-7),(9,-7)])
    d['smile']=K(t,[(0,0),(5.12,0),(5.62,1),(9,1)])
    d['jaw']=K(t,[(0,6),(1.42,8),(1.58,11),(1.82,2),(2.7,2),(2.9,7),(3.06,3),(3.16,9),(3.6,6),(4.3,5),(4.9,0),(9,0)])+sum(a*pulse(t,p,q,.09) for p,q,a in ((5.96,6.17,11),(6.25,6.52,15),(6.60,6.95,12)))
    d['tongue']=0.
    return d
UNF=(25.75,25.95,26.13,26.31,26.52)                                     # Un-for-tu-nate-ly
def _rex_finale(t):
    d={}
    d['lean']=K(t,[(22,6),(22.9,6),(23.7,30),(23.85,29),(24.5,31),(25.3,30),(26.9,29),(27.4,2),(27.9,8),(28.6,14),(29.5,16),(30.0,20),(30.4,4),(31,2)])+sum(9*pulse(t,a,a+.17,.08) for a in (23.93,24.13,24.33))
    d['head']=K(t,[(22,8),(22.3,4),(22.8,-4),(23.8,-16),(24.6,-14),(25.6,-12),(26.9,-10),(27.35,-30),(27.8,-22),(28.6,-10),(29.5,-10),(30.2,-28),(31,-30)])+sum(5*pulse(t,a,a+.17,.08) for a in (23.93,24.13,24.33))
    d['turn']=K(t,[(22,0),(22.6,26),(23.8,32),(26.9,32),(27.35,4),(27.85,32),(29.6,32),(30.2,-6),(31,-6)])
    d['tilt']=K(t,[(22,0),(22.5,9),(23.0,8),(23.6,0),(25.4,-2),(25.9,9),(26.9,9),(27.3,0),(27.9,11),(29.6,11),(30.2,0),(31,0)])
    d['neck']=K(t,[(22,4),(23.8,14),(26.9,14),(27.35,-8),(27.9,12),(29.5,12),(30.2,-10),(31,-10)])
    d['arm']=K(t,[(22,28),(22.5,10),(23.6,12),(27.4,8),(28.0,44),(29.6,46),(30.3,30),(31,30)])
    d['fore']=K(t,[(22,10),(22.5,45),(23.6,20),(27.4,20),(28.0,6),(29.6,4),(31,30)])
    d['close']=K(t,[(22,0),(24.6,0),(25.2,.85),(26.9,1),(27.5,0),(31,0)])
    d['claw']=12*sh(t,3.6)*pulse(t,28.0,29.4)
    d['tail']=K(t,[(22,10),(24,4),(27.4,-8),(28,14),(31,20)])+3*sh(t,.45)
    d['look']=K(t,[(22,0),(22.20,0),(22.45,2),(23.75,2),(23.9,0),(24.45,0),(24.65,2),(27.0,2),(27.3,3),(27.75,3),(27.95,2),(30.0,2),(30.2,3),(31,3)])
    d['up']=K(t,[(22,.25),(22.5,.05),(23.6,.20),(25.5,.30),(25.9,.46),(26.9,.46),(27.3,.02),(29.4,.04),(30.3,.05),(30.55,1),(31,1)])
    d['lo']=K(t,[(22,.05),(23.0,.12),(24.7,.35),(25.9,.20),(27.3,0),(31,0)])
    for b in (22.05,24.62,26.75,28.9): d['up']=max(d['up'],pulse(t,b,b+.17,.07))
    d['brow']=K(t,[(22,.02),(22.5,.07),(24,.03),(25.9,.055),(27.3,.08),(29.6,.08),(31,.04)])
    d['browt']=K(t,[(22,-10),(22.5,-18),(23.6,-6),(25.9,-17),(27.3,-18),(31,-18)])
    d['smile']=K(t,[(22,0),(23.4,0),(23.9,1),(25.6,1),(25.8,.15),(31,0)])
    d['jaw']=K(t,[(22,7),(23.0,3),(25.6,0),(26.75,0),(27.3,13),(27.8,6),(29.6,8),(30.3,16),(31,16)])+sum(a*pulse(t,p,p+.19,.07) for p,a in zip(UNF,(12,10,13,9,8)))
    d['tongue']=0.; d['stretch']=K(t,[(22,0),(23.15,0),(23.8,1),(26.9,1),(27.35,.25),(27.85,1),(29.45,1),(30.0,0),(31,0)])
    return d
def _rex(t):
    if t<7.0: d=_rex_first(t); d['stretch']=0.
    elif t<22.0:                                                        # watches the cart go (mostly off screen)
        d=_rex_first(6.999); f=_rex_finale(22.0); m=ramp(t,7.0,8.2); n=ramp(t,21.0,22.0)
        d['turn']=K(t,[(7,27),(8.1,52),(9,30),(21,30),(22,0)]); d['smile']=1-ramp(t,7.4,8.6); d['close']=1-ramp(t,7.6,8.8)
        d['stretch']=0.
        for k in d:
            if k not in ('turn','smile','close','stretch'): d[k]=d[k]+(f[k]-d[k])*n
        d['turn']=d['turn']+(f['turn']-d['turn'])*n; d['smile']=d['smile']*(1-n); d['close']=d['close']*(1-n)
        d['up']=max(d['up'],pulse(t,8.3,8.47,.07))
    else: d=_rex_finale(t)
    d['breath']=.5+.5*sh(t,.42)
    return d
def rex(t):                                                              # acting time; he is still shouting when they roll back into view
    d=_rex(t); y=pulse(t,21.1,22.72,.18); d['jaw']+=y*(15+6*sh(t,2.6)); d['head']-=9*y; d['brow']+=.02*y; d['smile']*=1-y; return d
def badge_swing(n=int(32.5*FPS),sub=8):                                           # the badge lags behind the chest: one spring, solved once
    a=v=0.; out=[]; dt=1/FPS/sub; p=rex(0)['lean']; pv=0.
    for i in range(n*sub):
        l=rex(i*dt)['lean']; lv=(l-p)/dt; acc=(lv-pv)/dt; p,pv=l,lv
        v+=(-.55*max(-900,min(900,acc))-95*a-5.5*v)*dt; a+=v*dt
        if i%sub==0: out.append(a)
    return out

# ---------------------------------------------------------------- the desk phone
# skate 0..1 = how far it has slid; hop = handset height above the cradle; off = 0 on the cradle .. 1 lying beside it
def deskphone(t):
    u=max(0,t-BUMP); on=1. if u>0 else 0.
    skate=(1-math.exp(-u*7))*on
    air=max(0.,min(1.,u/.72)); hop=.80*math.sin(math.pi*air) if 0<u<.72 else 0.
    off=S((u-.04)/.66) if u>0 else 0.
    spin=360*S(min(u,.72)/.72) if u>0 else 0.
    wob=8*math.exp(-u*3.5)*sh(u,5)*(u>.72)
    lift=K(t,[(0,0),(23.12,0),(23.75,1),(29.42,1),(29.85,0),(31,0)])   # lifted only once his hand is around it
    swing=10*math.exp(-max(0,t-29.8)*2.0)*sh(t,2.6)*(t>29.42)
    return dict(skate=skate,hop=hop,off=off,spin=spin,wob=wob,lift=lift,swing=swing,yaw=18*(1-math.exp(-u*10))*on)

# ---------------------------------------------------------------- the three in the cart
# who: binocs (left, drives), app (middle, the applicant), flag (right)
def people(t): return _people(t,old(t))                                 # film time
def _people(ft,t):                                                       # ft = film time (the cart), t = acting time
    c=cart(ft); v=c['v']; brake=c['kick']; acc=sum((dist(ft-.10+q+.03)-2*dist(ft-.10+q)+dist(ft-.10+q-.03))/.0009*w for q,w in ((-.15,.06),(-.10,.12),(-.05,.2),(0,.24),(.05,.2),(.10,.12),(.15,.06)))   # bodies follow the cart a little late and softly
    base=dict(lean=2-9*max(-1,min(1,acc/16)),tw=0., sway=1.6*sh(t,1.7)*min(1,abs(v)/2), hy=0., hp=0., sag=0.)
    P={k:dict(base) for k in ('binocs','app','flag')}
    b=P['binocs']; a=P['app']; f=P['flag']
    # binocs girl
    b['lean']+=K(t,[(0,6),(1.2,9),(2.9,7),(3.1,11),(4.6,8),(5.0,2),(7,3),(9,8),(12.2,8),(12.6,-3),(13.4,3),(14.4,0),(16.6,7),(18.0,9),(19.0,4),(19.6,2),(22,5),(23.6,8),(27.0,3),(27.35,-6),(28.4,-5),(29.2,4),(29.7,6),(31,2)])
    b['hy']=K(t,[(0,6),(3.0,6),(3.22,8),(3.50,-48),(4.05,-48),(4.45,2),(6.7,6),(7.0,-24),(7.6,-24),(8.0,0),(10.70,0),(10.95,-44),(11.7,-44),(12.2,0),(12.7,-8),(13.45,22),(13.9,-34),(14.5,-30),(15.0,0),(19.05,0),(19.25,-44),(19.45,-44),(19.80,-82),(21.7,-84),(22.4,-6),(23.2,-16),(24.7,-16),(24.95,-46),(25.6,-46),(25.9,-14),(26.75,-14),(27.0,-44),(27.25,-40),(27.45,-14),(28.2,-14),(28.5,-46),(29.3,-46),(29.6,-20),(31,-10)])
    b['hp']=K(t,[(0,-6),(3.0,-9),(4.5,-4),(7,0),(9.2,-14),(10.6,-10),(12.2,-6),(12.62,-28),(13.45,-2),(14.6,0),(16.6,6),(19.6,-4),(22,0),(26.9,0),(27.35,-34),(28.2,-30),(28.5,-4),(29.3,-4),(29.6,-26),(31,-26)])
    b['tw']=K(t,[(0,0),(19.5,0),(19.85,-26),(21.6,-26),(22.3,0),(31,0)])
    b['bino']=0.
    b['lever']=pulse(t,6.55,7.45,.28)+pulse(t,13.60,14.35,.25)+pulse(t,15.1,15.75,.25)+pulse(t,19.60,20.45,.24)+pulse(t,29.10,30.05,.22); b['lean']+=7*b['lever']
    # applicant
    a['lean']+=K(t,[(0,2),(1.5,4),(2.9,4),(3.1,8),(4.5,6),(5.0,0),(6.7,0),(7.0,4),(8.2,1),(9.4,6),(10.3,8),(10.56,17),(10.85,2),(11.8,0),(12.6,-3),(13.6,1),(15.5,0),(16.4,8),(19.0,4),(19.5,-4),(20.4,-5),(21.9,4),(22.4,22),(22.75,25),(23.3,24),(23.75,20),(25.4,18),(25.9,15),(26.8,10),(27.2,9),(27.45,7),(28.1,8),(28.5,13),(29.42,13),(29.75,0),(31,-3)])
    a['hy']=K(t,[(0,0),(3.1,0),(3.45,42),(4.0,42),(4.4,0),(6.9,0),(7.3,-14),(8.0,0),(12.2,0),(12.7,-8),(13.45,24),(14.4,28),(15.0,0),(19.05,0),(19.25,34),(19.45,30),(19.82,-78),(20.7,-80),(21.6,-60),(22.3,4),(23.0,0),(24.62,0),(24.88,-42),(25.35,-42),(25.65,0),(26.75,0),(27.05,26),(27.25,20),(27.45,4),(28.3,8),(28.6,4),(29.5,0),(29.8,-20),(31,-26)])
    a['hp']=K(t,[(0,-6),(3.0,-9),(4.5,-4),(6.6,2),(6.95,8),(7.6,-2),(9.2,-14),(10.4,-16),(10.95,4),(11.6,4),(12.2,-10),(12.62,-28),(13.45,0),(13.8,8),(15.0,0),(16.4,8),(18.6,8),(19.1,14),(19.55,-6),(22.2,-4),(22.7,12),(23.1,12),(23.7,-8),(24.62,-8),(24.88,6),(25.35,6),(25.7,-8),(26.2,-2),(26.95,6),(27.38,-34),(28.1,-32),(28.45,-5),(29.4,-5),(29.8,-24),(31,-20)])
    a['sag']=K(t,[(0,0),(6.55,0),(6.95,1),(7.7,1),(8.2,0),(13.1,0),(13.7,.5),(14.8,.2),(16.0,0),(18.8,0),(19.15,.8),(19.45,.8),(19.7,0),(26.3,0),(26.95,1),(27.4,0),(31,0)])
    a['tw']=K(t,[(0,0),(19.5,0),(19.85,-16),(21.6,-16),(22.3,0),(24.6,0),(24.9,-10),(25.4,-10),(25.7,0),(31,0)])
    a['cv']=K(t,[(0,0),(7.60,0),(8.40,.62),(9.0,.62),(9.6,1),(10.55,1),(11.55,.93),(12.15,0),(31,0)])   # his CV: up from the waist, held out; after the bite his empty hands stay up for a moment
    a['both']=pulse(t,9.1,12.0,.3)
    a['reach']=K(t,[(0,0),(22.35,0),(22.65,.5),(23.02,1),(29.40,1),(29.72,0),(31,0)])                 # left hand: on the desk handset before it is lifted
    # right hand, his own phone: 0 at his hip, .35 held up beside him so we see it ring, 1 at his ear
    a['ear']=K(t,[(0,0),(24.50,0),(24.85,.35),(25.38,.35),(25.68,1),(26.80,1),(27.15,.12),(28.05,.12),(28.40,1),(29.42,1),(29.72,.1),(31,.1)])
    a['hop']=sum(.05*max(0,math.sin(math.pi*(t-q)/.22)) if q<t<q+.22 else 0 for q in (19.62,19.88,24.80))
    # flag bearer
    f['lean']+=K(t,[(0,3),(1.5,5),(3.1,9),(4.5,7),(5.1,0),(7,3),(9.5,5),(12.2,5),(12.6,-3),(13.6,3),(16.4,8),(19.0,4),(19.5,-4),(22,3),(22.9,1),(23.6,-5),(26.8,0),(27.35,-10),(28.4,-8),(29.0,2),(31,0)])
    f['hy']=K(t,[(0,-4),(3.1,-4),(3.5,40),(4.0,40),(4.4,0),(6.8,-4),(7.1,18),(7.6,30),(8.0,0),(10.70,0),(10.95,42),(11.7,42),(12.2,8),(12.7,0),(13.45,26),(13.9,40),(14.5,36),(15.0,0),(19.05,0),(19.25,44),(19.45,40),(19.84,-70),(21.6,-72),(22.4,10),(23.0,14),(24.7,14),(24.95,46),(25.6,46),(25.9,10),(26.75,10),(27.0,42),(27.25,38),(27.45,6),(28.2,8),(28.5,44),(29.3,44),(29.6,10),(31,0)])
    f['hp']=K(t,[(0,-6),(3.0,-9),(4.5,-4),(7,0),(9.2,-14),(12.2,-8),(12.62,-28),(13.45,-2),(15,0),(16.4,6),(19.6,-6),(22,-4),(23.6,-16),(26.9,-8),(27.38,-36),(28.2,-34),(28.5,-4),(29.3,-4),(29.7,-26),(31,-22)])
    f['tw']=K(t,[(0,0),(19.5,0),(19.85,-20),(21.6,-20),(22.3,0),(31,0)])
    f['sag']=K(t,[(0,0),(6.6,0),(7.0,1),(7.7,1),(8.2,0),(13.2,0),(13.8,1),(15.0,.3),(16.0,0),(18.9,0),(19.25,1),(19.5,0),(26.2,0),(26.9,1),(27.3,0),(31,0)])
    f['flag']=flag_droop(t); f['wave']=flag_wave(t)
    f['lift']=K(t,[(0,0),(19.55,0),(19.8,.8),(21.6,.8),(22.2,0),(29.3,0),(29.6,1),(31,1)])
    f['low']=K(t,[(0,0),(15.0,0),(15.6,1),(19.25,1),(19.62,0),(22.75,0),(23.15,1),(29.15,1),(29.5,0),(31,0)])   # pulled down out of the way: egg, and the T-rex's teeth
    return P
def flag_droop(t):                                                       # 0 upright .. 1 drooped flat to the side
    return K(t,[(0,0),(1.0,0),(3.0,0),(3.12,-.12),(3.35,.05),(3.6,0),(6.62,0),(7.15,1),(7.6,.92),(8.15,0),(13.50,0),(13.85,1),(14.05,.9),(14.7,0),(19.45,0),(19.68,-.10),(19.9,0),(29.3,0),(29.5,-.14),(29.75,0),(31,0)])
def flag_wave(t): return .5+pulse(t,8.15,9.0)+pulse(t,19.65,20.2)+1.6*pulse(t,20.0,22.0)+pulse(t,24.55,25.5)+1.2*pulse(t,29.2,31.0)+.8*pulse(t,27.0,29.0)

# ---------------------------------------------------------------- the long-neck (station 2)
NECKSAYS=(12.60,12.78,12.94,13.10,13.34)                                  # film time: We'll keep it on file
def longneck(t,ft):                                                       # t = acting time, ft = film time (the lump and his line)
    # head target in world space
    hx,hy,hz=KV(t,[(0,(-.55,15.8,7.9)),(9.05,(-.55,15.8,7.9)),(10.05,(-.30,12.30,3.86)),(10.45,(-.22,12.08,3.68)),(10.75,(-.30,12.45,3.98)),
                    (11.5,(-.28,12.60,3.95)),(12.2,(-.15,12.60,4.05)),(12.66,(.42,13.30,5.10)),(13.55,(.42,13.34,5.06)),(14.15,(-.55,15.8,7.9)),(31,(-.55,15.8,7.9))])
    chew=pulse(t,10.75,12.25,.15)
    jaw=K(t,[(0,0),(9.9,0),(10.2,22),(10.45,22),(10.58,0),(31,0)])+chew*9*abs(sh(t,2.0))+sum(a*pulse(ft,p,p+.17,.07) for p,a in zip(NECKSAYS+(13.58,),(11,13,8,10,14,7)))
    grind=chew*7*sh(t,2.0,1.2)                                            # sideways, like a cow
    up=K(t,[(0,.25),(9.6,.10),(10.5,.12),(10.9,.50),(12.45,.55),(12.6,1.0),(12.85,1.0),(13.05,.20),(14,.25),(31,.25)])
    for b in (9.55,11.62): up=max(up,pulse(t,b,b+.16,.07))
    lump=(ft-11.62)/1.15                                                    # 0 at the throat .. 1 at the body
    brow=K(t,[(0,.02),(10.0,.07),(10.9,.01),(12.5,.01),(12.62,.08),(13.1,.02),(31,.02)])
    return dict(head=(hx,hy,hz),jaw=jaw,grind=grind,up=up,lump=lump,brow=brow,tilt=K(t,[(0,0),(10.8,0),(11.2,10),(12.4,10),(12.62,-4),(13.2,0),(31,0)]),
                turn=K(t,[(0,0),(10.6,0),(11.2,9),(12.5,9),(13.2,0),(31,0)]))
def cv_state(t):                                                          # 'hand' then in the mouth then gone
    if t<10.55: return ('hand',0.)
    if t<12.4: return ('mouth',E((t-11.15)/1.20))
    return ('gone',1.)

# ---------------------------------------------------------------- the hatchery (station 3)
def egg(t):
    wob=sum(a*math.exp(-((t-q)/.11)**2)*sh(t-q,3.4) for q,a in ((15.75,7.),(16.05,9.),(16.32,13.)))
    pop=K(t,[(0,0),(16.45,0),(16.62,1),(18.35,1),(18.55,.55),(18.95,.55),(19.08,0),(31,0)])            # lid up .. shut
    rise=K(t,[(0,0),(16.55,0),(16.95,1.06),(17.1,1.0),(18.25,1.0),(18.9,0),(31,0)])                    # baby up out of the cup
    look=K(t,[(0,0),(16.9,0),(17.1,-16),(17.38,14),(17.62,0),(17.7,0),(17.9,34),(18.6,30),(18.95,0),(31,0)])   # + = toward the card (its left)
    nod=K(t,[(0,0),(17.9,0),(18.15,-10),(18.45,16),(18.9,20),(31,20)])                                 # + = chin down
    up=K(t,[(0,.0),(17.0,.0),(17.9,.05),(18.15,.45),(18.6,.62),(31,.62)])
    for b in (17.42,17.5): up=max(up,pulse(t,b,b+.13,.05))
    jaw=12*pulse(t,16.95,17.22,.10)+8*pulse(t,17.28,17.42,.05)
    pull=K(t,[(0,0),(18.3,0),(18.55,1),(19.0,1),(19.2,0),(31,0)])                                      # little hands on the lid
    return dict(wob=wob,pop=pop,rise=rise,look=look,nod=nod,up=up,jaw=jaw,pull=pull,brow=K(t,[(0,.0),(17.9,.0),(18.3,.05),(31,.05)]))
def raptor(t):
    rise=K(t,[(0,0),(17.05,0),(17.55,1.07),(17.75,1.0),(19.45,1.0),(19.9,.0),(31,0)])
    card=K(t,[(0,0),(17.35,0),(17.72,1.08),(17.9,1.0),(31,1.0)])
    head=K(t,[(0,0),(17.5,0),(17.75,-12),(18.1,6),(19.5,6),(19.8,-20),(31,-20)])                      # tilt
    jaw=sum(14*pulse(t,p,p+.16,.06) for p in (17.62,17.82,18.04,18.3))
    lids=max(.35,pulse(t,18.7,18.87,.06))
    return dict(rise=rise,card=card,tilt=head,jaw=jaw,up=lids)

def pop(t,at):                                                            # a sign springing up out of the ferns
    u=(t-at)/.45
    return 0. if u<=0 else 1. if u>=1.6 else 1-math.exp(-6*u)*math.cos(7*u)

# ---------------------------------------------------------------- words on screen (laid on afterwards)
# (words, times each word appears, time it leaves, x, y of first line, size, style)
# style 'line' = a dinosaur; 'shout' = grows as the shouter gets nearer; 'friend' = a white speech bubble with a tail to his head (tail x, y last)
TEXT=[
 ("We'll|call you.",tuple(film(q) for q in (5.96,6.25,6.60)),film(7.10),78,790,112,'line'),
 ("We'll keep|it on file.",NECKSAYS,14.45,56,700,86,'line'),
 ("COME BACK!",(film(19.50),film(19.72)),film(22.62),None,300,150,'shout'),
 ("Unfortunately...",(film(25.75),),film(27.10),70,278,96,'line'),
 ("We'll|call you.",tuple(film(q) for q in (28.45,28.70,28.95)),23.05+D,60,770,100,'friend',(372,1262)),
]
# ---------------------------------------------------------------- sound: (time, cue, gain dB, pan -1..1)
def cues():                                                               # written in acting time, handed out in film time
    q=[(0.0,'amb',-30,0),(0.0,'cart_settle',-18,.0),(0.02,'meteor_far',-32,.5),(14.75,'sign_pop',-16,.3),
       (.22,'rex_strain',-14,.15),(.80,'rex_strain',-14,.15),(1.18,'rex_grunt',-12,.15),(1.55,'rex_sigh',-14,.2),(2.02,'blink',-30,.2),
       (2.62,'whoosh',-16,.1),(3.00,'thunk',-10,-.2),(3.02,'phone_skate',-10,-.3),(3.04,'handset_fly',-12,-.3),(3.55,'handset_land',-10,-.25),
       (3.06,'gasp',-20,0),(3.12,'flag_snap',-20,.5),(3.6,'offhook',-22,-.3),(4.3,'creak',-20,.1),(5.05,'smile_ding',-20,.2),(5.45,'badge_clink',-24,.2),
       (6.65,'flag_droop',-18,.4),(6.95,'lever',-14,-.5),(7.0,'motor',-16,0),(7.75,'paper',-16,.1),(8.95,'brake',-18,0),(9.05,'neck_whoosh',-16,-.4),(9.85,'neck_low',-16,-.3),(10.5,'chomp',-10,0),(10.55,'paper_tear',-14,0),(10.62,'gasp',-20,0),
       (10.85,'munch',-12,-.1),(11.30,'munch',-13,-.1),(11.80,'munch',-14,-.1),(12.62,'gulp',-9,0),(12.68,'swallow_slide',-11,-.3),(13.52,'flag_droop',-18,.4),(13.85,'lever',-14,-.5),(13.9,'motor',-16,0),
       
       (15.55,'brake',-18,0),
       (15.75,'egg_knock',-14,-.1),(16.05,'egg_knock',-13,-.1),(16.32,'egg_knock',-12,-.1),(16.50,'egg_crack',-11,-.1),(16.62,'egg_pop',-10,-.1),
       (16.95,'baby_chirp',-10,-.1),(17.28,'baby_chirp2',-13,-.1),(17.2,'rustle',-18,-.5),(17.62,'raptor_q',-10,-.4),(17.72,'card_flip',-16,-.3),
       (18.35,'baby_whimper',-14,-.1),(18.55,'egg_drag',-16,-.1),(19.05,'egg_clop',-11,-.1),
       (19.50,'roar_far',-8,0),(19.62,'flag_snap',-16,.5),(19.65,'gasp',-18,0),(20.0,'lever',-14,-.5),(20.0,'reverse_beep',-16,0),(20.5,'reverse_beep',-16,0),(21.0,'reverse_beep',-16,0),(21.5,'reverse_beep',-16,0),(22.0,'reverse_beep',-18,0),
       (20.05,'motor_fast',-16,0),(21.5,'roar_far',-12,0),(22.2,'screech',-16,0),(22.8,'rex_whine',-16,.1),(23.12,'handset_pick',-18,-.2),
       (23.93,'boop1',-12,.0),(24.13,'boop2',-12,.0),(24.33,'boop3',-12,.0),(24.60,'ring',-9,.25),(25.08,'ring',-9,.25),(25.50,'phone_pick',-18,.2),
       (27.40,'rumble',-10,0),                          # no sound under the flag at 26: the silence is the joke
       (27.45,'sky_rise',-14,0),(27.9,'rex_whine',-14,.1),(29.2,'flag_snap',-14,.5),
       (29.80,'handset_land',-12,-.2),(29.42,'lever',-12,-.5),(29.5,'motor_fast',-12,.3),
       (30.3,'fall_whistle',-14,.2),(30.95,'impact',-4,0)]
    return [(film(a),*b) for a,*b in q]+[(SIGNPOP,'sign_pop',-11,.3)]
VOICE=[(film(5.96),'hr_rex','We\'ll call you.',1.0),(NECKSAYS[0],'hr_neck',"We'll keep it on file.",1.40),(film(17.62),'hr_raptor',"Five years' experience?",1.1),
       (film(19.50),'hr_shout','Come back!',.8),(film(25.75),'hr_rex','Unfortunately...',1.0),(film(28.45),'applicant',"We'll call you.",1.0)]
MUSIC_DIPS=[(film(2.96),film(3.25)),(11.52,11.92),(film(19.02),film(19.50))]            # joke beats: music dips 7 dB, back on the payoff
MUSIC_STOPS=[(film(25.70),film(29.45))]                                  # the one planned silence: "Unfortunately..." and the meteor
SECTIONS=[(0,LEAVE,'tiptoe'),(LEAVE,STOP2,'ride'),(STOP2,LEAVE2,'neck'),(LEAVE2,ARRIVE,'ride'),(ARRIVE,film(19.02),'hatch'),(film(19.5),HOME,'gallop'),(HOME,film(25.7),'hope'),(film(29.45),LEN,'finale')]

if __name__=='__main__':                                                 # sudden jumps show up here, before any picture is drawn
    worst={}
    def flat(t):
        out={}
        for n,f in (('rex',rex),('egg',egg),('rap',raptor),('phone',deskphone)):
            for k,v in f(old(t)).items():
                if isinstance(v,(int,float)): out[n+'.'+k]=v
                else:
                    for i,x in enumerate(v): out[f'{n}.{k}{i}']=x
        for w,p in people(t).items():
            for k,v in p.items(): out[w+'.'+k]=v
        c=cart(t); out.update({'cart.x':c['x'],'cart.y':c['y'],'cart.yaw':c['yaw']})
        cm=camera(t)
        for i,x in enumerate(cm['pos']): out[f'cam.pos{i}']=x
        for i,x in enumerate(cm['look']): out[f'cam.look{i}']=x
        return out
    prev=flat(0)
    for i in range(1,int(LEN*FPS*4)+1):
        d=flat(i/FPS/4)
        for k in d:
            s=abs(d[k]-prev[k])*FPS*4
            if s>worst.get(k,(0,0))[0]: worst[k]=(round(s,2),round(i/FPS/4,2))
        prev=d
    for k in sorted(worst): print(f'{k:16} fastest {worst[k][0]:9.2f} per second at {worst[k][1]:6.2f} s')
    print('badge swing',round(min(badge_swing()),1),round(max(badge_swing()),1))
    print('path length',round(_A.L,1),'stops at',round(SF,2),round(S2,2),round(S3,2))
    print('top cart speed',round(max(abs(cart(i/30)['v']) for i in range(N)),2),'m/s')
