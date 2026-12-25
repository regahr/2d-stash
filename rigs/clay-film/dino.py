"""Own T-rex, HR model. Faces +x, z up, metres, origin on the ground under the hips. python dino.py H -> dino.npz (skin, jaw, colours)"""
import numpy as np, sys, time
from hand import seg, smin, mesh, normals
A=lambda *p:np.array(p,float)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r): q=(P-A(*c))/A(*r); k=np.linalg.norm(q,axis=-1); return (k-1)*min(r)
def scone(P,a,b,ra,rb,p=2.6):                      # squarish cone: ra=(half width, half height) at a, rb at b
    a,b=A(*a),A(*b); ab=b-a; L=np.linalg.norm(ab); ax=ab/L; up=A(0,0,1)-ax*ax[2]; up/=np.linalg.norm(up); sd=np.cross(up,ax); q=P-a; t=np.clip((q@ax)/L,0,1); u=np.abs(q@sd); v=np.abs(q@up); e=q@ax-t*L
    ry=ra[0]+(rb[0]-ra[0])*t; rz=ra[1]+(rb[1]-ra[1])*t; m=np.minimum(ry,rz); rr=((u/ry)**p+(v/rz)**p+np.abs(e/m)**p)**(1/p); return (rr-1)*m
J=dict(hip=(0,0,1.45),belly=(.10,0,1.95),chest=(.16,0,2.66),neck=(.12,0,3.26),nape=(.06,0,3.70),head=(.10,0,3.98))
HO=A(*J['head']); EYE=A(.515,.268,.375)            # head joint; eye centre (left one, mirror y)
S=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def lipz(x): return -.080-.030*S((x-.45)/.75)+.055*np.exp(-((x-.20)/.13)**2)      # underside of the upper lip, corner turned up
def head(P):
    q=P-HO; Q=q.copy(); Q[...,1]=np.abs(q[...,1])
    d=ell(q,(.22,0,.25),(.47,.40,.38)); d=smin(d,scone(q,(.42,0,.155),(1.20,0,.075),(.335,.300),(.240,.205),3.0),.12)
    d=smin(d,ell(Q,(1.20,.105,.235),(.095,.070,.060)),.05); d=smin(d,ell(Q,(.15,.285,-.02),(.25,.135,.25)),.10); d=smin(d,ell(Q,(.42,.245,.47),(.23,.14,.11)),.08)
    d=smax(d,-ell(Q,EYE+A(.02,.050,0),(.160,.140,.150)),.03); d=smax(d,-ell(Q,(1.295,.112,.245),(.036,.028,.024)),.012)
    return smax(d,np.where(q[...,0]>.14,lipz(q[...,0])-q[...,2],-1.),.030)
def jaw(P):
    q=P-HO; d=scone(q,(.10,0,-.215),(1.09,0,-.205),(.300,.170),(.195,.115),2.8); d=smin(d,ell(q,(1.06,0,-.255),(.14,.15,.10)),.06); return smax(d,q[...,2]-(lipz(q[...,0])-.012),.018)
def body(P):
    Q=P.copy(); Q[...,1]=np.abs(P[...,1])
    d=ell(P,(.00,0,1.52),(.74,.68,.66)); d=smin(d,ell(P,(.13,0,2.06),(.74,.68,.72)),.22); d=smin(d,ell(P,(.17,0,2.74),(.56,.56,.52)),.24)
    d=smin(d,seg(P,J['chest'],J['neck'],.50,.435),.16); d=smin(d,seg(P,J['neck'],J['nape'],.430,.385),.12); d=smin(d,seg(P,J['nape'],(.20,0,4.05),.385,.34),.12)
    for a,b,r0,r1 in (((-.30,0,1.45),(-1.05,0,1.20),.48,.35),((-1.05,0,1.20),(-1.75,0,1.35),.35,.22),((-1.75,0,1.35),(-2.25,0,1.90),.22,.12),((-2.25,0,1.90),(-2.42,0,2.55),.12,.035)): d=smin(d,seg(P,a,b,r0,r1),.10)
    d=smin(d,seg(Q,(.48,.42,2.92),(.68,.52,2.74),.120,.088),.09); d=smin(d,seg(Q,(.68,.52,2.74),(.91,.44,2.82),.086,.064),.03); d=smin(d,ell(Q,(.935,.435,2.825),(.074,.062,.052)),.03)
    for dy,dz in((.040,.012),(-.034,.004)): d=smin(d,seg(Q,(.96,.435+dy,2.83+dz),(1.085,.432+dy*1.4,2.815+dz),.036,.025),.018)
    return d
SKIN,DARK,CREAM,MOUTH=A(.60,.205,.095),A(.20,.055,.060),A(.80,.60,.38),A(.16,.030,.035)
def paint(v,isjaw=False,nr=None):                          # cream front, plum bands on the back
    x,y,z=v.T; q=v-HO; axis=np.interp(z,[1.4,1.95,2.66,3.26,3.70,4.0],[0,.10,.16,.12,.06,.10]); ang=np.degrees(np.arctan2(np.abs(y),x-axis)); hd=z>3.86; c=np.tile(SKIN,(len(v),1))
    n=.5+.5*np.sin(x*9+z*13)+.4*np.sin(y*17+z*7); front=S((62+6*n-ang)/16)*(~hd|((q[:,0]<.45)&(q[:,2]<-.05))); 
    if isjaw: front=np.ones(len(v))
    lip=S((lipz(q[:,0])+.045-q[:,2])/.05)*hd*(q[:,0]>.2)*0
    s=np.where(x<-.35,-x*1.0+1.6,z); band=S((np.sin(s*2*np.pi/.36)-.15-.9*S((118-ang)/50))/.25)*(1-front)*(~(hd&(q[:,0]>.30)))
    c=c*(1-band[:,None])+DARK*band[:,None]; c=c*(1-front[:,None])+CREAM*front[:,None]
    inside=S((np.abs(lipz(q[:,0])-(.012 if isjaw else 0)-q[:,2])*-1+.034)/.016)*(q[:,0]>.18)*S(((nr[:,2] if isjaw else -nr[:,2])-.45)/.3)*(np.abs(y)<np.interp(q[:,0],[.2,1.2],[.29,.20]))*(z>3.6)   # inside of the mouth is dark
    return c*(1-inside[:,None])+MOUTH*inside[:,None]
# ---- bones: name, joint, end, parent. Every joint in rest pose; weights are written next to the mesh
BONES=[('hip',(0,0,1.20),(0,0,1.75),None),('belly',(.05,0,1.75),(.13,0,2.36),'hip'),('chest',(.13,0,2.36),(.12,0,3.16),'belly'),('neck',(.12,0,3.16),(.08,0,3.84),'chest'),('head',(.08,0,3.84),(1.30,0,4.05),'neck'),
 ('uaL',(.48,.42,2.92),(.68,.52,2.74),'chest'),('faL',(.68,.52,2.74),(.93,.44,2.825),'uaL'),('haL',(.93,.44,2.825),(1.085,.43,2.81),'faL'),('uaR',(.48,-.42,2.92),(.68,-.52,2.74),'chest'),('faR',(.68,-.52,2.74),(.93,-.44,2.825),'uaR'),('haR',(.93,-.44,2.825),(1.085,-.43,2.81),'faR'),
 ('t1',(-.35,0,1.45),(-1.05,0,1.20),'hip'),('t2',(-1.05,0,1.20),(-1.75,0,1.35),'t1'),('t3',(-1.75,0,1.35),(-2.25,0,1.90),'t2'),('t4',(-2.25,0,1.90),(-2.42,0,2.55),'t3')]
def skinw(v):
    x,y,z=v.T; n=len(v); W=np.zeros((n,len(BONES))); I={b[0]:i for i,b in enumerate(BONES)}
    c1,c2,c3=S((z-1.45)/.62),S((z-2.06)/.62),S((z-2.90)/.55); hw=S((z-3.62+.50*np.clip(x-.10,0,.6))/.36); W[:,I['hip']]=1-c1; W[:,I['belly']]=c1*(1-c2); W[:,I['chest']]=c1*c2*(1-c3); W[:,I['neck']]=c1*c2*c3*(1-hw); W[:,I['head']]=c1*c2*c3*hw
    for s,k in((1,'L'),(-1,'R')):
        q=v*A(1,s,1); sh,el,wr=A(.48,.42,2.92),A(.68,.52,2.74),A(.93,.44,2.825); u=(el-sh)/np.linalg.norm(el-sh); f=(wr-el)/np.linalg.norm(wr-el); far=np.minimum.reduce([seg(q,el,wr,.086,.064),seg(q,wr,A(1.085,.491,2.827),.075,.040),seg(q,wr,A(1.085,.384,2.819),.075,.040)]); d=np.minimum(seg(q,sh,el,.120,.088),far)
        a=S(((q-sh)@u+.03)/.16)*S((.07-d)/.05)*(q[:,1]>.2); a=np.where(((q-el)@f>.03)&(far<.07),1.,a); e=S(((q-el)@f+.045)/.09); h_=S(((q-wr)@f+.03)/.06)
        W*=(1-a)[:,None]; W[:,I['ua'+k]]+=a*(1-e); W[:,I['fa'+k]]+=a*e*(1-h_); W[:,I['ha'+k]]+=a*e*h_
    tl=S((-.30-x)/.30)*(z<2.7); W*=(1-tl)[:,None]; js=[A(*b[1]) for b in BONES[-4:]]; r=np.ones(n)
    for i,k in enumerate(('t1','t2','t3','t4')):
        if i<3: a_,b_=A(*BONES[-4+i][1]),A(*BONES[-4+i][2]); u=(b_-a_)/np.linalg.norm(b_-a_); g=S(((v-b_)@u+.16)/.32)
        else: g=0*r
        W[:,I[k]]+=tl*r*(1-g); r=r*g
    return W/W.sum(1,keepdims=True)
def outn(v,t): n=normals(v,t); return n*np.sign((n*(v-v.mean(0))).sum(1).mean())
if __name__=='__main__':
    h=float(sys.argv[1]) if len(sys.argv)>1 else .02; t0=time.time()
    v,t=mesh(lambda P:smin(body(P),head(P),.09),(-2.65,-.85,.75),(1.55,.85,4.80),h); jv,jt=mesh(jaw,(-.15,-.45,3.45),(1.40,.45,4.05),h*.8)
    W=skinw(v); ed=np.unique(np.sort(np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]],1),axis=0); dg=np.bincount(ed.ravel(),minlength=len(v))[:,None]   # soften the weights along the skin, a few passes
    for _ in range(14): B=np.zeros_like(W); np.add.at(B,ed[:,0],W[ed[:,1]]); np.add.at(B,ed[:,1],W[ed[:,0]]); W=.45*W+.55*B/dg
    np.savez('dino.npz',w=(W/W.sum(1,keepdims=True)).astype('f4'),v=v.astype('f4'),t=t.astype('i4'),c=paint(v,False,outn(v,t)).astype('f4'),jv=jv.astype('f4'),jt=jt.astype('i4'),jc=paint(jv,True,outn(jv,jt)).astype('f4')); print('body',len(v),len(t),'jaw',len(jt),round(time.time()-t0,1),'s')
