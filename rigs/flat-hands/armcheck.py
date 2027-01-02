"""python3 armcheck.py : looks at every arm in every 3rd picture. Fails (exit 1) when a pose that is held for .25 s or more is not a possible arm.
  upper arm too short | forearm too short | shoulder off the body | elbow on the face | bone stretched"""
import math,sys
import film,kit,rig
from timeline import *
log=[]; real=kit.arm
def arm(name,sh,el,wr,r,*a,**k):
    log.append((name,sh,el,wr,r)); return real(name,sh,el,wr,r,*a,**k)
kit.arm=arm
import scenes; scenes.arm=arm
heads={}; rh=rig.head; rb=rig.body
def head(who,x,y,s,*a,**k): heads[who]=(x,y,s); return rh(who,x,y,s,*a,**k)
def body(who,x,y,s,*a,**k): heads[who+'b']=(x,y,s); return rb(who,x,y,s,*a,**k)
rig.head=head; rig.body=body
bad={}
STEP=3
for i in range(0,round(tC*FPS),STEP):
    t=i/FPS; log.clear(); heads.clear(); film.svg(t)
    for n,sh,el,wr,r in log:
        who=n.split('-')[0]; w=[]
        u,f=math.dist(sh,el)/r,math.dist(el,wr)/r
        if el[1]>1420 and who=='him': continue      # out of sight behind the counter
        if u<2.2: w.append('upper arm too short')
        if f<1.3: w.append('forearm too short')
        if u>5.4 or (f>5.4 and wr[1]<1500): w.append('stretched')
        if who+'b' in heads:
            x,y,s=heads[who+'b']; side=min(abs(sh[0]-(x+d*165*s)) for d in (-1,1))
            if sh[1]<1450 and (side>85*s or abs(sh[1]-(y+245*s))>85*s): w.append('shoulder off the body')
        if who in heads:
            x,y,s=heads[who]
            if ((el[0]-x)/(118*s))**2+((el[1]-y)/(150*s))**2<1: w.append('elbow on the face')
        for q in w: bad.setdefault((n,q),[]).append(i)
out=0
for (n,q),fr in sorted(bad.items()):
    run=[fr[0]]
    for a in fr[1:]+[10**9]:
        if a-run[-1]<=STEP: run.append(a); continue
        if (run[-1]-run[0])/FPS>=.25: out+=1; print(f'{n}: {q}, {run[0]/FPS:.2f} to {run[-1]/FPS:.2f} s')
        run=[a]
print('arms ok' if not out else f'{out} arm problems'); sys.exit(bool(out))
