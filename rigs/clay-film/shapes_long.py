"""New creature shapes from maths -> long.npz. Run: python shapes_long.py   (needs numpy, scikit-image)
Each shape is in its own local space: +x forward, z up, metres."""
import numpy as np, time, sys
sys.dont_write_bytecode=True
from hand import seg, smin, mesh, normals
import dino as T                                                        # the T-rex's head maths, reused for the raptor
A=lambda *p:np.array(p,float)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r): q=(P-A(*c))/A(*r); return (np.linalg.norm(q,axis=-1)-1)*min(r)
Sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def outn(v,t): n=normals(v,t); return n*np.sign((n*(v-v.mean(0))).sum(1).mean())
# ---- long-neck: body + neck (skinned later), head and jaw (rigid)
NECK=[(0.85,0,2.55),(1.42,0,3.62),(1.74,0,4.72),(1.92,0,5.82),(2.02,0,6.86),(2.10,0,7.86),(2.16,0,8.20)]
NR=[.62,.50,.40,.33,.29,.26,.25]
def ln_body(P):
    Q=P.copy(); Q[...,1]=np.abs(P[...,1])
    d=ell(P,(0,0,1.85),(1.55,1.00,1.10)); d=smin(d,ell(P,(.55,0,2.20),(.95,.80,.85)),.30)
    for a,b,r0,r1 in zip(NECK,NECK[1:],NR,NR[1:]): d=smin(d,seg(P,a,b,r0,r1),.16)
    for x in (.75,-.85): d=smin(d,seg(Q,(x,.62,1.60),(x+.05,.70,.0),.36,.30),.20)        # four pillar legs
    d=smin(d,seg(P,(-1.25,0,1.85),(-2.6,0,1.05),.55,.20),.25); d=smin(d,seg(P,(-2.6,0,1.05),(-3.7,0,.75),.20,.05),.10)
    return d
def ln_colors(v,n):
    base=A(.165,.330,.200); belly=A(.62,.66,.42); spot=A(.075,.185,.120)
    x,y,z=v.T; c=np.tile(base,(len(v),1))
    front=Sm((n[:,0]*.85+(-n[:,2])*.5-.35)/.35)
    g=np.sin(x*3.7+1.3)*np.sin(y*4.1)*np.sin(z*3.3+.4)+.55*np.sin(x*7.1+y*5.3+z*6.2)
    sp=Sm((g-.35)/.45)*(1-front)*.6
    c=c*(1-sp[:,None])+spot*sp[:,None]; c=c*(1-front[:,None])+belly*front[:,None]
    return c
def arc_param(v):                                                       # 0 at the neck base .. 6 at the head joint; -1 = body
    P=A(*NECK[0]) ; best=np.full(len(v),1e9); s=np.zeros(len(v))
    for i,(a,b) in enumerate(zip(NECK,NECK[1:])):
        a,b=A(*a),A(*b); ab=b-a; t=np.clip(((v-a)@ab)/(ab@ab),0,1); d=np.linalg.norm(v-a-t[:,None]*ab,axis=1)-(NR[i]+(NR[i+1]-NR[i])*t)
        m=d<best; best[m]=d[m]; s[m]=i+t[m]
    return s,best
def ln_weights(v):                                                      # bones: 0 root(body), 1..6 the neck pieces
    s,dmin=arc_param(v); W=np.zeros((len(v),7)); body=ell(v,(0,0,1.85),(1.55,1.00,1.10))
    neck=Sm((s-.05)/.55)*Sm((dmin*-1+.35)/.20)                           # how much a point follows the neck
    neck=np.where(v[:,2]>3.0,1.0,neck*(v[:,0]>.45))
    i=np.clip(np.floor(s-.5).astype(int),0,5); f=np.clip(s-.5-i,0,1); f=Sm(f)
    for k in range(6):
        W[:,1+k]+=neck*np.where(i==k,1-f,0);
        if k<5: W[:,2+k]+=neck*np.where(i==k,f,0)
        else: W[:,6]+=neck*np.where(i==5,f,0)
    W[:,0]=1-W[:,1:].sum(1)
    return np.clip(W,0,1)/np.clip(W,0,1).sum(1,keepdims=True)
def ln_head(P):
    Q=P.copy(); Q[...,1]=np.abs(P[...,1])
    d=ell(P,(.18,0,.06),(.44,.36,.33)); d=smin(d,T.scone(P,(.30,0,-.01),(.96,0,-.09),(.27,.20),(.20,.15),2.4),.12)
    d=smin(d,ell(Q,(.90,.09,.06),(.085,.060,.045)),.05); d=smin(d,ell(Q,(.20,.26,.25),(.17,.11,.09)),.07); d=smin(d,seg(P,(-.25,0,-.02),(.15,0,0),.25,.28),.10)
    d=smax(d,-ell(Q,(.36,.335,.135),(.105,.085,.105)),.03); d=smax(d,-ell(Q,(1.02,.085,.045),(.035,.030,.022)),.01)
    return smax(d,-.175-P[...,2],.03)
def ln_jaw(P):
    d=T.scone(P,(.12,0,-.235),(.90,0,-.255),(.215,.085),(.150,.068),2.4); return smax(d,P[...,2]+.172,.02)
# ---- HR raptor: the T-rex head squeezed narrow and long, its own colours
RS=A(.78,.56,.56)                                                        # raptor = T-rex head scaled by this
def rp_head(P): return T.head(T.HO+P/RS)*.6
def rp_jaw(P): return T.jaw(T.HO+P/RS)*.6
def rp_colors(v,n,jaw=False):
    base=A(.030,.260,.285); cream=A(.78,.72,.52); dark=A(.012,.095,.130)
    x,y,z=v.T; c=np.tile(base,(len(v),1))
    under=Sm((-n[:,2]-.05)/.4) if not jaw else np.ones(len(v))
    band=Sm((np.sin(x*24)-.45)/.25)*Sm((z-.10)/.08)*(1-under)
    c=c*(1-band[:,None])+dark*band[:,None]; c=c*(1-under[:,None])+cream*under[:,None]
    return c
# ---- the hatchling: all head and eyes
def bb_head(P):
    Q=P.copy(); Q[...,1]=np.abs(P[...,1])
    d=ell(P,(0,0,.04),(.285,.270,.260)); d=smin(d,ell(P,(.20,0,-.045),(.175,.165,.115)),.09); d=smin(d,ell(Q,(.33,.055,.005),(.045,.035,.028)),.03)
    d=smax(d,-ell(Q,(.232,.138,.075),(.085,.092,.098)),.02); d=smin(d,ell(Q,(.14,.14,.20),(.10,.075,.045)),.05)
    d=smin(d,seg(P,(-.02,0,-.15),(-.04,0,-.34),.16,.19),.08)
    return smax(d,-.33-P[...,2],.02)
def bb_colors(v,n):
    base=A(.80,.40,.13); cream=A(.93,.78,.50); spot=A(.55,.20,.07)
    x,y,z=v.T; c=np.tile(base,(len(v),1))
    under=Sm((x*.6-z*2.0-.02)/.12)*Sm((.12-z)/.1)
    g=np.sin(x*31+1)*np.sin(y*29)*np.sin(z*27+2); sp=Sm((g-.35)/.12)*(1-under)*Sm((z-.14)/.05)
    c=c*(1-sp[:,None])+spot*sp[:,None]; c=c*(1-under[:,None])+cream*under[:,None]
    return c
# ---- the egg: a shell with a zig-zag crack, cup below and cap above
def egg(nu=96,nv=64,a=.40,c=.52):
    u=np.arange(nu)/nu*2*np.pi; crack=.60+.055*np.abs(((np.arange(nu)*9/nu)%1)-.5)*4-.055      # fraction of height, zig-zag
    def shell(lo,hi):                                                    # lo, hi: arrays over u, as fractions 0 (bottom) .. 1 (top)
        V=[];
        for j in range(nv+1):
            f=lo+(hi-lo)*j/nv; th=np.pi*(1-f)                            # f=0 bottom, f=1 top
            r=a*np.sin(th)*(1-.10*np.cos(th)); z=c*(1-np.cos(np.pi*f))
            V.append(np.stack([r*np.cos(u),r*np.sin(u),z],1))
        V=np.concatenate(V); j,i=np.meshgrid(np.arange(nv),np.arange(nu),indexing='ij'); q=np.stack([j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i],-1).reshape(-1,4)
        return V.astype('f4'),q.astype('i4')
    return shell(np.zeros(nu),crack), shell(crack,np.ones(nu)*.9995)
if __name__=='__main__':
    t0=time.time(); o={}
    v,t=mesh(ln_body,(-3.9,-1.35,-.05),(2.6,1.35,8.6),.045); o.update(lnv=v,lnt=t,lnc=ln_colors(v,outn(v,t)),lnw=ln_weights(v))
    print('long-neck body',len(v),len(t),round(time.time()-t0,1),'s')
    v,t=mesh(ln_head,(-.6,-.45,-.20),(1.15,.45,.45),.012); o.update(lhv=v,lht=t,lhc=ln_colors(v,outn(v,t)))
    v,t=mesh(ln_jaw,(-.05,-.30,-.36),(1.1,.30,-.16),.012); o.update(ljv=v,ljt=t,ljc=ln_colors(v,outn(v,t)))
    lo,hi=A(-.20,-.45,-.05)*1.0,A(1.45,.45,.72)
    v,t=mesh(rp_head,(lo)*A(1,1,1),hi,.010); o.update(rhv=v,rht=t,rhc=rp_colors(v,outn(v,t)))
    v,t=mesh(rp_jaw,(-.12,-.30,-.36),(1.05,.30,-.02),.010); o.update(rjv=v,rjt=t,rjc=rp_colors(v,outn(v,t),True))
    v,t=mesh(bb_head,(-.34,-.34,-.36),(.45,.34,.36),.008); o.update(bhv=v,bht=t,bhc=bb_colors(v,outn(v,t)))
    (cv,cq),(pv,pq)=egg(); o.update(ecv=cv,ecq=cq,epv=pv,epq=pq)
    o={k:(x.astype('f4') if x.dtype.kind=='f' else x.astype('i4')) for k,x in o.items()}
    np.savez(__file__.rsplit('/',1)[0]+'/long.npz',**o)
    print({k:len(x) for k,x in o.items() if k.endswith(('v','t','q'))},round(time.time()-t0,1),'s')
