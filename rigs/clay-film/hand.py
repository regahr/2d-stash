"""Hands, version 2: bones -> blended round cones -> anatomy (knuckles, tendons, folds, veins, flat wrist) -> skin mesh.
mesh() only works near the surface, so it is quick. Every joint set is wrist, elbow, thumb + 4 fingers (4 points each)."""
import numpy as np
from skimage.measure import marching_cubes
FS=('index','middle','ring','pinky')
un=lambda v:v/np.linalg.norm(v)
def seg(P,a,b,r0,r1):
    a,b=np.asarray(a,float),np.asarray(b,float); ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(r0+(r1-r0)*t)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def pose(side):                                                      # gripping the phone, in camera space
    v=0 if side=='R' else 1; dz=-.012*v; j=lambda *p:np.array(p)
    J=dict(wrist=j(.094,.318,-.108),elbow=j(.185,.215,-.33),
     thumb=[(.0800,.326,-.088),(.0685,.3080,-.056),(.0530,.3020,-.0300),(.0345+.002*v,.3066,-.0125-.004*v)],
     index=[(.0800,.343,-.004),(.0640,.3530,.030+.003*v),(.0430,.3440,.0412+.004*v),(.0245,.3345,.0440+.004*v)],
     middle=[(.0835,.347,-.0235),(.0660,.3580,.0075),(.0410,.3480,.0165),(.0185,.3350,.0180)],
     ring=[(.0830,.346,-.0430),(.0660,.3565,-.0155),(.0430,.3465,-.0085-.002*v),(.0230,.3345,-.0078-.002*v)],
     pinky=[(.0800,.341,-.0610),(.0660,.3490,-.0395),(.0490,.3415,-.0335),(.0340,.3340,-.0325)])
    J={k:(np.array(p)+[0,0,dz]) for k,p in J.items()}; J['tback']=np.array([.25,-1.,.30]); return J
RAD=dict(thumb=(.0138,.0112,.0104,.0086),index=(.0104,.0092,.0079,.0066),middle=(.0106,.0094,.0081,.0067),ring=(.0101,.0088,.0076,.0063),pinky=(.0090,.0078,.0067,.0055))
def frame(J):
    W=J['wrist']; back=un(np.cross(J['pinky'][0]-W,J['index'][0]-W)); ax=un(W-J['elbow']); lat=un(np.cross(back,ax)); return back,ax,lat   # lat points to the thumb side
def fback(J,f):                                                      # back direction of each finger bone
    q=J[f]; back,_,lat=frame(J); o=back if f!='thumb' else un(J['tback']) if 'tback' in J else un(back*.75+lat*.65); r=[]
    for i in range(3): a=un(q[i+1]-q[i]); r.append(un(o-a*(o@a)) if np.linalg.norm(o-a*(o@a))>.15 else r[-1]); o=r[-1]
    return r
def field(P,J):
    W,E=J['wrist'],J['elbow']; back,ax,lat=frame(J)
    d=smin(seg(P,E+lat*.014,W+lat*.0105,.0300,.0182),seg(P,E-lat*.014,W-lat*.0110,.0300,.0176),.016)          # two forearm bones: a flat wrist, not a tube
    d=smin(d,np.linalg.norm(P-(W-ax*.012-lat*.0190+back*.0085),axis=-1)-.0092,.010)                          # the small round bone on the little finger side
    for i,f in enumerate(FS): d=smin(d,seg(P,W*.80+J[f][0]*.20,J[f][0]-back*.0015,.0140,RAD[f][0]+.0010),.0105)
    d=smin(d,seg(P,W+lat*.006,J['thumb'][0],.0185,.0155),.018); d=smin(d,seg(P,J['thumb'][0],J['thumb'][1]-un(J['thumb'][1]-J['thumb'][0])*.01,.0162,.0125),.012)   # ball of the thumb
    d=smin(d,seg(P,J['thumb'][0],J['index'][0],.0095,.0080),.014); d=smin(d,seg(P,J['pinky'][0]-back*.004,W-lat*.008-back*.002,.0110,.0165),.012)
    for f in FS:                                                     # knuckle heads, and the cords that run back to the wrist
        k=J[f][0]+back*(RAD[f][0]*.50); d=smin(d,np.linalg.norm(P-k,axis=-1)-RAD[f][0]*.74,.0055)
        a=J[f][0]*.90+W*.10+back*(RAD[f][0]*.78); b=J[f][0]*.38+W*.62+back*.0122; d=smin(d,seg(P,a,b,.0024,.0016),.0052)
    for f,R in RAD.items():
        q=J[f]; g=None; B=fback(J,f)
        for i in range(3):
            c=seg(P,q[i],q[i+1],R[i],R[i+1]); 
            if i<2: m=(q[i]+q[i+1])/2-B[i]*R[i]*.22; c=smin(c,np.linalg.norm(P-m,axis=-1)-R[i]*.93,.004)       # flesh between joints on the palm side
            g=c if g is None else smin(g,c,.0022)
        for i in (1,2): g=smin(g,np.linalg.norm(P-q[i]-B[i-1]*R[i]*.12,axis=-1)-R[i]*(1.02 if f=='thumb' else 1.045),.003)
        g=smin(g,np.linalg.norm(P-(q[2]*.25+q[3]*.75)+B[2]*R[3]*.28,axis=-1)-R[3]*.98,.003)                    # finger pad
        d=smin(d,g,.0050 if f!='thumb' else .008)
    return d
def nail(P,q,R,out):
    ax=un(q[3]-q[2]); L=np.linalg.norm(q[3]-q[2]); out=un(out-ax*(out@ax)); w=np.cross(ax,out); r=P-q[3]; u=r@ax; s=r@w; n=r@out
    half=R[3]*.78; ulo,uhi=-L*.36,R[3]*.86; prof=R[3]*1.045*np.sqrt(np.clip(1-(s/(R[3]*1.10))**2,0,1))-np.clip(u/R[3],0,1)**2*R[3]*.42
    e=np.sqrt(np.clip(np.abs(s)/half,0,9)**4+np.clip(np.abs((u-(ulo+uhi)/2)/((uhi-ulo)/2)),0,9)**3)-1; return np.maximum(np.abs(n-prof)-.00034,e*half*.6)
def mesh(f,lo,hi,h):                                                 # coarse look first, then fine points only near the skin
    lo=np.asarray(lo,float); C=5; H_=h*C; nb=[int(np.ceil((b-a)/H_)) for a,b in zip(lo,hi)]; cg=np.stack(np.meshgrid(*[lo[i]+(np.arange(nb[i])+.5)*H_ for i in range(3)],indexing='ij'),-1)
    cd=f(cg.reshape(-1,3)).reshape(nb); V=np.repeat(np.repeat(np.repeat(cd,C,0),C,1),C,2).astype(np.float32); near=np.argwhere(np.abs(cd)<H_*1.35)
    o=np.stack(np.meshgrid(*[np.arange(C)]*3,indexing='ij'),-1).reshape(-1,3)
    for k in range(0,len(near),6000): ix=(near[k:k+6000,None,:]*C+o[None]).reshape(-1,3); V[ix[:,0],ix[:,1],ix[:,2]]=f(lo+(ix+.5)*h)
    v,t,_,_=marching_cubes(V,0,spacing=(h,)*3); return v+lo+.5*h,t[:,::-1]
def normals(v,t): n=np.zeros_like(v); c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); [np.add.at(n,t[:,i],c) for i in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def detail(v,t,J,seed=1):                                            # folds, veins, small unevenness: moves the skin a little and returns warm (blood) and fold (darker lines)
    n=normals(v,t); s=np.sign((n*(v-v.mean(0))).sum(1).mean()); n=n*s; back,ax,lat=frame(J); W=J['wrist']; h=np.zeros(len(v)); fold=np.zeros(len(v)); warm=np.zeros(len(v)); r=np.random.default_rng(seed)
    for f,R in RAD.items():
        q=J[f]; B=fback(J,f)
        for i in (1,2):
            a=un(un(q[i]-q[i-1])+un(q[i+1]-q[i])); p=v-q[i]; u=p@a; rr=np.linalg.norm(p-u[:,None]*a,axis=1); near=np.exp(-(np.maximum(rr-R[i]*1.05,0)/.0025)**2); up=n@un(B[i-1]+B[i]); lt=p@np.cross(a,B[i-1])
            top=np.clip(up*1.6,0,1); bot=np.clip(-up*1.6,0,1); amp=(1 if i==1 else .6)*(1.15 if f=='thumb' else 1)
            for k,o in enumerate((-.0030,-.0012,.0004,.0021,.0036) if i==1 else (-.0014,.0002,.0016)):
                o=o+.0006*np.sin(lt/R[i]*2.2+k*1.7+r.uniform(0,6)); g=np.exp(-((u-o)/.00055)**2)*near*top*amp*r.uniform(.6,1); h-=.00026*g; fold+=.75*g
            for o in ((-.0009,.0011) if i==1 else (.0002,)): g=np.exp(-((u-o)/.00050)**2)*near*bot; h-=.00034*g; fold+=.9*g
        for i,(rad,a_) in enumerate(((.0125,.55),(.0100,.80),(.0088,.60),(.0110,.95))): warm=np.maximum(warm,a_*np.exp(-(np.linalg.norm(v-q[i],axis=1)/rad)**4))
    up=np.clip((n@back)*1.4,0,1); M=[J[f][0] for f in FS]                                                   # veins on the back of the hand
    for a,b,c in ((M[0]*.45+M[1]*.55,M[1]*.55+W*.45+lat*.004,W+lat*.006),(M[2]*.5+M[3]*.5,M[2]*.5+W*.5-lat*.004,W-lat*.001),(M[2]*.5+M[1]*.5,M[2]*.5+W*.5-lat*.004,W-lat*.001)):
        P_=np.array([(1-s_)**2*a+2*s_*(1-s_)*b+s_**2*c for s_ in np.linspace(.12,1.0,110)]); x=v-W; pr=lambda z:np.stack([z@lat,z@ax],-1); D=np.min(np.linalg.norm(pr(x)[:,None]-pr(P_-W)[None],axis=2),1); g=np.exp(-(D/.0016)**2)*up; h+=.00040*g; fold-=.10*g
    for o in (-.004,.0,.0035): g=np.exp(-((((v-W)@ax)-o-.0010*np.sin((v-W)@lat*160+o*900))/.0006)**2)*np.clip(-(n@back)*1.5,0,1); h-=.00018*g; fold+=.4*g   # lines under the wrist
    for k in range(9): w=r.normal(size=3)*r.uniform(60,190); h+=.00007*np.sin(v@w+r.uniform(0,6))
    return v+n*h[:,None],warm,np.clip(fold,-.2,1.2)
def make(J,lo,hi,h=.0008,hn=.00028,seed=1):
    v,t=mesh(lambda P:field(P,J),lo,hi,h); v,warm,fold=detail(v,t,J,seed); nv,nt,k=[],[],0
    for f in RAD: q=J[f]; B=fback(J,f)[2]; a,b=mesh(lambda P:nail(P,q,RAD[f],B),q[2:4].min(0)-.013,q[2:4].max(0)+.013,hn); nv.append(a); nt.append(b+k); k+=len(a)
    return dict(v=v.astype('f4'),t=t.astype('i4'),w=warm.astype('f4'),c=fold.astype('f4'),nv=np.concatenate(nv).astype('f4'),nt=np.concatenate(nt).astype('i4'))
def build(side):
    r=make(pose(side),(.005,.17,-.36),(.24,.385,.066),.0007,seed=3 if side=='R' else 4)
    if side=='L':
        for k in('v','nv'): r[k]=r[k]*np.array([-1,1,1],'f4')
        for k in('t','nt'): r[k]=r[k][:,::-1]
    return {a+side:b for a,b in r.items()}
if __name__=='__main__':
    import time; t0=time.time(); from multiprocessing import Pool
    out={}
    with Pool(2) as p:
        for o in p.map(build,'RL'): out.update(o)
    np.savez('hands.npz',**out); print({k:v.shape for k,v in out.items()},round(time.time()-t0,1),'s')
