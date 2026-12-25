"""Three people as small clay figures, no faces drawn. Each faces +x, origin at the feet, metres. -> people.npz (torso, head, hair for each)"""
import numpy as np, time
from hand import seg, smin, mesh
A=lambda *p:np.array(p,float)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r): q=(P-A(*c))/A(*r); return (np.linalg.norm(q,axis=-1)-1)*min(r)
HP=A(.004,0,1.545)                                   # head pivot (top of the neck)
def torso(P,who):
    Q=P.copy(); Q[...,1]=np.abs(P[...,1]); w=dict(peb=1.0,guy=1.04,girl=.93)[who]
    d=smin(ell(P,(0,0,.93),(.135,.175*w,.16)),ell(P,(0,0,1.14),(.115,.150*w,.20)),.08); d=smin(d,ell(P,(.004,0,1.33),(.128,.178*w,.155)),.08)
    d=smin(d,seg(Q,(-.006,.03,1.432),(-.006,.165*w,1.405),.060,.062),.05); d=smin(d,seg(P,(-.012,0,1.40),(.004,0,1.56),.060,.050),.035)
    if who=='guy': c=np.maximum(np.abs(P[...,2]-1.488-.10*P[...,0])-.022,np.abs(np.linalg.norm((P[...,:2]-A(-.004,0))*A(1,1),axis=-1)-.066)-.008); d=smin(d,c,.010)     # shirt collar
    if who=='girl':                                    # hood lying on the back and shoulders
        q=P-A(-.030,0,1.462); r=np.sqrt((np.hypot(q[...,0]*.95,q[...,1])-.092)**2+(q[...,2]*1.05-.18*q[...,0])**2)-.036; d=smin(d,r,.03); d=smin(d,ell(P,(-.115,0,1.395),(.052,.105,.090)),.04)
    if who=='peb': d=d+.0025*np.sin(P[...,2]*70+P[...,1]*25)
    return d
def head(P):
    Q=P.copy(); Q[...,1]=np.abs(P[...,1]); q=P-HP
    d=smin(ell(q,(.010,0,.112),(.098,.079,.110)),ell(q,(.040,0,.050),(.062,.056,.064)),.045); d=smin(d,seg(P,HP-A(0,0,.05),HP+A(.004,0,.05),.050,.050),.02)
    d=smin(d,ell(q,(.108,0,.078),(.024,.015,.024)),.014); Q=Q-HP; d=smin(d,ell(Q,(.006,.079,.080),(.020,.011,.030)),.008); return smin(d,ell(Q,(.088,.030,.108),(.02,.026,.010)),.02)
def hair(P,who):
    q=P-HP; x,y,z=q[...,0],q[...,1],q[...,2]; n=.0030*np.sin(y*130+x*40)+.0022*np.sin(z*95+y*160+1)+.0016*np.sin(x*210+z*70)
    d=ell(q,(.000,0,.122),(.106,.089,.112))-n; ln=dict(peb=.050,guy=.040,girl=.075)[who]; cut=np.where(x>.055,.150-z,np.where(x>.004,.105-z,ln-z)); d=smax(d,cut,.012)
    if who=='peb':                                     # topknot: a tied bundle that fans out
        d=smin(d,seg(q,(-.030,0,.215),(-.046,0,.262),.030,.024),.014); t=np.clip((z-.262)/.085,0,1); r=np.hypot(x+.046+.10*(z-.262),y); d=smin(d,np.maximum(r-(.022+.020*np.sin(np.pi*np.minimum(t*.75,1)))+.004*np.sin(np.arctan2(y,x+.046)*7),np.abs(z-.305)-.045),.012)
    if who=='girl': d=smin(d,ell(q,(-.085,0,.205),(.050,.052,.047))-n*.8,.010)
    if who=='guy': d=smin(d,ell(q,(.050,.015,.205),(.055,.060,.022))-n,.02)
    return d
if __name__=='__main__':
    t0=time.time(); o={}
    for w in('peb','guy','girl'):
        for k,f,lo,hi,h in(('t',lambda P:torso(P,w),(-.20,-.26,.74),(.20,.26,1.60),.006),('s',head,(-.12,-.12,1.46),(.16,.12,1.80),.0034),('h',lambda P:hair(P,w),(-.17,-.12,1.54),(.14,.12,1.93),.0036)):
            v,t=mesh(f,lo,hi,h); o[w+k+'v']=v.astype('f4'); o[w+k+'t']=t.astype('i4')
    np.savez('people.npz',**o); print({k:len(v) for k,v in o.items() if k.endswith('t')},round(time.time()-t0,1),'s')
