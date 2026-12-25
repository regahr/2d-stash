"""The long park. exec'd inside Blender by render.py / film.py:  W,H,SPP,ENGINE set first.
Everything that moves is set by apply(t) from timeline.py."""
import bpy,sys,os,math,time,numpy as np
from mathutils import Vector,Matrix,Quaternion,Euler
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import timeline as TL
T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
exec(open(D+'/rig.py').read())
g=np.random.default_rng(4)
MOV=[]                                                                   # every object apply() moves, for baking keys
def mv(o): MOV.append(o); return o
SHOWN={}
def tree(o):
    out=[o]
    for c in o.children: out+=tree(c)
    return out
def show(o,on):                                                          # assign only on change: each switch makes Blender rebuild its links
    L=SHOWN.get(o.name)
    if L is None: L=SHOWN[o.name]=tree(o)                              # once: .children scans every object in the scene
    for q in L:
        if q.hide_viewport==on: q.hide_render=not on; q.hide_viewport=not on
def empty(n,par=None,loc=(0,0,0),rot=(0,0,0),move=False):
    o=link(bpy.data.objects.new(n,None)); o.parent=par; o.location=loc; o.rotation_euler=rot
    return mv(o) if move else o
def box(c,s,m,bev=.0,par=None,n='box',rot=(0,0,0)):
    x,y,z=[q/2 for q in s]; v=[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=add(raw(n,v,f),m,n,par,False); o.location=c; o.rotation_euler=rot
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; o.data.shade_smooth()
    return o
def text(s,size,m,par,loc,rot,n='txt',bold=.0):
    t=bpy.data.curves.new(n,'FONT'); t.body=s; t.size=size; t.align_x='CENTER'; t.align_y='CENTER'; t.extrude=.002; t.space_line=.95; t.materials.append(m)
    t.offset=bold; o=link(bpy.data.objects.new(n,t)); o.parent=par; o.location=loc; o.rotation_euler=rot; return o
def col(m,c):                                                            # same colour for the quick viewport-style drawing
    m.diffuse_color=(*[min(1,x) for x in c],1); return m
def mt(n,c,r=.7,**k): return col(mat(n,c,r,**k),c)
def cl(m,amp=.006,scale=9): return clay(m,amp,scale)
def emit(n,c,s):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s
    o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); return col(m,c)
# colour D: the first dino film's air
HAZE=(.56,.53,.33)
def haze(m,near=15.,far=50.,top=.88):                                     # things far from the camera fade into the air: works for any camera position
    t=m.node_tree; N=t.nodes; L=t.links.new; out=next(n for n in N if n.type=='OUTPUT_MATERIAL'); src=out.inputs[0].links[0].from_socket
    cd=N.new('ShaderNodeCameraData'); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=near; mr.inputs[2].default_value=far; mr.inputs[4].default_value=top
    e=N.new('ShaderNodeEmission'); e.name='hazecol'; e.inputs[0].default_value=(*HAZE,1); e.inputs[1].default_value=1.0; mx=N.new('ShaderNodeMixShader')
    L(cd.outputs['View Distance'],mr.inputs[0]); L(mr.outputs[0],mx.inputs[0]); L(src,mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0]); HAZED.append(m); return m
HAZED=[]
ink=mt('ink',(.012,.013,.016),.6); white=mt('white',(.86,.84,.78),.10); pap=mt('paper',(.80,.78,.72),.8); st=mt('strap',(.018,.030,.075),.7)

# ================================================================ station 1: the HR T-rex, desk, phone
r=make_dino(D); E=r['E']; E.location=(.80,.30,0); E.rotation_euler=(0,0,math.radians(212))
smilekeys(r); RIG=r['rig']; col(r['skin'].data.materials[0],(.55,.19,.085))
for k in r:
    if isinstance(k,tuple): mv(r[k]) if k[0] in ('lid','gaze','brow') else None
mv(r['jaw']); mv(r['teeth']); mv(r['tongue'])
for k_,o_ in list(r.items()):
    if isinstance(k_,tuple) and k_[0]=='brow': mv(o_) if o_ not in MOV else None
DK=empty('DESK',E); wd=cl(mt('desk',(.235,.105,.050),.55),.004,5); wd2=cl(mt('desk2',(.17,.072,.036),.6),.004,5)
box((1.80,0,2.25),(1.72,2.75,.10),wd,.02,DK); box((2.52,0,1.10),(.07,2.55,2.2),wd2,.01,DK); [box((1.75,y,1.10),(1.5,.08,2.2),wd2,.01,DK) for y in(-1.25,1.25)]
[box((1.55+g.normal(0,.012),-.86+g.normal(0,.012),2.31+i*.016),(.42,.32,.012),pap,0,DK,'cv',(0,0,g.normal(0,.10))) for i in range(26)]
# the phone: base on the desk (slides), handset free in the world (flies, lies, is lifted), coiled cord between them
PH=empty('PHONE',move=True); tl=mt('phone',(.012,.300,.360),.22)
v=np.array([(-.24,-.30,0),(.24,-.30,0),(.24,.30,0),(-.24,.30,0),(-.17,-.24,.21),(.10,-.24,.11),(.10,.24,.11),(-.17,.24,.21)]); b_=add(raw('base',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),tl,'base',PH,False); q=b_.modifiers.new('b','BEVEL'); q.width=.045; q.segments=5; b_.data.shade_smooth()
dl=empty('dial',PH,(-.015,0,.182),(0,math.radians(20.5),0)); capsule((0,0,0),(0,0,.012),.150,.150,mt('dial',(.80,.78,.70),.3),dl,'d',40,2).scale=(1,1,.10); [sph(.020,(.105*math.cos(a),.105*math.sin(a),.018),ink,dl,16,8) for a in np.linspace(.4,5.6,10)]
HS=empty('HANDSET',move=True); HS.rotation_mode='XYZ'; capsule((0,-.24,.03),(0,.24,.03),.047,.047,tl,HS); [capsule((0,s*.27,.028),(.012,s*.27,-.055),.075,.082,tl,HS) for s in(-1,1)]
cu=bpy.data.curves.new('cord','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.011; sp=cu.splines.new('POLY'); CN=200; sp.points.add(CN-1); cu.materials.append(tl); CORD=link(bpy.data.objects.new('cord',cu))
def cord(a,b,sag):                                                       # a curly cord from a to b, hanging by sag
    u=np.linspace(0,1,CN); a=np.array(a); b=np.array(b); p=a[None]*(1-u[:,None])+b[None]*u[:,None]; p[:,2]-=sag*np.sin(np.pi*u)
    d=b-a; d=d/max(1e-6,np.linalg.norm(d)); e1=np.cross(d,(0,0,1.)); e1/=max(1e-6,np.linalg.norm(e1)); e2=np.cross(d,e1); w=u*2*np.pi*18; env=np.clip(np.sin(np.pi*u)*4,0,1)*.030
    p+=(np.cos(w)*env)[:,None]*e1+(np.sin(w)*env)[:,None]*e2; p[:,2]=np.maximum(p[:,2],2.315*(u<.6)+0*u)
    sp.points.foreach_set('co',np.c_[p,np.ones(CN)].astype('f4').ravel()); cu.update_tag()
# the desk in world space, so the phone and handset can be placed in world numbers
def rexw(p):                                                             # a point of the T-rex station, local -> world
    a=math.radians(212); c,s=math.cos(a),math.sin(a); return Vector((.80+c*p[0]-s*p[1],.30+s*p[0]+c*p[1],p[2]))
PH_A=rexw((1.90,.16,2.30)); PH_B=Vector((-1.13,-1.12,2.30)); PH_YAW=math.radians(212+200)
HS_B=Vector((-.34,-1.84,2.45)); MOUTH_AT=Vector((-.36,-2.20,2.86)); TARGET_MOUTH=Vector((-.30,-1.93,3.02))
# lanyard and badge on the chest bone
BZ=2.80; _q=np.load(D+'/dino.npz'); BT=BVHTree.FromPolygons(_q['v'].astype(float).tolist(),_q['t'].tolist())
for s in(-1,1):
    pts=[]
    for i in range(17):
        u=i/16; ang=math.radians(178*(1-u)**1.0*1.0+2); z=3.52-.55*u**1.25; c0=Vector((.12,0,z)); d_=Vector((math.cos(ang),s*math.sin(ang),0)); h_=BT.ray_cast(c0+d_*1.6,-d_)[0]; pts.append(h_+d_*.026)
    pts[-1]=Vector((.755,0,2.985)); [stick(capsule(a,b,.021,.021,st,None,'strap',10,3),RIG,'chest') for a,b in zip(pts,pts[1:])]
BP=link(bpy.data.objects.new('BADGEP',None)); BP.location=(.755,0,2.99); stick(BP,RIG,'chest'); BP.rotation_mode='XYZ'; mv(BP); BD=empty('BADGE',BP,(.075,0,-.19)); capsule((0,0,.0),(.03,0,-.06),.018,.018,mt('clip',(.5,.5,.5),.3,Metallic=1),BP,'clip',10,3); box((0,0,0),(.020,.40,.46),pap,.02,BD); box((.002,0,.165),(.020,.40,.13),st,.01,BD); text('HR',.265,ink,BD,(.013,0,-.065),(math.radians(90),0,math.radians(90)),bold=.006)
def smile_line():
    HO_=Vector((.10,0,3.98)); v=_q['v'].astype(float); q=v-np.array(HO_); w_=np.exp(-(((q[:,0]-.26)/.24)**2+((np.abs(q[:,1])-.33)/.17)**2+((q[:,2]+.055)/.13)**2)); sv=v+np.c_[-.045*w_,np.sign(q[:,1])*.022*w_,.105*w_]
    T_=BVHTree.FromPolygons(sv.tolist(),_q['t'].tolist()); pts=[]; top=104
    for i in range(-32,33):
        a=top*i/32; u=abs(a); z=-.112+.068*min(1,(u/30)**2)+.170*max(0,(u-30)/(top-30))**1.25; c=HO_+Vector((.55,0,z)); d_=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0)); h_,n_=T_.ray_cast(c+d_*1.6,-d_)[:2]
        if h_: pts.append(h_+n_*.006-HO_)
    cu_=bpy.data.curves.new('smileline','CURVE'); cu_.dimensions='3D'; cu_.bevel_depth=0; cu_.use_fill_caps=True; sp_=cu_.splines.new('POLY'); sp_.points.add(len(pts)-1)
    for i,p in enumerate(pts): u=i/(len(pts)-1); sp_.points[i].co=(*p,1); sp_.points[i].radius=max(.35,min(1,6*min(u,1-u)))
    cu_.materials.append(mt('mouthline',(.030,.006,.008),.8)); o=link(bpy.data.objects.new('smileline',cu_)); o.parent=r['H']; r['smileline']=o
smile_line()

# ================================================================ helpers for the new creatures
NPZ=np.load(D+'/long.npz')
def meshv(name,v,t,c,m,par=None,smooth=True):
    me=raw(name,v,t)
    if c is not None: a=me.attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f4').ravel())
    return add(me,m,name,par,smooth)
def skin_mat(n,c,r=.6): m=vcol(n,r); col(m,c); return cl(m)
def make_eyes(par,pos,R,lid_col,iris=(.16,.070,.020),tag='e',pupil=.40,iris_r=.60):
    out={}; bk=mt('pupil'+tag,(.012,.010,.012),.04); ir=mt('iris'+tag,iris,.2); lid=cl(mt('lid'+tag,lid_col,.62))
    for s in(-1,1):
        P=empty(f'EYE{tag}{s}',par,(pos[0],s*pos[1],pos[2])); sph(R,(0,0,0),white,P); G=empty(f'GAZE{tag}{s}',P,move=True); G.rotation_mode='QUATERNION'
        sph(R*iris_r,(R*(1-iris_r*.72),0,0),ir,G,28,14); sph(R*pupil,(R*(1-pupil*.56),0,0),bk,G,28,14); sph(R*.10,(R*.93,-R*.20,R*.24),emit('glint'+tag+str(s),(1,1,1),1.2),G,10,6); out['gaze',s]=G
        for nm,sg in(('up',1),('lo',-1)):
            seg_,ring=40,12; rr=R*1.06; v=[(rr*math.sin(math.pi/2*j/ring)*math.cos(2*math.pi*i/seg_),rr*math.sin(math.pi/2*j/ring)*math.sin(2*math.pi*i/seg_),sg*rr*math.cos(math.pi/2*j/ring)) for j in range(ring+1) for i in range(seg_)]; f=[(j*seg_+i,(j+1)*seg_+i,(j+1)*seg_+(i+1)%seg_,j*seg_+(i+1)%seg_) for j in range(ring) for i in range(seg_)]
            L=add(raw('lid',v,f),lid,'lid',P); L.rotation_mode='XYZ'; so=L.modifiers.new('t','SOLIDIFY'); so.thickness=R*.07; out['lid',nm,s]=L; mv(L)
    return out
def look_at(eyes,target,up,lo=0.,yr=(-.55,.55),pr=(-.35,.40),cross=.06):
    for s in(-1,1):
        G=eyes['gaze',s]; P=G.parent; d=P.matrix_world.inverted()@Vector(target); a=max(yr[0],min(yr[1],math.atan2(d.y,d.x)-s*cross)); b=max(pr[0],min(pr[1],math.atan2(d.z,math.hypot(d.x,d.y)))); G.rotation_quaternion=Euler((0,-b,a)).to_quaternion()
        u=max(0,min(1,up)); eyes['lid','up',s].rotation_euler=(0,math.radians(-52+u*98),s*.30); eyes['lid','lo',s].rotation_euler=(0,math.radians(50-lo*62),s*.30)

# ================================================================ station 2: the long-neck (also the far dinosaur of the first shot)
LNROOT=empty('LN',loc=(-3.35,16.0,0),rot=(0,0,math.radians(-40)))           # faces front right, toward the cart's stop
skl=skin_mat('lnskin',(.165,.33,.20))
lnb=meshv('lnbody',NPZ['lnv'],NPZ['lnt'],NPZ['lnc'],skl,LNROOT)
NK=[Vector(p) for p in ((.85,0,2.55),(1.42,0,3.62),(1.74,0,4.72),(1.92,0,5.82),(2.02,0,6.86),(2.10,0,7.86),(2.16,0,8.20))]
ar=bpy.data.armatures.new('lnrig'); LR=link(bpy.data.objects.new('LNRIG',ar)); LR.parent=LNROOT; bpy.context.view_layer.objects.active=LR; bpy.ops.object.mode_set(mode='EDIT')
b=ar.edit_bones.new('root'); b.head=(0,0,1.0); b.tail=(0,0,2.0)
for i,(a_,c_) in enumerate(zip(NK,NK[1:])): e=ar.edit_bones.new(f'n{i}'); e.head=a_; e.tail=c_
bpy.ops.object.mode_set(mode='OBJECT')
weights(lnb,NPZ['lnw'],['root']+[f'n{i}' for i in range(6)],LR)
NLEN=[(c_-a_).length for a_,c_ in zip(NK,NK[1:])]; NTOT=sum(NLEN)
REST={f'n{i}':LR.data.bones[f'n{i}'].matrix_local.copy() for i in range(6)}
LH=empty('LNHEAD',move=True); LH.rotation_mode='QUATERNION'
meshv('lnhead',NPZ['lhv'],NPZ['lht'],NPZ['lhc'],skl,LH); LJ=empty('LNJAW',LH,(.10,0,-.18),move=True); LJ.rotation_mode='XYZ'; o_=meshv('lnjaw',NPZ['ljv']-np.array((.10,0,-.18),'f4'),NPZ['ljt'],NPZ['ljc'],skl,LJ)
box((.50,0,.075),(.66,.30,.02),mt('lnmouth',(.20,.04,.05),.7),0,LJ)
LEY=make_eyes(LH,(.36,.335,.135),.098,(.135,.275,.165),iris=(.10,.055,.015),tag='ln')
LBR=[]
for s in(-1,1): B=empty('LNBROW',LH,(.34,s*.33,.26),move=True); capsule((-.09,s*.02,0),(.13,-s*.02,-.015),.045,.035,cl(mt('lnbrow',(.06,.15,.095),.62)),B); LBR.append(B)
cur_=bpy.data.curves.new('lnsmile','CURVE'); cur_.dimensions='3D'; cur_.bevel_depth=.013; cur_.materials.append(mt('lnline',(.02,.04,.03),.8))
for s in(-1,1):
    sp_=cur_.splines.new('POLY'); pts=[(.98,s*.05,-.16),(.86,s*.17,-.165),(.66,s*.235,-.165),(.44,s*.29,-.155),(.30,s*.345,-.10)]; sp_.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp_.points[i].co=(*p,1)
o_=link(bpy.data.objects.new('lnsmileo',cur_)); o_.parent=LH
LUMP=empty('LUMP',move=True); LUMP.rotation_mode='QUATERNION'; lm=cl(mt('lump',(.23,.42,.26),.6)); box((0,0,0),(1.02,1.02,.98),lm,.17,LUMP,'lump')
text('CV',.60,mt('lumptxt',(.045,.13,.07),.7),LUMP,(0,0,.495),(0,0,math.radians(0)),bold=.012); LUMP.children[1].data.extrude=.02
LBG=empty('LNBADGE',move=True); box((0,0,-.27),(.040,.40,.46),pap,.02,LBG); box((.004,0,-.08),(.040,.40,.12),st,.01,LBG); text('HR',.27,ink,LBG,(.027,0,-.35),(math.radians(90),0,math.radians(90)),bold=.006)
for s in(-1,1): capsule((-.20,s*.22,.22),(.0,s*.10,-.04),.022,.022,st,LBG,'lnstrap',8,3)
def bez(p0,p1,p2,p3,u): v=1-u; return p0*v*v*v+p1*3*v*v*u+p2*3*v*u*u+p3*u*u*u
def neck_curve(head_local,head_dir,n=60):                                 # from the base, a smooth neck of fixed length, ending along head_dir
    p0=NK[0]; p3=Vector(head_local); lo,hi=.05,6.0
    for _ in range(18):
        k=(lo+hi)/2; p1=p0+Vector((.55,0,.84)).normalized()*k; p2=p3-Vector(head_dir).normalized()*k*.75+Vector((0,0,k*.20))
        pts=[bez(p0,p1,p2,p3,i/n) for i in range(n+1)]; L=sum((b_-a_).length for a_,b_ in zip(pts,pts[1:]))
        if L<NTOT: lo=k
        else: hi=k
    return pts
def along(pts,cum,s):                                                     # point at length s on the sampled curve
    lo,hi=0,len(cum)-1
    while lo<hi:
        m=(lo+hi)//2
        if cum[m]<s: lo=m+1
        else: hi=m
    i=max(1,lo); a_,b_=pts[i-1],pts[i]; f=(s-cum[i-1])/max(1e-9,cum[i]-cum[i-1]); return a_.lerp(b_,max(0,min(1,f)))
def pose_neck(head_world,head_dir_world):
    Mi=LNROOT.matrix_world.inverted(); hl=Mi@Vector(head_world); hd=Mi.to_3x3()@Vector(head_dir_world)
    pts=neck_curve(hl,hd); cum=[0.]
    for a_,b_ in zip(pts,pts[1:]): cum.append(cum[-1]+(b_-a_).length)
    k=cum[-1]/NTOT; s=0.; J=[pts[0]]
    for L_ in NLEN: s+=L_*k; J.append(along(pts,cum,s))
    for i in range(6):
        a_,b_=J[i],J[i+1]; rest=REST[f'n{i}']; rd=(NK[i+1]-NK[i]).normalized(); nd=(b_-a_); L_=nd.length; q=rd.rotation_difference(nd.normalized())
        M=Matrix.Translation(a_)@(q.to_matrix()@rest.to_3x3()).to_4x4()@Matrix.Diagonal((1,L_/NLEN[i],1,1))
        pb=LR.pose.bones[f'n{i}']; pb.rotation_mode='QUATERNION'; pb.matrix_basis=rest.inverted()@M
    return pts,cum,J
# ---- the CV (his paper), and the applicant's own phone
CV=empty('CVP',move=True); CV.rotation_mode='XYZ'; box((0,0,0),(.34,.012,.44),pap,.006,CV); text('CV',.175,ink,CV,(0,-.012,.11),(math.radians(90),0,0),bold=.005)
for i in range(4): box((-.01*(i%2),-.009,-.04-i*.045),(.24-.03*(i%3),.004,.012),mt('cvline',(.25,.27,.30),.8),0,CV)
text('CV',.175,ink,CV,(0,.012,.11),(math.radians(90),0,math.radians(180)),bold=.005)

# ================================================================ station 3: the hatchery
BEFORE3=set(o.name for o in bpy.data.objects)
NEST=Vector((6.20,22.95,0)); NZ=2.34
tr_=cl(mt('stump',(.13,.085,.050),.9),.03,3); capsule((NEST.x,NEST.y,-.1),(NEST.x,NEST.y,NZ-.20),.66,.56,tr_,None,'stump',28,4); box((NEST.x,NEST.y,NZ-.08),(1.30,1.20,.14),tr_,.06)
tw=cl(mt('twig',(.30,.19,.08),.85),.004,20)
for i in range(150):
    a_=g.uniform(0,6.283); rr=.56+g.normal(0,.05); c_=NEST+Vector((rr*math.cos(a_),rr*math.sin(a_),NZ+g.uniform(-.02,.11))); t_=Vector((-math.sin(a_),math.cos(a_),g.uniform(-.25,.25)))
    capsule(c_-t_*.20,c_+t_*.20,.022,.012,tw,None,'twig',6,2)
sh_=mt('shell',(.86,.80,.66),.45); shi=mt('shellin',(.55,.42,.30),.7); spots=mt('shellspot',(.40,.55,.42),.5)
EG=empty('EGG',loc=(NEST.x,NEST.y,NZ+.02),move=True); EG.rotation_mode='XYZ'
def shell(v,q,m,par):
    o=meshv('shell',v,q,None,m,par); so=o.modifiers.new('t','SOLIDIFY'); so.thickness=.022; so.offset=1; return o
shell(NPZ['ecv'],NPZ['ecq'],sh_,EG); CAP=empty('CAP',EG,move=True); CAP.rotation_mode='XYZ'; shell(NPZ['epv'],NPZ['epq'],sh_,CAP)
for u_,f_,rr in ((-1.9,.30,.075),(-1.2,.44,.050),(-2.5,.20,.055),(-1.55,.80,.065),(-.6,.33,.05),(-2.9,.40,.045),(-1.0,.74,.042)):
    z_=.52*(1-math.cos(math.pi*f_)); th=math.pi*(1-f_); R_=.40*math.sin(th)*(1-.10*math.cos(th))
    o=sph(1,(R_*math.cos(u_)*1.035,R_*math.sin(u_)*1.035,z_),spots,EG if f_<.6 else CAP,16,8); o.scale=(rr*.3,rr,rr); o.rotation_euler=(0,0,u_)
BB=empty('BABY',move=True); BB.rotation_mode='XYZ'; skb=skin_mat('babyskin',(.80,.40,.13))
meshv('bbhead',NPZ['bhv'],NPZ['bht'],NPZ['bhc'],skb,BB)
BEY=make_eyes(BB,(.232,.138,.075),.088,(.72,.34,.11),iris=(.05,.14,.16),tag='bb',pupil=.50,iris_r=.74)
BJ=empty('BBJAW',BB,(.02,0,-.10),move=True); BJ.rotation_mode='XYZ'; capsule((.04,0,-.035),(.24,0,-.045),.075,.052,cl(mt('bbjaw',(.90,.72,.46),.6)),BJ,'bj',20,6)
BBR=[]
for s in(-1,1): B=empty('BBBROW',BB,(.22,s*.14,.190),move=True); capsule((-.03,s*.012,0),(.05,-s*.012,0),.016,.012,mt('bbrow',(.45,.15,.05),.7),B); BBR.append(B)
for s in(-1,1): sph(.012,(.362,s*.040,.028),ink,BB,8,6)
HND=[]
for s in(-1,1):
    hh=empty('BBHAND',move=True); hm=cl(mt('bbhand',(.80,.40,.13),.6)); sph(.060,(0,0,0),hm,hh,16,8)
    for k_ in(-1,0,1): capsule((0,0,0),(k_*.035,-.075,-.02),.022,.012,hm,hh,'f',8,3)
    HND.append(hh)
# ---- the HR raptor behind a log
RP=empty('RAPTOR',loc=(6.05,24.15,0),move=True); RP.rotation_mode='XYZ'; skr=skin_mat('rpskin',(.03,.26,.285))
rpm=cl(mt('rpbody',(.030,.260,.285),.6)); rpc=cl(mt('rpbelly',(.78,.72,.52),.6))
capsule((0,0,1.50),(.10,-.02,2.55),.38,.27,rpm,RP,'torso',24,6); capsule((.10,-.02,2.55),(.23,-.11,3.24),.25,.17,rpm,RP,'rneck',24,6); capsule((.16,-.20,1.9),(.24,-.26,2.7),.20,.12,rpc,RP,'belly',18,6)
RBG=empty('RPBADGE',RP,(.395,.115,2.80)); box((0,0,0),(.022,.25,.29),pap,.014,RBG); box((.002,0,.10),(.022,.25,.085),st,.008,RBG); text('HR',.165,ink,RBG,(.014,0,-.04),(math.radians(90),0,math.radians(90)),bold=.004)
for a_,b_2 in (((.385,.115,2.93),(.33,.10,3.12)),((.385,.10,2.93),(.37,-.09,3.12))): capsule(a_,b_2,.012,.012,st,RP,'rstrap',8,3)
RH=empty('RPHEAD',RP,(.27,-.14,3.22),move=True); RH.rotation_mode='XYZ'
meshv('rphead',NPZ['rhv'],NPZ['rht'],NPZ['rhc'],skr,RH); RJ=empty('RPJAW',RH,(.08,0,-.06),move=True); RJ.rotation_mode='XYZ'; meshv('rpjaw',NPZ['rjv']-np.array((.08,0,-.06),'f4'),NPZ['rjt'],NPZ['rjc'],skr,RJ)
REY=make_eyes(RH,(.405,.150,.208),.088,(.015,.150,.180),iris=(.55,.30,.02),tag='rp',pupil=.26)
for s in(-1,1):
    for i in range(7):
        u=i/6; x=.42+.50*u; y=(.182-.045*u)-.018; capsule((x,s*y,-.052-.012*u),(x+.004,s*y,-.100-.012*u),.015,.004,mt('rpt',(.86,.80,.66),.35),RH,'tooth',8,3)
cr=cl(mt('crest',(.85,.33,.04),.55))
for i,(x,z,L_) in enumerate(((.30,.28,.26),(.18,.29,.34),(.05,.27,.38),(-.07,.22,.34),(-.16,.14,.26))):
    capsule((x,0,z-.04),(x-L_*.72,0,z+L_*.62),.042,.006,cr,RH,'crest',10,4)
for s in(-1,1): capsule((.26,s*.19,.29),(.55,s*.12,.25),.040,.026,cl(mt('rpbrow',(.012,.095,.130),.6)),RH,'rbr',10,4)
ARMS=empty('RPARMS',RP,(.34,-.36,2.62),move=True); ARMS.rotation_mode='XYZ'
CARD=empty('CARD',ARMS,(.40,-.16,.05),move=True); CARD.rotation_mode='XYZ'
box((0,0,0),(1.10,.035,.56),pap,.02,CARD); box((0,-.004,0),(1.02,.035,.48),mt('cardin',(.93,.91,.84),.8),.015,CARD)
text('5+ YEARS',.180,ink,CARD,(0,-.026,.095),(math.radians(90),0,0),bold=.004); text('EXPERIENCE',.140,ink,CARD,(0,-.026,-.115),(math.radians(90),0,0),bold=.003)
for s in(-1,1):
    capsule((-.36,.22,-.18),(.10+s*.0,.02,-.22+0),.075,.050,rpm,ARMS,'rarm',12,4) if s<0 else capsule((-.20,.02,-.12),(.38,-.12,-.20),.070,.048,rpm,ARMS,'rarm2',12,4)
    for k_ in(-1,0,1): capsule((.40+s*.46+k_*.05,-.215,-.26),(.40+s*.46+k_*.05,-.235,-.17),.020,.008,cr,ARMS,'claw',8,3)
lg=cl(mt('log',(.115,.075,.048),.85),.012,6); capsule((4.6,23.75,1.75),(7.6,23.65,1.95),.34,.28,lg,None,'lognear',24,6); capsule((5.0,23.75,-.1),(5.0,23.75,1.7),.26,.22,lg)

ST3=empty('STATION3'); skip_={BB.name,*[h.name for h in HND]}
for o in list(bpy.data.objects):
    if o.name not in BEFORE3 and o.parent is None and o!=ST3 and o.name not in skip_: o.parent=ST3
# ================================================================ the tour cart and the three in it
CART=empty('CART',move=True); CART.rotation_mode='XYZ'; BOB=empty('CARTBODY',CART,move=True)
w1=cl(mt('cartwood',(.20,.095,.040),.6),.004,7); w2=cl(mt('cartwood2',(.36,.20,.085),.55),.004,7); iron=mt('iron',(.05,.05,.055),.35,Metallic=.8); brass=mt('brass',(.55,.36,.10),.3,Metallic=1)
box((0,.0,1.05),(1.90,1.50,.12),w1,.02,BOB); box((0,.0,.80),(1.60,1.40,.34),iron,.03,BOB)
for i in range(4): box((0,.56,1.24+i*.205),(1.86,.07,.185),w2 if i%2==0 else w1,.018,BOB)
for s in(-1,1):
    for i in range(3): box((s*.94,-.10,1.22+i*.17),(.07,1.30,.15),w1 if i%2==0 else w2,.014,BOB)
    capsule((s*.93,.55,1.05),(s*.93,.55,2.16),.050,.048,w1,BOB); sph(.066,(s*.93,.55,2.21),brass,BOB,20,10)
capsule((-.93,.55,2.14),(.93,.55,2.14),.044,.044,w2,BOB,'rail',20,4)
WHEELS=[]
for s in(-1,1):
    for yy in(-.50,.50):
        W_=empty('WHEEL',CART,(s*.99,yy,.40),move=True); W_.rotation_mode='XYZ'; capsule((-.05,0,0),(.05,0,0),.40,.40,iron,W_,'tyre',28,3).scale=(.22,1,1); capsule((-.075,0,0),(.075,0,0),.30,.30,w1,W_,'wheeldisc',28,2).scale=(.5,1,1); sph(.09,(s*.11,0,0),brass,W_,16,8)
        for k_ in range(5): a_=k_*2*math.pi/5; capsule((s*.10,0,0),(s*.10,.33*math.cos(a_),.33*math.sin(a_)),.025,.022,w2,W_,'spoke',8,3)
        WHEELS.append(W_)
LEVER=empty('LEVER',BOB,(-.80,.42,1.15),move=True); LEVER.rotation_mode='XYZ'; capsule((0,0,0),(0,0,.96),.022,.022,iron,LEVER); sph(.062,(0,0,1.00),mt('knob',(.60,.07,.03),.35),LEVER,16,8)
LANT=empty('LANTERN',BOB,(.93,.66,2.02),move=True); LANT.rotation_mode='XYZ'; box((0,0,-.10),(.13,.13,.17),brass,.02,LANT); sph(.050,(0,0,-.10),emit('lamp',(1,.66,.25),5.0),LANT,12,8); capsule((0,0,.02),(0,-.06,.10),.010,.010,iron,LANT)
# people (seed shapes), brighter clothes, packs, two posable arms each
pq=np.load(D+'/people.npz'); SK=dict(peb=(.40,.185,.100),guy=(.62,.37,.23),girl=(.55,.30,.18)); HRC=dict(peb=(.030,.016,.010),guy=(.012,.013,.016),girl=(.050,.022,.012))
CLO=dict(peb=(.72,.17,.085),guy=(.22,.52,.80),girl=(.86,.47,.045)); PACK=dict(peb=(.10,.30,.27),guy=(.82,.77,.64),girl=(.10,.17,.35))
FLOOR=1.12; RAILY=.55
def person(w,yaw=90):
    R=empty('P'+w,BOB,move=True); R.rotation_mode='XYZ'; m={k:cl(mt(k+w,c[w],r_),.0022,30) for k,c,r_ in(('sk',SK,.55),('cl',CLO,.85),('hr',HRC,.6))}; add(raw('t',pq[w+'tv'],pq[w+'tt']),m['cl'],'torso',R)
    HD=empty('HD'+w,R,(.004,0,1.545),move=True)
    for k,mm in(('s',m['sk']),('h',m['hr'])): add(raw(k,pq[w+k+'v']-np.array([.004,0,1.545],'f4'),pq[w+k+'t']),mm,k,HD)
    pk=cl(mt('pack'+w,PACK[w],.7),.004,20); box((-.185,0,1.235),(.135,.265,.30),pk,.055,R,'pack'); box((-.262,0,1.175),(.04,.18,.13),pk,.018,R,'pocket')
    for s in(-1,1): capsule((-.14,s*.095,1.38),(-.055,s*.115,1.475),.022,.022,pk,R); capsule((-.055,s*.115,1.475),(.085,s*.11,1.37),.022,.022,pk,R)
    tr_=cl(mt('legs'+w,(.075,.065,.060),.8),.002,30); capsule((0,0,.84),(0,0,.76),.098,.096,tr_,R,'hips',24,6); [capsule((0,s*.078,.76),(.01,s*.09,.05),.074,.058,tr_,R,'leg',16,4) for s in(-1,1)]
    return R,HD,m
def limb(R,sh_,m,L1=.285,L2=.265,rr=(.058,.048,.036),short=False):
    S_=empty('sh',R,sh_,move=True); S_.rotation_mode='QUATERNION'; capsule((0,0,0),(L1,0,0),rr[0],rr[1],m['cl'],S_,'ua'); E_=empty('el',S_,(L1,0,0),move=True); E_.rotation_mode='QUATERNION'
    capsule((0,0,0),(L2*(.10 if short else .84),0,0),rr[1],rr[1]*.86,m['cl'],E_,'fs'); capsule((L2*(.02 if short else .80),0,0),(L2,0,0),rr[2],rr[2]*.9,m['sk'],E_,'wr'); return S_,E_,L1,L2
def reach(lb,wrist,hint):
    S_,E_,L1,L2=lb; a=Vector(S_.location); w_=Vector(wrist); d_=w_-a; D_=min(d_.length,(L1+L2)*.999); u=d_.normalized(); h_=Vector(hint); h_=(h_-u*h_.dot(u)).normalized(); x_=(L1*L1-L2*L2+D_*D_)/(2*D_); y_=math.sqrt(max(0,L1*L1-x_*x_)); el=a+u*x_+h_*y_; q1=(el-a).to_track_quat('X','Z'); S_.rotation_quaternion=q1; E_.rotation_quaternion=q1.inverted()@(a+u*D_-el).to_track_quat('X','Z')
AT=dict(binocs=(-.53,.02),app=(-.10,.0),flag=(.29,.0))
P1,H1,m1=person('girl'); P2,H2,m2=person('guy'); P3,H3,m3=person('peb')
PPL=dict(binocs=(P1,H1,m1),app=(P2,H2,m2),flag=(P3,H3,m3))
AR={k:{s:limb(PPL[k][0],(0,s*.19,1.405),PPL[k][2],short=(k=='flag')) for s in(1,-1)} for k in PPL}
BN=empty('BINO',P1,move=True); [capsule((-.02,s*.042,0),(.15,s*.042,.0),.032,.042,ink,BN,'bino') for s in(-1,1)]; capsule((.05,-.03,.01),(.05,.03,.01),.018,.018,ink,BN)
# real hands (hands_clay.py): one mesh per hold, sitting in the frame of the thing held; the arm then reaches for that hand's wrist
HQ=np.load(D+'/hands.npz'); HSH={}
def hold(who,s,kind):                                                    # s=-1 right, 1 left (mirrored in y; the phone's left/right is only used right)
    P=PPL[who]; o=empty('H'+who+kind+str(s),P[0],move=True); o.rotation_mode='QUATERNION'; k=(who,kind,s); nm=mt('nail'+who,tuple(min(1,c*1.35+.04) for c in SK[dict(binocs='girl',app='guy',flag='peb')[who]]),.45)
    for a,m in(('',P[2]['sk']),('n',nm)):
        v=HQ[kind+'_'+a+'v'].copy(); t=HQ[kind+'_'+a+'t']
        if s>0: v[:,1]*=-1; t=t[:,::-1]
        add(raw('hand',v,t),m,'hand',o)
    w=HQ[kind+'_w'].copy(); w[1]*=-s; HSH[k]=(o,Vector([float(x) for x in w])); return o
HOLDS=dict(binocs=[(-1,'rail'),(1,'knob'),(-1,'bino'),(1,'bino')],app=[(-1,'rail'),(1,'rail'),(-1,'paper'),(1,'paper'),(1,'handset'),(-1,'phone')],flag=[(-1,'pole'),(1,'rail')])
for w_,L_ in HOLDS.items():
    for s_,k_ in L_: hold(w_,s_,k_)
def frame3(x,z):                                                         # rotation whose x (palm looks this way) is exact and z (fingers) as close as it can be
    x=Vector(x).normalized(); z=Vector(z); z=(z-x*z.dot(x)).normalized(); return Matrix((x,z.cross(x),z)).transposed().to_quaternion()
def grab(who,s,kind,loc,rot,hint):                                      # place the hand on the thing, then bring the arm to it. All in the person's own space
    for (w,k,s2),(o,_) in HSH.items():
        if w==who and s2==s: show(o,k==kind)
    o,w=HSH[who,kind,s]; o.location=loc; o.rotation_quaternion=rot; wr=Vector(loc)+rot@w; reach(AR[who][s],wr,hint); a=Vector((0,s*.19,1.405)); GAP[who,s]=max(0,(wr-a).length-(AR[who][s][2]+AR[who][s][3]))
GAP={}
RAILROT=frame3((.35,0,-1),(1,0,.35))                                     # palm on top of the rail, fingers over the front
PHN=empty('APPPHONE',move=True); PHN.rotation_mode='QUATERNION'; box((0,0,0),(.022,.108,.205),mt('smart',(.010,.010,.012),.2),.016,PHN); box((-.013,0,0),(.002,.090,.178),emit('screen',(.16,.90,.45),2.6),0,PHN); box((.013,0,.05),(.002,.035,.035),brass,0,PHN)
RINGS=empty('RINGS',move=True); RINGS.rotation_mode='QUATERNION'; rg=emit('ringmark',(1,.97,.85),1.6)   # little buzz marks either side, so it reads with the sound off
for s in(-1,1):
    for rr in(.125,.175):
        q_=[Vector((0,s*rr*math.cos(a),.03+rr*math.sin(a))) for a in np.linspace(-.62,.62,8)]
        for a,b in zip(q_,q_[1:]): capsule(a,b,.0085,.0085,rg,RINGS,'ring',8,3)
# the tour flag, on a longer pole so it flies above every head
fp=mt('pole',(.42,.30,.17),.6); FL=empty('FLAG',P3,move=True); FL.rotation_mode='XYZ'; capsule((0,0,-.28),(0,0,1.02),.013,.010,fp,FL,'pole',10,3); sph(.022,(0,0,1.04),brass,FL,10,6)
fm=bpy.data.materials.new('flag'); fm.use_nodes=True; ft=fm.node_tree; fi=ft.nodes.new('ShaderNodeTexImage'); fi.image=bpy.data.images.load(D+'/flag.png'); ft.links.new(fi.outputs[0],ft.nodes['Principled BSDF'].inputs[0]); ft.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9; col(fm,(.03,.035,.04))
NX,NZc=14,8; FW,FH=.40,.28
me=raw('fl',[(0,.012+FW*i/NX,1.00-FH+FH*j/NZc) for j in range(NZc+1) for i in range(NX+1)],[(j*(NX+1)+i,j*(NX+1)+i+1,(j+1)*(NX+1)+i+1,(j+1)*(NX+1)+i) for j in range(NZc) for i in range(NX)]); uv=me.uv_layers.new()
for l in me.loops: p_=me.vertices[l.vertex_index].co; uv.data[l.index].uv=(1-(p_.y-.012)/FW,(p_.z-(1.00-FH))/FH)
flg=add(me,fm,'flag',FL); FV=np.array([tuple(v.co) for v in me.vertices])
dot_=mt('flagmark',(.66,1.0,.05),.6)                                    # keeps the mark's lime readable in quick drawings
# ================================================================ the park
def polyline_dist(P,line):                                                # points (n,2) to the path, whole arrays at once
    a=line[:-1][None]; b=line[1:][None]; p=P[:,None]; ab=b-a; t=np.clip(((p-a)*ab).sum(-1)/np.maximum((ab*ab).sum(-1),1e-9),0,1); return np.linalg.norm(p-a-t[...,None]*ab,axis=-1).min(1)
PL=np.array([TL.path_point(s,False) for s in np.linspace(0,TL.S3,140)]+[(0,TL.path_point(TL.S3,False)[1]+k) for k in range(2,30,3)])
PL=np.r_[np.array([(0,-16.),(0,-10.)]),PL]
gr=mt('ground',(.030,.072,.030),.95); add(raw('gr',[(-60,-20,0),(60,-20,0),(60,90,0),(-60,90,0)],[(0,1,2,3)]),gr,'ground',None,False); haze(gr)
# sandy track
dirt=cl(mt('dirt',(.33,.21,.11),.95),.02,2)
def ribbon(line,w,z,m,name):
    n=np.gradient(line,axis=0); n=np.stack([-n[:,1],n[:,0]],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); L=line+n*w/2; R_=line-n*w/2
    v=np.r_[np.c_[L,np.full(len(L),z)],np.c_[R_,np.full(len(R_),z)]]; k=len(L); f=[(i,i+1,k+i+1,k+i) for i in range(k-1)]; return add(raw(name,v,f),m,name,None,False)
fine=np.array([TL.path_point(s,False) for s in np.linspace(0,TL.S3,400)]); fine=np.r_[np.array([(0,-14.),(0,-9.),(0,-7.)]),fine]
ribbon(fine,1.75,.012,dirt,'track'); haze(dirt)
peb_=[cl(mt(f'pebm{i}',c,.9),.004,30) for i,c in enumerate(((.20,.16,.11),(.42,.33,.22)))]
pm=sph(1,(0,0,-9),peb_[0],None,8,6).data
for i in range(420):
    j=g.integers(3,len(fine)-1); p=fine[j]; side=g.choice((-1,1)); o=link(bpy.data.objects.new('pbl',pm)); o.location=(p[0]+side*g.uniform(.55,1.05),p[1]+g.uniform(-.2,.2),.03); k_=g.uniform(.035,.085); o.scale=(k_,k_*g.uniform(.7,1.3),k_*.6)
def leaf(L,W,n=9,droop=.55,fold=.30):
    V=[];F=[]
    for i in range(n+1):
        u=i/n; w=W*math.sin(math.pi*min(1,u*.96+.04)**.72)*(1-u*.15); x=L*(u-.18*droop*u*u); z=L*droop*(.55*u-1.05*u*u); V+=[(x,-w,z+w*fold),(x,0,z),(x,w,z+w*fold)]
        if i<n: a=3*i; F+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    return V,F
def plant(kind,seed):
    r_=np.random.default_rng(seed); V=[];F=[]
    for k in range(dict(broad=11,fern=13,palm=12)[kind]):
        az=k*2.399+r_.uniform(-.2,.2); el=r_.uniform(.35,1.05); L=r_.uniform(.8,1.15); M=Matrix.Rotation(az,3,'Z')@Matrix.Rotation(-el,3,'Y')
        if kind=='broad': pcs=[leaf(L,.20*L,9,.75)]
        else:
            pcs=[]
            for j in range(3,17):
                u=j/16; p=Vector((L*1.25*(u-.15*u*u),0,L*(.50*u-.85*u*u))); ll=.36*math.sin(math.pi*u**.8)*L+.03; ww=(.030 if kind=='fern' else .022)*(1+.5*(kind=='palm'))
                for s in(-1,1):
                    lv,lf=leaf(ll,ww,4,.35,.15); R_=Matrix.Rotation(s*(1.15-.35*u),3,'Z'); pcs.append(([tuple(p+R_@Vector(q)) for q in lv],lf))
        for lv,lf in pcs: b=len(V); V+=[tuple(M@Vector(q)) for q in lv]; F+=[tuple(b+i for i in f) for f in lf]
    return raw(kind,V,F)
GC=((.022,.085,.045),(.040,.130,.058),(.070,.175,.080),(.13,.24,.12),(.22,.32,.17))
GN=[haze(mt(f'g{i}',c,.55)) for i,c in enumerate(GC)]
PM={}
for k in('broad','fern','palm'):
    for s_ in(1,2):
        base=plant(k,s_); base.shade_smooth()
        for m_ in range(5): me=base.copy(); me.materials.clear(); me.materials.append(GN[m_]); PM[k,s_,m_]=me        # one mesh for each kind and colour, then only linked copies
KINDS={'broad','fern','palm'}; KS=[(k,s_) for k in('broad','fern','palm') for s_ in(1,2)]
def put(k,s_,loc,sz,m_,rz=0):
    o=link(bpy.data.objects.new('pl',PM[k,s_,m_])); o.location=loc; o.scale=(sz,)*3; o.rotation_euler=(0,0,rz); return o
KEEP=np.array([(-.3,-.6,3.1),(-3.2,16.0,2.9),(6.2,22.95,1.6),(6.1,24.2,1.4),(1.05,14.0,.6),(5.1,24.0,.9),(-1.15,3.0,.7)])     # x, y, radius: no plants here
CAMLINE=np.array([TL.camera(t_)['pos'][:2] for t_ in np.linspace(0,TL.LEN,240)])
def free(P,track_gap):                                                    # which points may carry a plant
    ok=(polyline_dist(P,PL)>track_gap)&(polyline_dist(P,CAMLINE)>1.7)
    for x,y,rr in KEEP: ok&=np.linalg.norm(P-(x,y),axis=1)>rr
    return ok
# low plants along both sides of the track (sweep past during the ride), then a thicker wall further out
for n_,x_off,gap,sz,hz in ((900,(1.6,5.0),1.55,(.55,1.15),(0,.25)),(700,(4.2,11.0),3.6,(1.1,2.1),(0,1.1))):
    j=g.integers(0,len(PL),n_); side=g.choice((-1,1),n_); P=PL[j]+np.c_[side*g.uniform(*x_off,n_),g.uniform(-1.2,1.2,n_)]
    for p,ok in zip(P,free(P,gap)):
        if ok: k,s_=KS[g.integers(6)]; d_=min(1,max(0,(p[1]+4)/45)); put(k,s_,(p[0],p[1],g.uniform(*hz)),g.uniform(*sz),int(min(4,d_*3+g.integers(0,2))),g.uniform(0,6.3))
# behind each station a wall of bigger leaves, so the next station is a surprise
def wall(y0,y1,n,spread,zmax):
    P=np.c_[g.uniform(-spread,spread,n),g.uniform(y0,y1,n)]
    for p,ok in zip(P,free(P,1.7)):
        if ok: k,s_=KS[g.integers(6)]; d_=(p[1]-y0)/max(1,y1-y0); put(k,s_,(p[0],p[1],g.uniform(0,zmax*(.3+.7*d_))),g.uniform(1.0,1.9)*(1+.4*d_),min(4,int(1+d_*2.6+p[1]/22)),g.uniform(0,6.3))
wall(3.4,7.0,70,6.5,.9); wall(17.0,20.6,80,6.5,1.0); wall(26,33,150,8,2.6); wall(33,50,170,13,3.6)
for i in range(130):                                                      # tall leaves between the T-rex and the next stop
    x=g.uniform(-4.6,1.75); y=g.uniform(4.3,6.4); z=g.uniform(.3,3.45)
    if free(np.array([[x,y]]),1.45)[0]: k,s_=KS[g.integers(6)]; put(k,s_,(x,y,z),g.uniform(1.0,1.55),min(3,1+int(g.integers(0,3))),g.uniform(0,6.3))
# no leaf may cover the lens on the way: drop plants that reach up to the camera's line
_pl=[o for o in bpy.data.objects if o.name.startswith('pl') and o.data and o.data.name.split('.')[0] in KINDS]; _d=polyline_dist(np.array([o.location[:2] for o in _pl]),CAMLINE)
for o,d_ in zip(_pl,_d):
    if d_<o.scale[0]*1.35+.55 and o.location[2]+o.scale[0]*1.0>2.7: bpy.data.objects.remove(o)
# near fronds that frame station 1
for x,y,z,sz,m_ in((-1.9,.8,2.2,1.5,1),(5.8,3.2,3.4,1.1,1),(-1.25,-6.6,1.55,.75,0),(1.55,-6.9,1.45,.70,0),(-1.6,-4.0,4.9,1.1,0),(2.0,-4.4,5.3,1.1,0)): put('fern' if sz<1.35 else 'broad',1,(x,y,z),sz,m_,g.uniform(0,6))
tr=[haze(cl(mt(f'tr{i}',c,.9),.02,3)) for i,c in enumerate(((.050,.034,.022),(.085,.075,.062),(.15,.17,.155)))]
STOPS=[((-.17,-9.5),10.5,13.),((.40,6.65),12.5,11.),((6.45,15.45),10.5,13.),((.10,-6.92),12.0,11.)]   # camera spot, half angle deg, how far it must stay clear
CAMS=[TL.camera(t_) for t_ in np.arange(0,TL.LEN,.25)]
def clear_view(x,y):
    if polyline_dist(np.array([[x,y]]),CAMLINE)[0]<2.4 or polyline_dist(np.array([[x,y]]),PL)[0]<2.0: return False
    for c_ in CAMS:
        px,py=c_['pos'][:2]; lx,ly=c_['look'][:2]; dx,dy=x-px,y-py
        if dy>0 and math.hypot(dx,dy)<14 and abs(math.degrees(math.atan2(dx,dy)-math.atan2(lx-px,ly-py)))<6.5: return False
    for (cx_,cy_),half,far_ in STOPS:
        dx,dy=x-cx_,y-cy_
        if dy>0 and dy<far_+6 and math.degrees(math.atan2(abs(dx),dy))<half: return False
    return True
for x,y,rr,m_ in((-2.7,3.9,.30,0),(-6.0,5.0,.38,0),(6.4,3.0,.40,0),(8.5,8.0,.34,0),(-4.6,11.5,.30,1),(9.6,15.0,.36,1),(-6.4,19.5,.36,1),(2.6,18.6,.26,1),(-3.6,26.0,.34,1),(2.8,27.5,.36,2),(10.5,21.0,.4,1),(-4.8,31,.42,2),(10.8,26,.45,2),(-9,9,.44,0),(5.2,8.6,.26,1),(12.5,9,.4,0),(-2.2,24.5,.3,1)):
    if (x,y)!=(2.8,27.5) and clear_view(x,y): capsule((x,y,-.2),(x+g.uniform(-.6,.6),y+.2,13 if y<20 else g.uniform(5.0,8.0)),rr,rr*.7,tr[m_],None,'trunk',16,2)
def sign(loc,words,yaw=4,roll=-2.5,w=1.52,sizes=(.36,.31)):
    ROOT=empty('SIGNROOT',move=True); SG=empty('SIGN',ROOT,loc); SG.rotation_euler=(math.radians(-6),math.radians(roll),math.radians(yaw)); bd=cl(mt('board',(.40,.26,.13),.8),.008,4); wp=mt('signpaint',(.86,.82,.66),.7)
    for dz,s_,sz in zip((.175,-.175),words,sizes):
        box((0,0,dz),(w,.07,.335),bd,.025,SG,'plank'); text(s_,sz,wp,SG,(0,-.045,dz-.008),(math.radians(90),0,0),bold=.007)
    capsule((loc[0]-.03,loc[1]+.35,-.2),(loc[0]+.03,loc[1]+.40,loc[2]+.3),.11,.09,tr[0],ROOT,'post',12,2)
    return ROOT
SIGN1=sign((-1.12,2.70,5.00),('DINO-','HR-URUS'))
SIGN2=sign((.98,13.70,4.20),('CV ON','FILE'),yaw=-6,roll=2,w=1.20,sizes=(.30,.34))
SIGN3=sign((5.52,23.90,4.96),('ENTRY','LEVEL'),yaw=-4,roll=-2,w=1.20,sizes=(.31,.31))
def farneck(loc,s,yaw):                                                   # far ones in the haze, same badge: the park is full of them
    L0=empty('FN',loc=loc,rot=(0,0,math.radians(yaw))); L0.scale=(s,)*3; hz=haze(cl(mt('far',(.20,.29,.27),.9),.02,2),12,44); pts=[(-1.2,0,4.6,1.25),(.1,0,5.2,.85),(.75,0,6.1,.55),(1.05,0,7.1,.42),(1.10,0,7.9,.36),(1.05,0,8.5,.33)]
    for a,b in zip(pts,pts[1:]): capsule(a[:3],b[:3],a[3],b[3],hz,L0,'ln',20,5)
    HN=empty('FNH',L0,(1.05,0,8.55)); capsule((-.05,0,.10),(.95,0,-.06),.36,.24,hz,HN,'lnh',20,5); [sph(.085,(.30,s_*.30,.26),ink,HN,12,6) for s_ in(-1,1)]
    fpap=haze(mt('fpap',(.60,.63,.59),.8),12,44); B_=empty('FB',L0,(1.52,0,6.55)); box((0,0,0),(.05,.92,1.05),fpap,.03,B_); text('HR',.62,haze(mt('fink',(.10,.13,.14),.8),12,44),B_,(.04,0,-.04),(math.radians(90),0,math.radians(90)),bold=.01)
farneck((-11,52,-.3),1.1,-70); farneck((15,60,-.3),1.2,-115)
# ================================================================ sky, meteor, light
wo=bpy.data.worlds.new('w'); sc.world=wo; wo.use_nodes=True; nt=wo.node_tree; nt.nodes.clear(); N_=nt.nodes; Lk=nt.links.new
tc=N_.new('ShaderNodeTexCoord'); sx=N_.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Generated'],sx.inputs[0])
def ramp(stops):
    rp=N_.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements
    e[0].position,e[0].color=stops[0][0],(*stops[0][1],1); e[1].position,e[1].color=stops[1][0],(*stops[1][1],1)
    for p,c in stops[2:]: x=e.new(p); x.color=(*c,1)
    Lk(sx.outputs[2],rp.inputs[0]); return rp
calm=ramp([(0.0,(.60,.55,.34)),(.085,(.78,.70,.48)),(.20,(.72,.62,.46)),(.60,(.60,.51,.40))]); bad=ramp([(0.0,(.48,.20,.08)),(.10,(1.0,.42,.10)),(.45,(.40,.06,.05))])
mix=N_.new('ShaderNodeMix'); mix.data_type='RGBA'; DOOM=mix.inputs[0]; Lk(calm.outputs[0],mix.inputs[6]); Lk(bad.outputs[0],mix.inputs[7])
bg=N_.new('ShaderNodeBackground'); Lk(mix.outputs[2],bg.inputs[0]); bg2=N_.new('ShaderNodeBackground'); bg2.inputs[0].default_value=(.30,.46,.50,1)
lp=N_.new('ShaderNodeLightPath'); ms=N_.new('ShaderNodeMixShader'); wout=N_.new('ShaderNodeOutputWorld')
bg.inputs[1].default_value=1.12; bg2.inputs[1].default_value=.42; Lk(lp.outputs['Is Camera Ray'],ms.inputs[0]); Lk(bg2.outputs[0],ms.inputs[1]); Lk(bg.outputs[0],ms.inputs[2]); Lk(ms.outputs[0],wout.inputs[0])
MET=empty('METEOR',move=True); sph(1.0,(0,0,0),emit('meteorcore',(1.0,.93,.62),14.0),MET,32,16); sph(1.28,(0,0,0),emit('meteorskin',(1.0,.42,.06),2.2),empty('mh',MET),32,16).visible_shadow=False
MET.children[0].hide_render=False
for o in [c for c in MET.children if c.type=='EMPTY']:
    for c in o.children:                                                  # a soft outer glow: see-through shell
        m=bpy.data.materials.new('halo'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); lw=t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.55; e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.45,.07,1); e.inputs[1].default_value=2.6; tp=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); inv=t.nodes.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; ou=t.nodes.new('ShaderNodeOutputMaterial')
        t.links.new(lw.outputs['Facing'],inv.inputs[1]); t.links.new(inv.outputs[0],mx.inputs[0]); t.links.new(tp.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],ou.inputs[0]); m.surface_render_method='BLENDED' if hasattr(m,'surface_render_method') else m.blend_method; col(m,(1,.45,.07)); c.data.materials[0]=m
TAIL=empty('TAIL',move=True); TAIL.rotation_mode='QUATERNION'
def trail_mat():
    m=bpy.data.materials.new('trail'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); tc_=t.nodes.new('ShaderNodeTexCoord'); s_=t.nodes.new('ShaderNodeSeparateXYZ'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=1; mr.inputs[3].default_value=.85; mr.inputs[4].default_value=0
    e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.62,.18,1); e.inputs[1].default_value=3.0; tp=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); ou=t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(tc_.outputs['Object'],s_.inputs[0]); t.links.new(s_.outputs[2],mr.inputs[0]); t.links.new(mr.outputs[0],mx.inputs[0]); t.links.new(tp.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],ou.inputs[0]); return col(m,(1,.62,.18))
tm=trail_mat()
for rr,ln in((.95,1.0),(.45,.72)):                                        # two nested cones, unit length along +z
    v=[(rr*(1-j/24)*math.cos(2*math.pi*i/24),rr*(1-j/24)*math.sin(2*math.pi*i/24),ln*j/24) for j in range(25) for i in range(24)]; f=[(j*24+i,j*24+(i+1)%24,(j+1)*24+(i+1)%24,(j+1)*24+i) for j in range(24) for i in range(24)]
    o=add(raw('trail',v,f),tm,'trail',TAIL); o.visible_shadow=False; o.visible_diffuse=False
sun=light('SUN',(-3.2,-4.0,9),4.6,(1,.80,.52),math.radians(1.5),(.4,0,3.0))
light('AREA',(-4.5,-3.0,6.8),420,(1,.84,.60),1.6,(.3,0,3.5)); light('AREA',(3.5,4.5,6.5),520,(1,.80,.50),1.6,(.4,0,3.6))
light('AREA',(2.4,10.0,6.6),300,(1,.86,.62),2.0,(-.3,12.9,3.0)); light('AREA',(9.0,19.5,6.0),330,(1,.86,.62),1.8,(6.0,23.4,3.2))
FILL=light('AREA',(0,-8,5),48,(1,.86,.66),1.4,(0,-5.2,2.6)); FILL.rotation_mode='QUATERNION'; mv(FILL)   # rides with the cart: the three are never dark again
RIM=light('AREA',(2,-4,4),55,(1,.70,.40),.8,(0,-5.2,2.8)); RIM.rotation_mode='QUATERNION'; mv(RIM)
DOOMLIGHT=light('SUN',(10,20,8),0.0,(1,.35,.08),math.radians(3),(0,0,0)); mv(DOOMLIGHT)
# ================================================================ camera
cam_=bpy.data.cameras.new('c'); CAMO=link(bpy.data.objects.new('c',cam_)); sc.camera=CAMO; CAMO.rotation_mode='QUATERNION'; cam_.sensor_fit='VERTICAL'; mv(CAMO)
cam_.dof.use_dof=True; cam_.dof.aperture_fstop=2.0
def setup_cam(t):
    c=TL.camera(t); aim(CAMO,Vector(c['pos']),Vector(c['look'])); cam_.angle=math.radians(c['fov']); cam_.dof.focus_distance=c['focus']; return c
def screen_to_world(x,y,dist_,cpos,look,fov):                             # a point dist_ away that lands on (x,y) of the 1080x1920 frame
    f=(Vector(look)-Vector(cpos)).normalized(); rt=f.cross(Vector((0,0,1))).normalized(); up=rt.cross(f); h=math.tan(math.radians(fov)/2); wx=h*1080/1920
    d=f+rt*((x-540)/540*wx)+up*((960-y)/960*h); return Vector(cpos)+d.normalized()*dist_
BS=TL.badge_swing()
VL=bpy.context.view_layer
def apply(ft):                                                            # ft = film time; t = acting time (timeline.py explains the two clocks)
    t=TL.old(ft); c=TL.cart(ft); cm=setup_cam(ft); cc=TL.cart(min(ft,TL.GO))   # cc: where the camera and its lights stay
    CART.location=(c['x'],c['y'],0); CART.rotation_euler=(0,0,math.radians(c['yaw'])); BOB.location=(0,0,c['bob']); BOB.rotation_euler=(c['kick']*.35,0,0)
    for W_ in WHEELS: W_.rotation_euler=(-c['s']/.40,0,0)
    LANT.rotation_euler=(math.radians(14*c['kick']*8+6*TL.sh(t,1.4)*min(1,abs(c['v'])/3)),math.radians(5*TL.sh(t,1.1)*min(1,abs(c['v'])/3)),0)
    pe=TL.people(ft)
    LEVER.rotation_euler=(math.radians(-10*pe['binocs']['lever']),0,0)
    for who,(R_,H_,_) in PPL.items():
        p=pe[who]; ax,ay=AT[who]; R_.location=(ax,ay,FLOOR-.035*p['sag']+p.get('hop',0)); R_.rotation_euler=(math.radians(p['sway']),math.radians(p['lean']),math.radians(90+p['tw']+(4 if who=='binocs' else -4 if who=='flag' else 0)))
        H_.rotation_euler=(math.radians(-p['sway']*.6),math.radians(p['hp']),math.radians(p['hy']))
    VL.update()
    # ---------- the T-rex
    d=TL.rex(t); le=d['lean']; [setattr(RIG.pose.bones[n],'location',(0,0,0)) for n in ('neck','head')]; turn(RIG,'hip',0,le*.10); turn(RIG,'belly',0,le*.45,d['turn']*.10*(t>22)); turn(RIG,'chest',0,le*.45+.8*d['breath'],d['turn']*.18*(t>22)); turn(RIG,'neck',0,d['neck'],d['turn']*.28*(1 if t<=22 else .9)); turn(RIG,'head',d['tilt'],d['head'],d['turn']*(.72 if t<=22 else .45))
    if d['stretch']>0:                                                    # a cartoon neck: stretch so the mouth meets the handset
        VL.update(); M_=RIG.matrix_world@RIG.pose.bones['head'].matrix@RIG.data.bones['head'].matrix_local.inverted(); dv_=RIG.matrix_world.to_3x3().inverted()@((TARGET_MOUTH-M_@Vector((1.30,0,3.79)))*d['stretch'])
        for n_ in ('neck','head'): pb=RIG.pose.bones[n_]; Mx=pb.matrix.copy(); Mx.translation+=dv_*.5; pb.matrix=Mx; VL.update()
    for k,s in(('L',1),('R',-1)): turn(RIG,'ua'+k,0,-d['arm'],-s*16*d['close']); turn(RIG,'fa'+k,0,19+d['arm']-d['fore'],-s*(58*d['close']+6)); turn(RIG,'ha'+k,0,d['claw']*(1 if s>0 else -.8),0)
    for i,k in enumerate(('t1','t2','t3','t4')): turn(RIG,k,0,-d['tail']*(.4+.25*i),4*math.sin(2*math.pi*.4*t-i*.7))
    for s in(-1,1):
        up=max(0,min(1,d['up'])); r['lid','up',s].rotation_euler=(0,math.radians(-52+up*98),s*.30); r['lid','lo',s].rotation_euler=(0,math.radians(50-d['lo']*62),s*.30); r['brow',s].location.z=.525+d['brow']; r['brow',s].rotation_euler=(0,math.radians(d['browt']),0)
    r['jaw'].rotation_euler=(0,math.radians(d['jaw']),0); hide=d['smile']*max(0,min(1,1-(d['jaw']-1)/4)); r['teeth'].scale=(1,1,1-.80*hide); r['teeth'].location=(0,0,.10*hide); r['tongue'].scale=(.001,)*3; r['keyskin'].value=r['keyskinj'].value=d['smile']; r['smileline'].data.bevel_depth=.024*d['smile']
    f=t*30; i=int(f); u=f-i; BP.rotation_euler=(0,math.radians(BS[min(i,len(BS)-1)]*(1-u)+BS[min(i+1,len(BS)-1)]*u-le*.9),0)
    # ---------- the desk phone
    q=TL.deskphone(t); base=PH_A.lerp(PH_B,q['skate']); PH.location=base; PH.rotation_euler=(math.radians(q['wob']*.4),math.radians(q['wob']*.25),PH_YAW+math.radians(q['yaw']))
    cradle=base+Vector((0,0,.285)); lie=HS_B.copy(); VL.update()
    hp_=cradle.lerp(lie,q['off'])+Vector((0,0,q['hop']))
    hr_=Euler((math.radians(q['spin']+q['wob']),math.radians(q['wob']*.5),PH_YAW*(1-q['off'])+math.radians(25)*q['off']))
    if q['lift']>0:
        tgt=MOUTH_AT; hp_=lie.lerp(tgt,q['lift'])+Vector((0,0,.16*math.sin(math.pi*q['lift'])))
        hr_=Euler((math.radians(58*q['lift']),math.radians(q['lift']*-6+q['swing']),math.radians(25)*(1-q['lift'])+math.radians(78)*q['lift']))   # tipped up like a real call, both cups in view
    HS.location=hp_; HS.rotation_euler=hr_; HS.scale=(1+.18*q['lift'],)*3
    cord(base+Vector((-.10,.16,.14)),hp_+Vector((0,.20,0)),.16*q['off'])
    VL.update()
    tg=[HS.matrix_world.translation.copy() if t>22 else (PH.matrix_world.translation+Vector((0,0,.25))),
        (RIG.matrix_world@RIG.pose.bones['haL'].tail+RIG.matrix_world@RIG.pose.bones['haR'].tail)/2,
        Vector((c['x']-.07,c['y'],2.75)) if t>6.5 else Vector(cm['pos'])+Vector((.0,3.5,-.35)),
        Vector((6,40,18))]
    l=d['look']; k_=min(2,int(l)); eyes(r,tg[k_].lerp(tg[min(3,k_+1)],l-k_))
    # ---------- the long-neck
    L=TL.longneck(t,ft); hw=Vector(L['head'])
    cvt=Vector((c['x']-.17,c['y']+.34,3.30)); turn_=TL.ramp(t,10.55,11.02); toward=(cvt-hw).normalized().lerp((Vector(cm['pos'])-hw).normalized(),turn_)   # he looks up over half a second, never in one picture
    rest_dir=Vector((.55,-.82,-.12))
    w_=TL.K(t,[(0,0),(9.05,0),(9.6,1),(13.1,1),(13.9,0)]); dirn=(rest_dir.normalized()*(1-w_)+toward.normalized()*w_).normalized()
    dirn.z=max(-.55,min(.30,dirn.z)); dirn.normalize()
    hq=dirn.to_track_quat('X','Z')@Euler((math.radians(L['tilt']),0,math.radians(L['turn']))).to_quaternion()
    LH.location=hw; LH.rotation_quaternion=hq
    pts,cum,J=pose_neck(hw,hq@Vector((1,0,0)))
    LJ.rotation_euler=(0,math.radians(L['jaw']),math.radians(L['grind']))
    for B,s in zip(LBR,(-1,1)): B.location=(.34,s*.33,.245+L['brow'])
    VL.update()
    etg=cvt.lerp(Vector((c['x']-.07,c['y'],2.8)),turn_) if L['lump']<0 else Vector(cm['pos'])
    if t<9.0: etg=Vector((0,-6,4.0))
    look_at(LEY,etg,L['up'],.10,cross=.10)
    j2=J[4]; j3=J[5]; nd=(j3-j2).normalized(); side=Vector((0,1,0)); fwd=side.cross(nd).normalized()
    if fwd.x<0: fwd=-fwd
    bp=LNROOT.matrix_world@(j2+fwd*.34); LBG.location=bp; fw=LNROOT.matrix_world.to_3x3()@fwd; LBG.rotation_euler=(0,0,math.atan2(fw.y,fw.x))
    SIGN1.location=(0,0,-7.0*TL.ramp(t,20.6,21.2)); SIGN2.location=(0,0,-5.4*(1-TL.pop(ft,TL.SIGNPOP)*(1-TL.ramp(t,20.9,21.3)))); SIGN3.location=(0,0,-6.4*(1-TL.pop(t,14.75)*(1-TL.ramp(t,20.3,20.7))))
    show(LBG,not 9.35<t<14.0); show(ST3,t>=13.5)
    lu=L['lump']
    show(LUMP,0<=lu<=1)
    if 0<=lu<=1:
        s_=cum[-1]*(1-lu*.68)-.42; p_=LNROOT.matrix_world@along(pts,cum,max(0,s_)); LUMP.location=p_; k_=.43+.06*lu; tg_=LNROOT.matrix_world.to_3x3()@(along(pts,cum,max(0,s_)+.1)-along(pts,cum,max(0,s_-.1))); tg_.normalize(); z_=(Vector(cm['pos'])-p_); z_=(z_-tg_*z_.dot(tg_)).normalized(); x_=tg_ if tg_.x>0 else -tg_; LUMP.rotation_quaternion=Matrix((x_,z_.cross(x_),z_)).transposed().to_quaternion(); q_=1.0+.05*TL.sh(ft,3); g_=.45+.55*TL.S(lu/.22); LUMP.scale=(1.08*q_*g_,g_/q_,g_)

    # ---------- the CV paper
    kind,amt=TL.cv_state(t); pa=pe['app']
    hand_local=Vector((.20,.04,1.08)).lerp(Vector((.36,.06,1.72)),pa['cv'])
    show(CV,(kind=='hand' and pa['cv']>.03) or kind=='mouth')
    if kind=='hand':
        hw_=P2.matrix_world@(hand_local+Vector((.02,0,.19))); CV.location=hw_; CV.rotation_euler=(0,math.radians(-4),math.radians(c['yaw']+3*TL.sh(t,2.2))); CV.scale=(1,1,1)
    elif kind=='mouth':
        mm=LH.matrix_world@Vector((.86-.50*amt,.20-.16*amt,-.20)); CV.location=mm+Vector((0,0,-.17*(1-amt))); CV.rotation_euler=(math.radians(14*TL.sh(t,2.0)*(t<12.4)),math.radians(8),math.radians(-6)); k_=.96-.82*amt; CV.scale=(k_,k_,k_)

    # ---------- egg, hatchling, raptor
    eg=TL.egg(t); EG.rotation_euler=(math.radians(eg['wob']),math.radians(eg['wob']*.6),0)
    pop=eg['pop']; q_=min(1,pop); CAP.location=(.56*q_,-.10*q_,.55*math.sin(math.pi*q_)*.9-.30*q_); CAP.rotation_euler=(math.radians(12*q_),math.radians(62*q_),0)
    rise=eg['rise']; BB.location=(NEST.x,NEST.y-.02,NZ+.18+.62*rise); BB.rotation_euler=(0,math.radians(eg['nod']),math.radians(-90+eg['look']))
    show(BB,16.40<=t<=19.08)
    ra=TL.raptor(t); RP.location=(6.05,24.15,1.10-3.3*(1-ra['rise'])); RP.rotation_euler=(0,0,math.radians(-78))
    ARMS.rotation_euler=(0,0,0); ARMS.location=(.34,-.40,2.74-.9*(1-ra['card'])); CARD.rotation_euler=(0,0,math.radians(78+5*TL.sh(t,1.3)*(t<18)))
    VL.update()
    rcam=Vector(cm['pos']); card_w=CARD.matrix_world.translation.copy()
    look_at(BEY,(card_w if 17.8<t<18.7 else rcam),eg['up'],.12 if t<17.9 else 0.,cross=.02)
    for B,s in zip(BBR,(-1,1)): B.location=(.22,s*.14,.190+eg['brow']*.4); B.rotation_euler=(math.radians(-s*14*(eg['brow']>.02)),0,0)
    BJ.rotation_euler=(0,math.radians(eg['jaw']),0)
    for k_,hh in enumerate(HND):
        s=-1 if k_==0 else 1; pu=eg['pull']; vis=16.9<t<19.05 and (rise>.3 or pu>0)
        rim=Vector((NEST.x+s*.30,NEST.y-.30,NZ+.34)); lid=EG.matrix_world@(CAP.location+Vector((s*.30,-.26,.34)))
        hh.location=rim.lerp(lid,pu); show_=hh; show(show_,vis)
    RH.rotation_euler=(math.radians(ra['tilt']),math.radians(4),math.radians(0)); RJ.rotation_euler=(0,math.radians(ra['jaw']),0)
    VL.update()
    look_at(REY,(Vector((NEST.x,NEST.y,NZ+.7)) if t<18.9 else rcam),ra['up'],.15,cross=.08)
    # ---------- arms and hand props
    b=pe['binocs']['bino']; BN.location=(.12+.06*(1-b),0,1.20+.445*b); BN.rotation_euler=(0,math.radians(25*(1-b)-4+pe['binocs']['hp']*.7*b),math.radians(pe['binocs']['hy']*b*.6))
    RL={k:Vector((RAILY-AT[k][1],0,2.14-FLOOR)) for k in AT}                # where the rail is for each of the three
    for s in(-1,1):
        if b>.35: q=BN.rotation_euler.to_quaternion(); grab('binocs',s,'bino',BN.location+q@Vector((.045,s*.042,0)),q@frame3((0,-s,0),(0,-s*.25,1)),(-.3,s*.75,-1.))
        elif s>0: grab('binocs',1,'knob',P1.matrix_world.inverted()@(LEVER.matrix_world@Vector((0,0,1.0)))+Vector((-.06,0,.12))*(b/.35),RAILROT,(-.3,.75,-1.))
        else: grab('binocs',-1,'rail',RL['binocs']+Vector((0,-.24,0))+Vector((-.10,0,.10))*(b/.35),RAILROT,(-.3,-.75,-1.))
    pf=pe['flag']; lift=pf['lift']; fd=pf['flag']
    hand=Vector((.24,-.24,1.45)).lerp(Vector((.22,-.20,1.72)),lift); FL.location=hand+Vector((-.10*max(0,fd),0,-.02*pf['sag']))
    out=TL.ramp(t,20.2,21.0)*(1-TL.ramp(t,21.7,22.4))                                              # reversing: the wind turns the flag to the outer side
    FL.rotation_euler=(math.radians(-34*fd*(1-out)+12*max(0,fd)*out-3),math.radians(6-20*max(0,fd)),math.radians(180*out))
    FL.location=FL.location+Vector((0,-.06*out,-.40*max(0,fd)*out)); lw=pf['low']; FL.location=FL.location.lerp(Vector((.30,-.27,.92)),lw); FL.rotation_euler[0]+=math.radians(10*(1-lw)*(1-out)*(1-max(0,min(1,fd)))+52*lw); FL.rotation_euler[1]+=math.radians(18*lw)
    q=FL.rotation_euler.to_quaternion(); ax=q@Vector((0,0,1)); palm_=Vector((.55,.83,0)); palm_=(palm_-ax*palm_.dot(ax)).normalized()
    grab('flag',-1,'pole',FL.location,Matrix((palm_,ax,palm_.cross(ax))).transposed().to_quaternion(),(-.15,-.8,-1)); grab('flag',1,'rail',RL['flag']+Vector((0,.24,0)),RAILROT,(-.3,.8,-1))
    n_=FV.copy(); u_=(FV[:,1]-.012)/FW; wv=pf['wave']; lim=max(0,min(1,fd))
    n_[:,0]+=(.022*wv+.01)*u_*np.sin(u_*7-t*(5+3*wv))*(1-.8*lim); n_[:,2]+=-.30*lim*u_**1.15+.008*wv*u_*np.sin(u_*5-t*6)*(1-lim); n_[:,1]-=.20*lim*u_**1.5; flg.data.vertices.foreach_set('co',n_.astype('f4').ravel()); flg.data.update()
    VL.update()
    Mi=P2.matrix_world.inverted()
    # applicant: left hand = CV, then the desk handset; right hand = CV (when both), then his own phone.
    CVM=Mi@Matrix.LocRotScale(P2.matrix_world@(hand_local+Vector((.02,0,.19))),Euler((0,math.radians(-4),math.radians(c['yaw']+3*TL.sh(t,2.2)))),None); CVQ=CVM.to_quaternion()@frame3((0,1,0),(0,0,1))      # the sheet's far side = fingers' side
    ear=pa['ear']; both=pa['both']; cv_=pa['cv']; rl=RL['app']; el_=(-.3,.75,-1.)
    if pa['reach']>.35:
        k_=TL.S((pa['reach']-.35)/.65); hm=Mi@HS.matrix_world; ax=(hm.to_3x3()@Vector((0,1,0))).normalized(); c_=hm@Vector((0,-.03,.03)); sh_=Vector((0,.19,1.405))
        if ax.y<0: ax=-ax                                                  # left hand: little finger towards his left, thumb towards his head
        away=c_-sh_; away=(away-ax*away.dot(ax)).normalized(); q=Matrix((away,ax,away.cross(ax))).transposed().to_quaternion()
        grab('app',1,'handset',(rl+Vector((0,.2,.06))).lerp(c_,k_),RAILROT.slerp(q,k_),el_)
    elif cv_>.03: grab('app',1,'paper',(rl+Vector((-.12,.20,.12))).lerp(CVM@Vector((-.17,0,-.165)),TL.S(min(1,cv_/.35)) if kind!='hand' else 1),CVQ,el_)
    else: grab('app',1,'rail',rl+Vector((0,.22,0))+Vector((-.12,0,.10))*(pa['reach']/.35),RAILROT,el_)
    on_=t>24.50; show(PHN,on_)
    if on_:
        shake=Vector((.010*TL.sh(t,19),0,.006*TL.sh(t,23)))*(TL.pulse(t,24.62,25.45,.05))*1.6
        hq=H2.rotation_euler.to_quaternion() if H2.rotation_mode!='QUATERNION' else H2.rotation_quaternion
        low=(Vector((.20,-.25,1.06)),frame3((1,-.1,.25),(0,0,1))); see=(Vector((.16,-.44,1.66)),frame3((1,.05,.10),(0,-.18,1)))
        atear=(H2.location+hq@Vector((.022,-.122,.050)),hq@frame3((-.26,-1,-.14),(-.34,0,1)))
        k1=TL.S(min(1,ear/.35)); k2=TL.S(max(0,(ear-.35)/.65)); loc=low[0].lerp(see[0],k1).lerp(atear[0],k2); q=low[1].slerp(see[1],k1).slerp(atear[1],k2)
        grab('app',-1,'phone',loc+shake,q,Vector((-.05,-.85,-.9)).lerp(Vector((-.75,-1.,-.25)),k2)); PM=P2.matrix_world@Matrix.LocRotScale(loc+shake,q,None); PHN.location=PM.to_translation(); PHN.rotation_quaternion=PM.to_quaternion()
    ringing=TL.pulse(t,24.62,25.45,.06); show(RINGS,ringing>.05)
    if ringing>.05: RINGS.location=PHN.location; RINGS.rotation_quaternion=PHN.rotation_quaternion; k_=.88+.16*abs(TL.sh(t,3.4)); RINGS.scale=(k_,)*3
    if on_: pass
    elif cv_*both>.03: k_=TL.S(min(1,both*1.25)); grab('app',-1,'paper',(rl+Vector((-.1,-.22,.1))).lerp(CVM@Vector((.17,0,-.165)),k_),CVQ,(-.3,-.75,-1.))
    else: grab('app',-1,'rail',rl+Vector((0,-.22,0)),RAILROT,(-.3,-.75,-1.))
    VL.update()
    # ---------- meteor, sky, lights
    mt_=TL.meteor(ft); dist_=62.0; dm=TL.doom(ft)
    p=screen_to_world(mt_['x'],mt_['y'],dist_,cm['pos'],cm['look'],cm['fov']); rad_=mt_['r']/960*math.tan(math.radians(cm['fov'])/2)*dist_
    MET.location=p; MET.scale=(rad_,)*3
    p2=screen_to_world(mt_['x']+150,mt_['y']-190,dist_+4,cm['pos'],cm['look'],cm['fov']); dv=(p2-p).normalized(); TAIL.location=p; TAIL.rotation_quaternion=dv.to_track_quat('Z','Y')
    k_=rad_*TL.K(ft,[(0,10),(12.9+TL.D,7.5),(20+TL.D,5.5),(22+TL.D,4.6),(24.1+TL.D,4.0)]); TAIL.scale=(rad_*1.05,rad_*1.05,k_)
    DOOM.default_value=dm; sun.data.color=(1,.80-.32*dm,.52-.36*dm); DOOMLIGHT.data.energy=3.0*max(0,dm-.3)
    for m_ in HAZED: e=m_.node_tree.nodes['hazecol']; e.inputs[0].default_value=(HAZE[0]*(1-dm)+.75*dm,HAZE[1]*(1-dm)+.30*dm,HAZE[2]*(1-dm)+.12*dm,1)
    FILL.location=(cc['x']+.6,cc['y']-2.6,4.7); aim(FILL,FILL.location,(cc['x'],cc['y'],2.5))
    RIM.location=(cc['x']+2.3,cc['y']+1.0,3.9); aim(RIM,RIM.location,(cc['x'],cc['y'],2.7))
    VL.update()
    return dict(cart=c,cam=cm)
# ================================================================ render settings
def settings(engine,W,H,SPP):
    sc.render.resolution_x,sc.render.resolution_y=W,H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.image_settings.file_format='PNG'
    if engine=='CYCLES': setup(W,H,SPP); sc.view_settings.view_transform='AgX'
    elif engine=='EEVEE':
        sc.render.engine='BLENDER_EEVEE_NEXT'; e=sc.eevee; e.taa_render_samples=SPP
        for a,v in (('use_shadows',True),('use_raytracing',False),('use_gtao',True)):
            if hasattr(e,a): setattr(e,a,v)
    else:
        sc.render.engine='BLENDER_WORKBENCH'; s=sc.display.shading; s.light='STUDIO'; s.color_type='MATERIAL'; s.show_shadows=True; s.show_cavity=True; sc.display.render_aa='8'
print('@@ built',round(time.time()-T0,1),'s, objects',len(bpy.data.objects),flush=True)
