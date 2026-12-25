"""Checks without drawing: is each thing the joke needs visible and on screen, does anything pass through anything,
do hands reach what they hold, does anything jump.   blender -b --factory-startup --python-exit-code 1 -P checks.py -- [STEP] [report.txt]"""
import sys,os,time,math
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
STEP=int(A[0]) if A else 3; OUT=os.path.abspath(A[1]) if len(A)>1 else None
D0=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(D0+'/scene.py').read().replace('__file__',repr(D0+'/scene.py')),'scene','exec'))
from bpy_extras.object_utils import world_to_camera_view as W2C
settings('WB',270,480,1)
def kids(o):
    out=[o] if o.type in('MESH','FONT','CURVE') else []
    for c in o.children: out+=kids(c)
    return out
def pts(objs,n=160):                                                      # world points spread over some objects
    P=[]
    for o in objs:
        if o.type=='CURVE': P+=[o.matrix_world@v.co.to_3d() for s in o.data.splines for v in list(s.points)[::12]]; continue
        e=o.evaluated_get(dg); me=e.to_mesh(); k=max(1,len(me.vertices)//max(8,n//max(1,len(objs))))
        P+=[e.matrix_world@me.vertices[i].co for i in range(0,len(me.vertices),k)]; e.to_mesh_clear()
    return P
BOX=(65,270,1015,1152)                                                    # safe box of a tall phone video for faces and words
def seen(objs):                                                           # share of points on screen & unhidden, and inside the safe box
    names={o.name for o in objs}; P=pts(objs); cam=sc.camera.matrix_world.translation; vis=safe=0; xs=[];ys=[]
    for p in P:
        v=W2C(sc,sc.camera,p); x,y=v.x*1080,(1-v.y)*1920
        if v.z<=0 or not(0<=x<=1080 and 0<=y<=1920): continue
        d=p-cam; hit=sc.ray_cast(dg,cam,d.normalized(),distance=d.length+.05)
        if not hit[0] or hit[4].name in names or (hit[1]-p).length<.06:
            vis+=1; xs.append(x); ys.append(y)
            if 40<=x<=1040 and 250<=y<=1500: safe+=1
    n=max(1,len(P)); bb=(min(xs),min(ys),max(xs),max(ys)) if xs else None
    return vis/n,safe/n,bb
WHAT=dict(flag=[flg],handset=kids(HS),cv=kids(CV),lump=[LUMP.children[0]] if LUMP.children else [LUMP],egg=kids(EG),baby=kids(BB),
          card=kids(CARD),appphone=kids(PHN),rexface=[o for k,o in r.items() if isinstance(k,tuple) and k[0]=='gaze' for o in kids(o)],
          neckhead=kids(LH),raptor=kids(RH),meteor=kids(MET))
# (name, from, to, at least this share visible, what the viewer must see)
NEED=[('rexface',0.0,1.4,.30,'the first picture: his face'),('meteor',0.0,1.0,.60,'the meteor is there from the start'),
 ('handset',3.05,3.65,.60,'the handset flies'),('flag',3.1,3.4,.45,'the flag jumps'),('rexface',5.2,6.9,.35,'his HR face'),('flag',6.9,7.4,.35,'flag droops'),
 ('cv',8.6,9.3,.45,'he holds the CV up'),('neckhead',10.2,12.2,.45,'long-neck face'),('cv',10.6,11.3,.30,'CV in its mouth'),('lump',12.72,12.98,.40,'the CV goes down the neck'),
 ('egg',15.75,16.45,.40,'egg wobbles'),('baby',16.9,18.2,.35,'the hatchling'),('card',17.8,18.9,.45,'5+ years card'),
 ('raptor',17.8,18.9,.40,'the HR raptor'),('egg',19.05,19.45,.35,'egg shut again'),('handset',23.8,29.3,.35,'handset at his mouth'),
 ('appphone',24.85,25.35,.40,'his phone rings beside him'),('appphone',25.75,26.7,.25,'phone at his ear'),('appphone',28.5,29.3,.25,'phone at his ear again'),('rexface',25.7,27.0,.35,'Unfortunately face'),('rexface',27.6,29.6,.30,'pleading'),
 ('flag',29.6,29.85,.40,'flag up as they leave'),('meteor',27.0,30.6,.30,'the meteor arrives')]
def bvh(objs):
    V=[];F=[]
    for o in objs:
        e=o.evaluated_get(dg); me=e.to_mesh(); b=len(V); M=e.matrix_world; V+=[M@v.co for v in me.vertices]; F+=[[b+i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V,F) if F else None
DESKPARTS=[o for o in DK.children if o.type=='MESH' and not o.name.startswith('cv')]
REXSKIN=[r['skin']]; JAWSKIN=[r['skinj']]
CARTHARD=[o for o in BOB.children if o.type=='MESH']
PAIRS=[('handset','desk',kids(HS),DESKPARTS,0,31),('handset','rex head',kids(HS),JAWSKIN,22,31),('cart','desk',CARTHARD,DESKPARTS,22,31),
       ('long-neck head','people',kids(LH),[c for c in H1.children]+[c for c in H2.children]+[c for c in H3.children],9,14),
       ('flag','heads',[flg],[c for c in H1.children]+[c for c in H2.children]+[c for c in H3.children],0,31),
       ('T-rex','desk',REXSKIN,[DESKPARTS[0]],0,31),('egg lid','hatchling',kids(CAP),kids(BB),16.6,19)]
def pts_all(objs):                                                       # face centres, in the same order bvh() numbers them
    C=[]
    for o in objs:
        e=o.evaluated_get(dg); me=e.to_mesh(); M=e.matrix_world; C+=[M@p.center for p in me.polygons]; e.to_mesh_clear()
    return C
def gap(a,b):                                                             # nearest distance from points on a to the surface of b
    t_=bvh(b); return min(t_.find_nearest(p)[3] for p in pts(a,160))
def hand_of(who,s): return [q for (w,k,s2),(o,_) in HSH.items() if w==who and s2==s for q in o.children if q.type=='MESH' and not q.hide_viewport]+[o for o in AR[who][s][1].children if o.type=='MESH']   # the hold shown now, and the forearm
t0=time.time(); low={}; over={}; jumps={}; prev={}; far={}; texts=[]
for f in range(0,TL.N,STEP):
    ft=f/30; apply(ft); t=TL.old(ft); VL.update(); dg=bpy.context.evaluated_depsgraph_get()
    for name,a,b,need,why in NEED:
        if a<=t<=b:
            v,s,bb=seen(WHAT[name]); key=(name,why,need); old=low.get(key,(9,9,0)); low[key]=(min(old[0],v),min(old[1],s),old[2]+1) if old[2] else (v,s,1)
    if f%(STEP*2)==0:
        for na,nb,oa,ob,a,b in PAIRS:
            if a<=t<=b:
                x,y=bvh(oa),bvh(ob); hits=x.overlap(y) if x and y else []
                if hits:                                                    # and how much of the crossing the camera can see
                    C_=pts_all(oa); cam=CAMO.matrix_world.translation.copy(); names={o.name for o in oa+ob}; seenk=0
                    for i_ in sorted({i for i,_ in hits})[::max(1,len(hits)//40)]:
                        d_=C_[i_]-cam; h_=sc.ray_cast(dg,cam,d_.normalized(),distance=d_.length+.02)
                        if h_[0] and h_[4].name in names and (h_[1]-C_[i_]).length<.08: seenk+=1
                    k=(na,nb); c=over.get(k,(0,0,0,0)); over[k]=(c[0]+1,max(c[1],len(hits)),max(c[2],seenk),c[3] or round(t,2))
    if 9.5<=t<=10.5: far.setdefault('applicant hands - CV',[]).append(gap(hand_of('app',1)+hand_of('app',-1),kids(CV)))
    if 23.1<=t<=29.35: far.setdefault('applicant hand - handset',[]).append(gap(hand_of('app',1),kids(HS)))
    for (w_,s_),g_ in GAP.items(): far.setdefault(f'arm too short: {w_} {s_:+d}',[]).append(g_); g_>.03 and print('@@ short',w_,s_,round(ft,2),round(t,2),round(g_,3))
    if 24.9<=t<=29.4: far.setdefault('applicant hand - his phone',[]).append(gap(hand_of('app',-1),kids(PHN)))
    for n_,o in (('rex head',r['H']),('long-neck head',LH),('applicant head',H2),('flag top',FL),('handset',HS),('hatchling',BB),('card',CARD),('meteor',MET),('binoculars',BN),('camera',CAMO)):
        p=o.matrix_world.translation if n_!='camera' else CAMO.location
        if n_!='camera':
            v=W2C(sc,sc.camera,p); q=(v.x*1080,(1-v.y)*1920)
            if n_ in prev and v.z>0 and -200<q[0]<1280 and -200<q[1]<2120:
                d=math.dist(q,prev[n_])/STEP
                if d>jumps.get(n_,(0,0))[0]: jumps[n_]=(round(d,1),round(t,2))
            prev[n_]=q
    if f%90==0: print('@@ check',f,f'{time.time()-t0:.0f}s',flush=True)
L=['VISIBILITY (lowest share of the thing that the camera can see in that window; need = what it must be)']
for (name,why,need),(v,s,n) in low.items(): L.append(f"  {'ok  ' if v>=need else 'LOW '} {name:9} need {need:.2f} got {v:.2f} (above the app buttons {s:.2f}) {why}")
L+=['','PASSING THROUGH (moments, most face pairs, most crossings in plain view out of about 40, first time)']+[f'  {a} / {b}: {v}' for (a,b),v in over.items()] or ['  none']
L+=['','GAPS between a hand and what it holds, metres (middle / largest)']+[f'  {k}: {sorted(v)[len(v)//2]:.3f} / {max(v):.3f}' for k,v in far.items()]
L+=['','FASTEST screen move between pictures, pixels of 1080x1920 (time)']+[f'  {k:16} {v}' for k,v in jumps.items()]
print('\n'.join(L));
if OUT: open(OUT,'w').write('\n'.join(L)+'\n')
print('@@ done',round(time.time()-t0,1),'s')
