"""Real five-finger hands for the three visitors, one mesh per grip -> hands.npz.  python hands_clay.py
Right hand, in the frame of the thing it holds, metres. Bar grips: bar along y, palm on the -x side, fingers go up (+z) and over, thumb side +y.
'phone' uses the phone's own frame: screen -x, height z; fingers wrap the +y edge, thumb lies on the -y edge. Left hand = mirrored in y."""
import numpy as np, time
from multiprocessing import Pool
from hand import field, mesh, nail, RAD, fback, FS
S=1.14                                                   # a little bigger than life, reads better on a phone
LEN=dict(index=(.044,.026,.021),middle=(.048,.030,.022),ring=(.045,.028,.021),pinky=(.035,.021,.018)); Y=dict(index=.031,middle=.010,ring=-.011,pinky=-.031)
def bar(R):
    R=R/S; J={}; pt=lambda r,ph,y:np.array([-r*np.cos(ph),y,r*np.sin(ph)])
    for f in FS:
        rc=max(R+RAD[f][1]*.98,.0205); ph=np.radians(18 if R>.03 else 8); q=[pt(R+.0125,ph,Y[f])]
        for i,L in enumerate(LEN[f]): ph+=2*np.arcsin(min(.92,L/(2*rc))); q.append(pt(rc,ph,Y[f]*(1-.04*i)))
        J[f]=q
    z0=J['middle'][0][2]; J['wrist']=np.array([-(R+.030),-.004,z0-.088]); J['elbow']=J['wrist']+[-.012,0,-.034]
    rt=max(R+.0105,.021); d=np.radians
    J['thumb']=[np.array([-(R+.020),.026,z0-.064]),pt(rt+.004,d(-52),.047),pt(rt,d(-88),.060),pt(rt,d(-118),.068)]; J['tback']=np.array([-.3,.3,-1.]); return J
def phone():
    a=lambda *p:np.array(p)/S
    return dict(wrist=a(.050,-.034,-.128),elbow=a(.062,-.042,-.165),thumb=[a(.038,-.044,-.094),a(.027,-.063,-.058),a(.013,-.068,-.022),a(.004,-.068,.010)],
     index=[a(.031,-.012,-.004),a(.028,.032,.026),a(.021,.060,.038),a(.002,.0665,.043)],middle=[a(.032,.002,-.022),a(.029,.044,.000),a(.019,.0655,.008),a(-.001,.0675,.011)],
     ring=[a(.031,.012,-.043),a(.028,.048,-.026),a(.017,.066,-.021),a(-.001,.067,-.019)],pinky=[a(.028,.016,-.064),a(.024,.046,-.053),a(.014,.062,-.050),a(.001,.065,-.049)],tback=np.array([.6,-1.,0.]))
def paper():                                             # holding a sheet by its side edge: sheet in the plane x=0, edge at y=0, sheet towards +y. Thumb on our side, fingers behind
    a=lambda *p:np.array(p)/S; J={}
    for i,(f,l) in enumerate(zip(FS,(.95,1.0,.93,.78))): z=.026-.0205*i; J[f]=[a(.017,-.032-.003*(i==3),z),a(.029,.010*l,z+.008),a(.024,.036*l,z+.010),a(.0115,.054*l,z+.010)]
    J.update(wrist=a(.004,-.082,-.072),elbow=a(.002,-.100,-.104),thumb=[a(-.008,-.066,-.036),a(-.026,-.036,-.008),a(-.023,-.004,.016),a(-.0135,.022,.030)],tback=np.array([-1.,-.3,.2])); return J
SETS=dict(handset=bar(.047),pole=bar(.016),rail=bar(.040),bino=bar(.041),knob=bar(.056),phone=phone(),paper=paper())
def one(k):
    J={a:(np.array(b) if a in('wrist','elbow','tback') else [np.array(x) for x in b]) for a,b in SETS[k].items()}; A=np.array([J['wrist'],J['elbow']]+[p for f in RAD for p in J[f]])
    v,t=mesh(lambda P:field(P,J),A.min(0)-.036,A.max(0)+.036,.0014); nv,nt,n=[],[],0
    for f in RAD: q=J[f]; a,b=mesh(lambda P:nail(P,q,RAD[f],fback(J,f)[2]),q[2:4] and np.min(q[2:4],0)-.013,np.max(q[2:4],0)+.013,.0006); nv.append(a); nt.append(b+n); n+=len(a)
    return k,(v*S).astype('f4'),t.astype('i4'),(np.concatenate(nv)*S).astype('f4'),np.concatenate(nt).astype('i4'),(J['wrist']*S).astype('f4')
if __name__=='__main__':
    t0=time.time(); o={}
    with Pool(4) as p:
        for k,v,t,nv,nt,w in p.map(one,SETS): o.update({k+'_v':v,k+'_t':t,k+'_nv':nv,k+'_nt':nt,k+'_w':w}); print(k,len(t),'wrist',w.round(3))
    np.savez_compressed('hands.npz',**o); print(round(time.time()-t0,1),'s')
