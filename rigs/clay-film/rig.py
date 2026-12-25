# shared scene helpers + the dino object, exec'd inside Blender
import bpy,sys,os,math,numpy as np
from mathutils import Vector,Matrix,Quaternion,Euler
def raw(n,v,f): me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(v).tolist(),[],np.asarray(f).tolist()); me.update(); return me
def mat(n,c,r=.7,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def link(o): sc.collection.objects.link(o); return o
def add(me,m,n='o',par=None,smooth=True):
    o=link(bpy.data.objects.new(n,me)); 
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    if par: o.parent=par
    return o
def clay(m,amp=.006,scale=9):                         # hand-pressed clay: slow dents plus fine grain
    t=m.node_tree; N=t.nodes; L=t.links.new; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); h=None
    for sc_,st,ds in((scale,.55,amp),(scale*7,.30,amp*.25)):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=3; L(tc.outputs['Object'],n.inputs['Vector']); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=st; u.inputs['Distance'].default_value=ds; L(n.outputs[0],u.inputs['Height'])
        if h: L(h.outputs[0],u.inputs['Normal'])
        h=u
    L(h.outputs[0],b.inputs['Normal']); return m
def vcol(n,r): m=mat(n,(1,1,1),r); t=m.node_tree; q=t.nodes.new('ShaderNodeAttribute'); q.attribute_name='col'; t.links.new(q.outputs[0],t.nodes['Principled BSDF'].inputs[0]); return m
def sph(r,loc,m,par,seg=48,ring=24,n='s'):
    v=[(r*math.sin(math.pi*j/ring)*math.cos(2*math.pi*i/seg),r*math.sin(math.pi*j/ring)*math.sin(2*math.pi*i/seg),r*math.cos(math.pi*j/ring)) for j in range(ring+1) for i in range(seg)]; f=[(j*seg+i,(j+1)*seg+i,(j+1)*seg+(i+1)%seg,j*seg+(i+1)%seg) for j in range(ring) for i in range(seg)]
    o=add(raw(n,v,f),m,n,par); o.location=loc; return o
def capsule(a,b,r0,r1,m,par=None,n='c',seg=20,k=6):
    a,b=Vector(a),Vector(b); ax=(b-a).normalized(); u=ax.orthogonal().normalized(); w=ax.cross(u); L=(b-a).length; pr=[(-r0*math.cos(math.pi/2*i/k),r0*math.sin(math.pi/2*i/k)) for i in range(k+1)]+[(L+r1*math.sin(math.pi/2*i/k),r1*math.cos(math.pi/2*i/k)) for i in range(k+1)]
    v=[tuple(a+ax*z+(u*math.cos(2*math.pi*i/seg)+w*math.sin(2*math.pi*i/seg))*max(r,1e-4)) for z,r in pr for i in range(seg)]; f=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(len(pr)-1) for i in range(seg)]; return add(raw(n,v,f),m,n,par)
def light(k,loc,e,col,size,to):
    l=bpy.data.lights.new('l',k); l.energy=e; l.color=col
    if k=='AREA': l.size=size
    if k=='SUN': l.angle=size
    o=link(bpy.data.objects.new('l',l)); o.location=loc; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); return o
def camera(loc,to,fov,focus=None,f=None):
    c=bpy.data.cameras.new('c'); co=link(bpy.data.objects.new('c',c)); sc.camera=co; co.rotation_mode='QUATERNION'; c.sensor_fit='VERTICAL'; c.angle=math.radians(fov); aim(co,loc,to)
    if f: c.dof.use_dof=True; c.dof.focus_distance=focus; c.dof.aperture_fstop=f
    return co
def aim(co,loc,to): co.location=loc; co.rotation_quaternion=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y')
def setup(w_,h_,spp,look=True):
    k=os.environ['CYCLES_DEVICE']; pr=bpy.context.preferences.addons['cycles'].preferences      # METAL, CUDA or OPTIX. No default on purpose
    if k!='NONE':
        pr.compute_device_type=k; pr.get_devices()
        for q in pr.devices: q.use=q.type==k
        on=[q.name for q in pr.devices if q.use]; print('@@ device',k,on,flush=True)
        if not on: raise RuntimeError('NO GPU for '+k)
    elif not os.environ.get('CHECK_ONLY'): raise RuntimeError('NONE is only for CHECK_ONLY')
    sc.render.engine='CYCLES'; sc.cycles.device='GPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.denoising_use_gpu=True; sc.cycles.max_bounces=6; sc.cycles.sample_clamp_indirect=4; sc.render.use_persistent_data=True; sc.render.resolution_x,sc.render.resolution_y=w_,h_; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast' if look else 'None'
def bones(D,E):
    import importlib.util; sp_=importlib.util.spec_from_file_location('dn',D+'/bones.py'); mo=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(mo)
    a=bpy.data.armatures.new('rig'); ao=link(bpy.data.objects.new('RIG',a)); ao.parent=E; bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
    for n,h,t,p in mo.BONES:
        b=a.edit_bones.new(n); b.head=h; b.tail=t
        if p: b.parent=a.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return ao,[b[0] for b in mo.BONES]
def weights(o,W,names,ao):                       # one call per bone and weight step, never one per point
    for i,n in enumerate(names):
        g=o.vertex_groups.new(name=n); q=np.rint(W[:,i]*64).astype(int); order=np.argsort(q,kind='stable'); qs=q[order]; cut=np.flatnonzero(np.diff(qs))+1
        for part in np.split(order,cut):
            if q[part[0]]: g.add(part.tolist(),q[part[0]]/64,'REPLACE')
    m=o.modifiers.new('rig','ARMATURE'); m.object=ao
def stick(o,ao,bone):                            # hang an object on a bone and keep it where it is
    b=ao.data.bones[bone]; o.parent=ao; o.parent_type='BONE'; o.parent_bone=bone; o.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted()
def turn(ao,bone,rx=0,ry=0,rz=0):                # degrees, about the dino's own axes: ry + leans forward/down, rz + turns left, rx + tips to his left
    pb=ao.pose.bones[bone]; M=ao.data.bones[bone].matrix_local.to_3x3(); pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(M.inverted()@Euler((math.radians(rx),math.radians(ry),math.radians(rz)),'XYZ').to_matrix()@M).to_quaternion(); return pb
def make_dino(D):
    q=np.load(D+'/dino.npz'); E=link(bpy.data.objects.new('DINO',None)); H=link(bpy.data.objects.new('HEAD',None)); H.location=(.10,0,3.98); sk=clay(vcol('skin',.62)); r={}
    for k in('','j'):
        me=raw('dino'+k,q[k+'v'],q[k+'t']); a=me.attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[q[k+'c'],np.ones(len(q[k+'c']))].astype('f4').ravel()); o=add(me,sk,'dino'+k,E if k=='' else None); s=o.modifiers.new('s','SMOOTH'); s.iterations=2; r['skin'+k]=o
    wh=mat('eye',(.86,.84,.78),.10); bk=mat('pupil',(.012,.010,.012),.04); ir=mat('iris',(.16,.070,.020),.2); lid=clay(mat('lid',(.42,.125,.070),.62)); br=clay(mat('brow',(.20,.055,.060),.62)); iv=mat('ivory',(.86,.80,.66),.35); tg=clay(mat('tongue',(.62,.16,.17),.45))
    R=.152; TE=link(bpy.data.objects.new('TEETH',None)); TE.parent=H; r['teeth']=TE
    for s in(-1,1):
        P=link(bpy.data.objects.new(f'EYE{s}',None)); P.parent=H; P.location=(.515,s*.268,.375); sph(R,(0,0,0),wh,P); G=link(bpy.data.objects.new(f'GAZE{s}',None)); G.parent=P; G.rotation_mode='QUATERNION'
        sph(.088,(R-.066,0,0),ir,G,32,16); sph(.060,(R-.030,0,0),bk,G,32,16); r['gaze',s]=G
        for nm,sg in(('up',1),('lo',-1)):          # eyelids: half shells that turn about the eye's side axis
            seg,ring=48,14; rr=R*1.055; v=[(rr*math.sin(math.pi/2*j/ring)*math.cos(2*math.pi*i/seg),rr*math.sin(math.pi/2*j/ring)*math.sin(2*math.pi*i/seg),sg*rr*math.cos(math.pi/2*j/ring)) for j in range(ring+1) for i in range(seg)]; f=[(j*seg+i,(j+1)*seg+i,(j+1)*seg+(i+1)%seg,j*seg+(i+1)%seg) for j in range(ring) for i in range(seg)]
            L=add(raw('lid',v,f),lid,'lid',P); L.rotation_mode='XYZ'; so=L.modifiers.new('t','SOLIDIFY'); so.thickness=.010; r['lid',nm,s]=L
        B=link(bpy.data.objects.new(f'BROW{s}',None)); B.parent=H; B.location=(.50,s*.275,.535); capsule((-.13,s*.05,0),(.19,-s*.045,-.01),.058,.045,br,B); r['brow',s]=B
        for i in range(7):                          # small teeth over the lower lip
            u=i/6; x=.50+.70*u; yy=(.335+(.240-.335)*((x-.42)/.78))-.030-(.05 if i==6 else 0); capsule((x,s*yy,-.075-.030*min(1,max(0,(x-.45)/.75))),(x+.004,s*yy,-.150-.030*min(1,max(0,(x-.45)/.75))),.026,.007,iv,TE,'tooth',12,4)
    JP=link(bpy.data.objects.new('JAW',None)); JP.parent=H; JP.location=(.10,0,-.10); r['skinj'].parent=JP; r['skinj'].location=(-.20,0,-3.88); r['jaw']=JP
    T=link(bpy.data.objects.new('TONGUE',None)); T.parent=H; T.location=(.66,.22,-.125); capsule((0,0,0),(.035,.135,-.045),.052,.040,tg,T,'tonguetip'); r['tongue']=T
    ao,names=bones(D,E); weights(r['skin'],q['w'],names,ao); r['skin'].modifiers.move(1,0); stick(H,ao,'head'); r['rig']=ao; r['E']=E; r['H']=H; return r
def smilekeys(r):                                # mouth corners up and back, same push on lip and jaw
    for k in('skin','skinj'):
        o=r[k]; me=o.data; n=len(me.vertices); v=np.empty(n*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); q=v-np.array((.10,0,3.98)); sg=np.sign(q[:,1]); w_=np.zeros(n); 
        w_=np.exp(-(((q[:,0]-.26)/.24)**2+((np.abs(q[:,1])-.33)/.17)**2+((q[:,2]+.055)/.13)**2)); o.shape_key_add(name='Basis'); s_=o.shape_key_add(name='smile'); c_=v+np.c_[-.045*w_,sg*.022*w_,.105*w_]; s_.data.foreach_set('co',c_.astype('f4').ravel()); r['key'+k]=s_
def eyes(r,target):                              # both eyes aim at a point in the world, kept inside a natural range
    for s in(-1,1):
        G=r['gaze',s]; P_=G.parent; d_=(P_.matrix_world.inverted()@Vector(target)); a=max(.26 if s>0 else -.30,min(.55,math.atan2(d_.y,d_.x))); b=max(-.27,min(.30,math.atan2(d_.z,math.hypot(d_.x,d_.y)))); G.rotation_quaternion=Euler((0,-b,a)).to_quaternion()
def look(r,yaw=0,pitch=0,up=.25,lo=.0,bh=0,bt=0,jaw=0):   # up/lo: 0 open .. 1 shut
    for s in(-1,1):
        r['gaze',s].rotation_quaternion=Euler((0,-pitch,yaw+s*.18)).to_quaternion(); r['lid','up',s].rotation_euler=(0,math.radians(-52+up*92),s*.35); r['lid','lo',s].rotation_euler=(0,math.radians(48-lo*70),s*.35); r['brow',s].location.z=.56+bh; r['brow',s].rotation_euler=(-s*bt,0,0)
        r['brow',s].rotation_euler=(0,bt,0)
    r['jaw'].rotation_euler=(0,math.radians(jaw),0)
