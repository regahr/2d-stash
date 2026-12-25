"""The real render: Cycles, motion blur, every motion keyed first so any split of the range gives the same picture.
blender -b --factory-startup --python-exit-code 1 -P film.py -- OUTDIR SAMPLES PERCENT FROM TO
env CYCLES_DEVICE (METAL|CUDA, no default), ONLY=27,90 (just these), CHECK_ONLY=1 (build, key, check, draw nothing).
Prints "@@ ready SECONDS", "@@ bake check MAX", "@@ 27 9.2s", "@@ done N" (the cloud script reads these).
Keys are collected first and written in one go (one F-curve at a time would grow with the square of the length)."""
import sys,os,time,math
import numpy as np
START=time.time()
A=sys.argv[sys.argv.index('--')+1:]; OUTDIR,SPP,PCT,F0,F1=os.path.abspath(A[0]),int(A[1]),float(A[2]),int(A[3]),int(A[4])
D0=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(D0+'/scene.py').read().replace('__file__',repr(D0+'/scene.py')),'scene','exec'))
W,H=int(1080*PCT/100+.5),int(1920*PCT/100+.5)
if PCT==67: W,H=723,1286
settings('CYCLES',W,H,SPP); N=TL.N
only={int(x) for x in os.environ.get('ONLY','').split(',') if x}
todo=[f for f in range(max(0,F0),min(F1,N)) if not only or f in only]
need=sorted({k for f in todo for k in (f-1,f,f+1) if 0<=k<N})             # motion blur reads the neighbours
if os.environ.get('CHECK_ONLY'):
    todo=[]; need=need if only else list(range(N))
BONES_=[(RIG,p.name) for p in RIG.pose.bones]+[(LR,p.name) for p in LR.pose.bones]
# apply() only needs bones and object places, not the bent skin: switch the heavy skinning off while keying
HEAVY=[r['skin'],r['skinj'],lnb]
def skinning(on):
    for o in HEAVY:
        for m in o.modifiers: m.show_viewport=on
def shot():                                                               # where everything is right now
    VL.update(); return {**{o.name:o.matrix_world.copy() for o in MOV if not o.hide_viewport},**{a.name+b:(a.matrix_world@a.pose.bones[b].matrix).copy() for a,b in BONES_}}
probe=need[::max(1,len(need)//24)][:25]; REF={}
skinning(False)
for f in range(0,N,15): apply(f/30)                                       # walk the film once, so every show/hide switch has been met
for f in probe: apply(f/30); REF[f]=shot()
HIDE=sorted({q.name for g_ in SHOWN.values() for q in g_}); MET_=len(SHOWN)   # everything that is ever switched on and off
# ---- what is animated: (thing, property, parts, step-shaped)
T_={}
def target(struct,prop,n,step=False):
    key=(struct.id_data.name_full+'#'+str(struct.id_data.as_pointer()),type(struct.id_data).__name__,struct.path_from_id(prop))
    T_.setdefault(key,(struct,prop,n,step))
for o in MOV:
    target(o,'location',3); target(o,'scale',3); target(o,'rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',4 if o.rotation_mode=='QUATERNION' else 3)
for n_ in HIDE: o=bpy.data.objects[n_]; target(o,'hide_render',1,True); target(o,'hide_viewport',1,True)
for a,b in BONES_: pb=a.pose.bones[b]; pb.rotation_mode='QUATERNION'; target(pb,'rotation_quaternion',4); target(pb,'location',3); target(pb,'scale',3)
for k in('keyskin','keyskinj'): target(r[k],'value',1)
target(r['smileline'].data,'bevel_depth',1)
for p_ in sp.points: target(p_,'co',4)                                    # the coiled cord
target(sun.data,'color',3); target(DOOMLIGHT.data,'energy',1); target(DOOM,'default_value',1)
for m_ in HAZED: target(m_.node_tree.nodes['hazecol'].inputs[0],'default_value',4)
target(cam_,'lens',1); target(cam_.dof,'focus_distance',1)
KEYS=list(T_.items()); width=sum(v[2] for _,v in KEYS); VAL=np.zeros((len(need),width),'f4')
for row,f in enumerate(need):
    apply(f/30); c=0
    for _,(struct,prop,n,_s) in KEYS:
        v=getattr(struct,prop)
        if n==1: VAL[row,c]=float(v)
        else: VAL[row,c:c+n]=v[:]
        c+=n
    if row%150==0: print('@@ keying',row,len(need),round(time.time()-START,1),flush=True)
if len(SHOWN)!=MET_: raise RuntimeError('a show/hide switch was met too late: '+str(list(SHOWN)[MET_:]))
c=0
for _,(struct,prop,n,_s) in KEYS:                                          # quaternions: never the long way round between pictures
    if prop=='rotation_quaternion':
        q=VAL[:,c:c+4]; sign=np.sign(np.concatenate([[1.0],np.einsum('ij,ij->i',q[1:],q[:-1])])); sign[sign==0]=1; q*=np.cumprod(sign)[:,None]
    c+=n
frames=np.array(need,'f4'); ACT={}; c=0
for (idn,kind,path),(struct,prop,n,step) in KEYS:
    ID=struct.id_data
    if ID not in ACT:
        ad=ID.animation_data_create(); ad.action=bpy.data.actions.new('k'+idn[:40]); ACT[ID]=ad.action
    for i in range(n):
        fc=ACT[ID].fcurves.new(path,index=i); kp=fc.keyframe_points; kp.add(len(need))
        co=np.empty(len(need)*2,'f4'); co[0::2]=frames; co[1::2]=VAL[:,c+i]; kp.foreach_set('co',co)
        kp.foreach_set('interpolation',np.full(len(need),0 if step else 1,'i4')); fc.update()
    c+=n
skinning(True)
def cloth(t):                                                             # cloth points cannot be keyed: set the flag for this picture
    pe=TL.people(t)['flag']; t=TL.old(t); fd=pe['flag']; wv=pe['wave']; lim=max(0,min(1,fd)); n=FV.copy(); u=(FV[:,1]-.012)/FW
    n[:,0]+=(.022*wv+.01)*u*np.sin(u*7-t*(5+3*wv))*(1-.8*lim); n[:,2]+=-.30*lim*u**1.15+.008*wv*u*np.sin(u*5-t*6)*(1-lim); n[:,1]-=.20*lim*u**1.5
    flg.data.vertices.foreach_set('co',n.astype('f4').ravel()); flg.data.update()
# ---- check the keyed film against the timetable
skinning(False); worst=0.
for f in probe:
    sc.frame_set(f); got=shot()
    for k,M in REF[f].items():
        if k in got: worst=max(worst,max(abs(got[k][i][j]-M[i][j]) for i in range(3) for j in range(4)))
        if k in got and max(abs(got[k][i][j]-M[i][j]) for i in range(3) for j in range(4))>.005: print('@@ off',f,round(TL.old(f/30),3),k,round(max(abs(got[k][i][j]-M[i][j]) for i in range(3) for j in range(4)),4),flush=True)
    row=need.index(f); c=0                                                # and every keyed value: colours, switches, lights
    for (idn,_k,path),(struct,prop,n,_s) in KEYS:
        v=getattr(struct,prop); v=np.array([float(v)] if n==1 else v[:],'f4'); w=VAL[row,c:c+n]; c+=n
        if np.abs(v-w).max()>max(.002,1e-4*np.abs(w).max()): raise RuntimeError(f'keyed value is wrong at {f}: {idn} {path} {v} {w}')
skinning(True)
print('@@ bake check',round(worst,4),'curves',sum(len(a.fcurves) for a in ACT.values()),flush=True)
if worst>.02: raise RuntimeError('the keyed film does not match the timetable')
sc.cycles.seed=0; sc.cycles.use_animated_seed=False; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.34
print('@@ ready',round(time.time()-START,1),flush=True)
os.makedirs(OUTDIR,exist_ok=True); done=0
for f in todo:
    p=f'{OUTDIR}/f{f:04d}.png'
    if os.path.exists(p): continue
    t1=time.time(); sc.frame_set(f); cloth(f/30); sc.render.filepath=p[:-4]+'.part.png'; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'.part.png',p); done+=1
    print('@@',f,f'{time.time()-t1:.1f}s',flush=True)
print('@@ done',done,flush=True)
