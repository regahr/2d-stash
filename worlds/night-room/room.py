"""The night room: a small bedroom with a desk, a warm lamp and a city behind the window. Made only from code.
blender -b --factory-startup -P room.py -- OUT.png [VIEW LIGHT WIDTH HEIGHT SAMPLES]   VIEW: window desk top   LIGHT: night morning
No people, no laptop, no phone: put your own things on the desk. CC BY 4.0, regahr, 2d-stash."""
import bpy,sys,os,math,numpy as np
from mathutils import Vector,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
A_=sys.argv[sys.argv.index('--')+1:]; OUT=os.path.abspath(A_[0]); VIEW=A_[1] if len(A_)>1 else 'window'; LIGHT=A_[2] if len(A_)>2 else 'night'; W_,H_,SPP=[int(x) for x in A_[3:6]] if len(A_)>5 else (720,1280,64)
def mat(name,col,rough=.6,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def emis(name,col,s):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=s; o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); return m
def add(me,m,name='o',smooth=True):
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    return o
def raw(name,v,f): me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); me.update(); return me
def box(c,s,m,bev=.0,seg=4,name='box'):
    x,y,z=[q/2 for q in s]; v=np.array([[a*x,b*y,d*z] for a in(-1,1) for b in(-1,1) for d in(-1,1)]); f=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
    o=add(raw(name,v,f),m,name,False); o.location=c
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; o.data.shade_smooth()
    return o
# ---- room: you sit on the bed, the desk and the window are in front of you
wall=mat('wall',(.26,.265,.28),.9); wood=mat('wood',(.20,.095,.045),.5); cloth=mat('blanket',(.30,.33,.40),.95,Sheen_Weight=.3); WY=3.1
for c,s in (((-1.35,WY,0),(1.5,.1,3.4)),((.95,WY,0),(1.5,.1,3.4)),((-.2,WY,-.76),(.8,.1,1.86)),((-.2,WY,1.44),(.8,.1,.54))): box(c,s,wall)
box((-1.7,1.5,0),(.1,4,3.6),wall); box((2.1,1.5,0),(.1,4,3.6),wall); box((.2,1.5,1.72),(4,4,.1),wall); box((.2,1.5,-1.25),(4,4,.1),mat('floor',(.16,.13,.11),.4))
fr=mat('frame',(.10,.085,.075),.5)
for c,s in (((-.6,WY-.03,.67),(.05,.12,1.0)),((.2,WY-.03,.67),(.05,.12,1.0)),((-.2,WY-.03,.67),(.035,.08,1.0)),((-.2,WY-.03,.2),(.85,.14,.05)),((-.2,WY-.03,1.15),(.85,.12,.05))): box(c,s,fr)
box((-.2,WY+2.5,1.2),(9,.05,6),emis('sky',(.03,.06,.15),1.0)); g=np.random.default_rng(3)
for i in range(46):
    x,z=g.uniform(-1.6,1.0),g.uniform(-.1,1.05)**1.0; box((x,WY+2.3,z),(.035,.01,.045),emis(f'c{i}',[(1,.62,.28),(1,.8,.5),(.6,.8,1)][g.integers(3)],float(g.uniform(2,9))))
box((.62,2.65,-.42),(1.15,.6,.05),wood,.008); [box((x,y,-.85),(.05,.05,.8),wood) for x in(.1,1.14) for y in(2.4,2.9)]
def lathe(prof,c,m,n=48):
    v=np.array([[r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z] for r,z in prof for i in range(n)]); f=np.array([[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(len(prof)-1) for i in range(n)]); o=add(raw('l',v,f),m,'lathe'); o.location=c; return o
LP=(.66,2.6,-.395); lathe([(0,0),(.085,0),(.085,.018),(.02,.035),(.013,.05),(.013,.30),(0,.30)],LP,wood); sh=mat('shade',(.85,.62,.36),.9); sh.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=0
b=sh.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.55,.20,1); b.inputs['Emission Strength'].default_value=3.2; lathe([(.15,.27),(.095,.47)],LP,sh)
def light(kind,loc,e,col,size=.1,to=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc
    if kind=='AREA': l.size=size
    if kind=='POINT': l.shadow_soft_size=size
    if to is not None: o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y')
    return o
light('POINT',(LP[0],LP[1],LP[2]+.38),16,(1,.60,.28),.05)
light('AREA',(-.2,WY+.6,1.3),30,(.40,.55,1),.9,(0,.8,-.5))
# blanket over his knees
n=170; X,Y=np.meshgrid(np.linspace(-1.1,1.1,n),np.linspace(.45,2.0,n)); r=np.random.default_rng(5)
Z=-.62+.27*np.exp(-((X+.20)/.17)**2-((Y-1.12)/.30)**2)+.25*np.exp(-((X-.21)/.17)**2-((Y-1.20)/.32)**2)
for i in range(26): a=r.uniform(0,6.28); f=r.uniform(6,26); Z+=.045/f**.62*np.abs(np.sin((X*math.cos(a)+Y*math.sin(a))*f+r.uniform(0,6)+1.2*np.sin(3*X+2*Y+i)))
Z-=.5*np.clip(np.abs(X)-.62,0,1)
f=np.array([[j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i] for j in range(n-1) for i in range(n-1)]); add(raw('bl',np.stack([X,Y,Z],-1).reshape(-1,3),f),cloth,'blanket')
# ---- blank paper notes on the wall above the desk. More notes, more days gone by
def notes(n):
    r=np.random.default_rng(11); cols=[(.85,.70,.22),(.80,.42,.36),(.42,.66,.52),(.45,.58,.80),(.82,.78,.66)]; P=[(.315+.118*i,-.10+.118*j) for j in range(6) for i in range(5)]; r.shuffle(P)
    for x,z in P[:n]: o=box((x+r.normal(0,.008),WY-.056,z+r.normal(0,.008)),(.10,.002,.10),mat('note',cols[r.integers(5)],.9),name='note'); o.rotation_euler=(0,r.normal(0,.07),0)
if VIEW!='window': notes(12)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'].inputs; bg[0].default_value=(.02,.03,.055,1); bg[1].default_value=.6
if LIGHT=='morning':                               # same room, lamp off, sun in the window
    e_=bpy.data.materials['sky'].node_tree.nodes['Emission'].inputs; e_[0].default_value=(.62,.80,1,1); e_[1].default_value=2.6; bg[0].default_value=(.55,.65,.8,1); bg[1].default_value=.7
    for o in list(bpy.data.objects):
        if o.data and getattr(o.data,'materials',None) and o.data.materials[0].name[0]=='c' and o.data.materials[0].name[1:].isdigit(): o.hide_render=True
        if o.type=='LIGHT' and o.data.type=='POINT': o.data.energy=0
    bpy.data.materials['shade'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.05
    light('AREA',(-.2,WY-.12,.67),60,(1,.90,.76),.9,(.15,1.2,-.6)); light('POINT',(.1,.4,1.3),6,(1,.95,.88),.6)
def setup(w_,h_,spp):
    p=bpy.context.preferences.addons['cycles'].preferences; k=os.environ.get('CYCLES_DEVICE') or ('METAL' if sys.platform=='darwin' else 'CUDA'); p.compute_device_type=k; p.get_devices()
    for q in p.devices: q.use=q.type==k
    sc.render.engine='CYCLES'; sc.cycles.device='GPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.max_bounces=6; sc.cycles.sample_clamp_indirect=4
    sc.render.resolution_x,sc.render.resolution_y=w_,h_; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
setup(W_,H_,SPP); loc,to,fov=dict(window=((0,-.03,.03),(-.02,3,.20),58),desk=((.36,1.62,.16),(.44,2.75,-.12),62),top=((.45,2.10,.62),(.47,2.62,-.40),50))[VIEW]
c=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',c); sc.collection.objects.link(co); sc.camera=co; co.location=loc; co.rotation_mode='QUATERNION'; co.rotation_quaternion=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); c.sensor_fit='VERTICAL'; c.angle=math.radians(fov if H_>=W_ else fov*.72); c.clip_start=.01
if __name__=='__main__' and OUT.endswith('.png'): sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
