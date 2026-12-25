"""Turn the code-built film scene into clean GLB files. blender -b --factory-startup --python-exit-code 1 -P export_glb.py -- . OUTDIR
Big skins are thinned, clay bumps and haze are left out (glTF cannot carry them), colours stay as vertex colours."""
import sys,os,math
A=sys.argv[sys.argv.index('--')+1:]; KIT,OUT=map(os.path.abspath,A[:2]); os.makedirs(OUT,exist_ok=True)
exec(compile(open(KIT+'/scene.py').read().replace('__file__',repr(KIT+'/scene.py')),'scene','exec'))
apply(0.0)
for o in bpy.data.objects: o.hide_viewport=False; o.hide_render=False
VL.update()
# ---- clean materials: colour, roughness, metal, glow
CLEAN={}
def clean(m):
    if m is None: return None
    if m.name in CLEAN: return CLEAN[m.name]
    c=bpy.data.materials.new('x_'+m.name); c.use_nodes=True; b=c.node_tree.nodes['Principled BSDF']; N=m.node_tree.nodes if m.use_nodes else []
    p=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None); e=next((n for n in N if n.type=='EMISSION' and n.name!='hazecol'),None)
    if p:
        for k in('Base Color','Roughness','Metallic'): b.inputs[k].default_value=p.inputs[k].default_value
        if any(n.type=='ATTRIBUTE' and n.attribute_name=='col' for n in N):
            q=c.node_tree.nodes.new('ShaderNodeVertexColor'); q.layer_name='col'; c.node_tree.links.new(q.outputs[0],b.inputs['Base Color'])
        if m.name=='flag': b.inputs['Base Color'].default_value=(.86,.84,.78,1)       # plain flag: the brand mark stays out
    elif e: b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=e.inputs[0].default_value; b.inputs['Emission Strength'].default_value=min(5,e.inputs[1].default_value)
    CLEAN[m.name]=c; return c
def frozen(o,ratio=1.):                                                    # the finished shape of an object (its own space), without bones
    for m in o.modifiers:
        if m.type=='ARMATURE': m.show_viewport=False
    d=None
    if ratio<1: d=o.modifiers.new('thin','DECIMATE'); d.ratio=ratio
    if o.type in('FONT','CURVE'): o.data.resolution_u=min(o.data.resolution_u,3)
    VL.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.name=o.name; return me
def tidy(o,target=9000):
    n=len(o.data.polygons) if o.type=='MESH' else 0
    arm=next((m.object for m in o.modifiers if m.type=='ARMATURE'),None); vg=[v.name for v in o.vertex_groups]
    if o.type=='MESH' and o.data.shape_keys: o.shape_key_clear()
    me=frozen(o,min(1.,target/n) if n else 1.); mats=[clean(m) for m in me.materials]; me.materials.clear(); [me.materials.append(m) for m in mats]
    if o.type=='MESH': o.modifiers.clear(); o.data=me; q=o
    else:
        q=link(bpy.data.objects.new(o.name+'_m',me)); q.parent=o.parent; q.parent_type=o.parent_type; q.parent_bone=o.parent_bone; q.matrix_parent_inverse=o.matrix_parent_inverse; q.matrix_basis=o.matrix_basis; bpy.data.objects.remove(o)
    if arm: a=q.modifiers.new('rig','ARMATURE'); a.object=arm; assert [v.name for v in q.vertex_groups]==vg
    return q
def rest(o):                                                               # stand at the origin, facing +x
    o.parent=None; o.matrix_world=Matrix.Identity(4)
def save(name,roots,cap=None):
    # many small parts on one joint become one mesh, so each joint has one node to turn
    objs=[q for r_ in roots for q in tree(r_)]; big={}
    done=[tidy(q,(cap or {}).get(q.name,9000)) if q.type in('MESH','FONT','CURVE') else q for q in objs]
    VL.update(); groups={}
    for q in done:
        if q.type=='MESH' and not q.modifiers: groups.setdefault((q.parent.name if q.parent else '',q.parent_bone),[]).append(q)
    for (p,_b),L in groups.items():
        if len(L)<2 or any(c.children for c in L): continue
        bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in L]; bpy.context.view_layer.objects.active=L[0]
        for q in L: q.data=q.data.copy() if q.data.users>1 else q.data
        bpy.ops.object.join(); L[0].name=(p or name)+'_mesh'
    keep=[q for r_ in roots for q in r_.children_recursive]+list(roots); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in keep]
    f=f'{OUT}/{name}.glb'; bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_apply=False,export_animations=False,export_skins=True,export_morph=True,export_vertex_color='MATERIAL',export_all_vertex_colors=False,export_yup=True,export_cameras=False,export_lights=False)
    for q in keep: q.name='done_'+q.name          # free the names, so the next figure's joints get no .001
    tri=sum(len(q.data.loop_triangles) or (q.data.calc_loop_triangles() or len(q.data.loop_triangles)) for q in keep if q.type=='MESH'); print('@@ saved',name,f'{os.path.getsize(f)/1e6:.2f} MB','triangles',tri,'nodes',len(keep),'bones',[len(q.data.bones) for q in keep if q.type=='ARMATURE'],flush=True)
# ---- props first (they leave their owners)
def setdown(o,loc=(0,0,0),rot=(0,0,0)): rest(o); o.location=loc; o.rotation_mode='XYZ'; o.rotation_euler=rot
bpy.data.objects.remove(CORD)
# T-rex: calm pose, badge kept, desk goes to the park
for b in RIG.pose.bones: b.matrix_basis=Matrix.Identity(4)
r['jaw'].rotation_euler=(0,0,0); r['smileline'].data.bevel_depth=0; bpy.data.objects.remove(r['smileline']); BP.rotation_euler=(0,0,0)
for s in(-1,1): r['lid','up',s].rotation_euler=(0,math.radians(-30),s*.30); r['lid','lo',s].rotation_euler=(0,math.radians(45),s*.30); r['gaze',s].rotation_quaternion=(1,0,0,0); r['brow',s].rotation_euler=(0,0,0); r['brow',s].location.z=.56
r['tongue'].scale=(1,1,1); bpy.data.objects.remove(r['tongue'].children[0]); bpy.data.objects.remove(r['tongue'])
VL.update(); mw=DK.matrix_world.copy(); DK.parent=None; DK.matrix_world=mw; rest(E); VL.update()
save('t-rex',[E],{'dino':30000,'dinoj':6000})
# long-neck: head on the last neck bone
for b in LR.pose.bones: b.matrix_basis=Matrix.Identity(4)
for o in(LUMP,LBG): [bpy.data.objects.remove(q) for q in tree(o)[::-1]]
rest(LNROOT); VL.update(); tip=NK[6]; LH.parent=LR; LH.parent_type='BONE'; LH.parent_bone='n5'; VL.update(); LH.matrix_world=Matrix.Translation(tip)@Euler((0,math.radians(12),0)).to_matrix().to_4x4(); LJ.rotation_euler=(0,0,0)
look_at(LEY,LH.matrix_world@Vector((9,0,0)),.25,.1); VL.update(); save('long-neck',[LNROOT],{'lnbody':24000,'lnhead':14000,'lnjaw':4000})
# raptor, hatchling in its egg
setdown(RP); RH.rotation_euler=(0,0,0); RJ.rotation_euler=(0,0,0); ARMS.location=(.34,-.40,2.74); CARD.rotation_euler=(0,0,math.radians(78)); VL.update(); look_at(REY,RH.matrix_world@Vector((9,0,0)),.2,.1); save('raptor',[RP],{'rphead':16000,'rpjaw':4000})
for q in(EG,BB,*HND): q.parent=None
setdown(EG); setdown(BB,(0,0,.62)); BJ.rotation_euler=(0,0,0); CAP.location=(0,.95,-.30); CAP.rotation_euler=(0,math.radians(20),0)
for h_,s in zip(HND,(-1,1)): setdown(h_,(.36,s*.26,.36),(0,0,math.radians(90)))
VL.update(); look_at(BEY,BB.matrix_world@Vector((9,0,0)),.1,0); save('hatchling',[EG,BB,*HND],{'bbhead':12000})
# the three visitors: standing, arms down; hands join the wrists
KEEPH={('binocs',1):'knob',('binocs',-1):'rail',('app',1):'rail',('app',-1):'rail',('flag',1):'rail',('flag',-1):'pole'}
NAMES=dict(binocs='girl',app='guy',flag='topknot')
for w_,(R_,H_,_) in PPL.items():
    for (w,k,s),(o,_w) in HSH.items():
        if w!=w_: continue
        if k!=KEEPH[w_,s]: [bpy.data.objects.remove(q) for q in tree(o)[::-1]]
    setdown(R_); H_.rotation_euler=(0,0,0); VL.update()
    for q in [c for c in R_.children if c.name.split('.')[0] in('BINO','FLAG')]: q.parent=None
    for s in(1,-1):
        k=KEEPH[w_,s]; o,w=HSH[w_,k,s]; S_,E_,L1,L2=AR[w_][s]
        reach(AR[w_][s],(.10,s*.27,.90),(-.4,s*.5,-.2)); VL.update(); q=frame3((0,-s,0),(.12,0,-1)); wr=E_.matrix_world@Vector((L2,0,0)); o.location=wr-q@w; o.rotation_quaternion=q; VL.update(); mw=o.matrix_world.copy(); o.parent=E_; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_world=mw; o.name='HAND_'+('L' if s>0 else 'R'); S_.name='SHOULDER_'+('L' if s>0 else 'R'); E_.name='ELBOW_'+('L' if s>0 else 'R')
    VL.update(); save('visitor-'+NAMES[w_],[R_],{q.name:7000 for q in tree(R_)})
# props
setdown(PH); setdown(HS,(0,.0,.285)); save('desk-phone',[PH,HS])
setdown(CV); save('cv',[CV])
# the cart, empty
setdown(CART); BOB.location=(0,0,0); BOB.rotation_euler=(0,0,0); LEVER.rotation_euler=(0,0,0); LANT.rotation_euler=(0,0,0); VL.update(); save('tour-cart',[CART])
# the park: everything still standing in the scene that does not move about
gone={o.name for o in(MET,TAIL,PHN,RINGS,FL,BN)}
for n in list(gone): [bpy.data.objects.remove(q) for q in tree(bpy.data.objects[n])[::-1]]
SAVED={q.name for x in(E,LNROOT,RP,EG,BB,*HND,P1,P2,P3,PH,HS,CV,CART) for q in tree(x)}
for z_ in(SIGN1,SIGN2,SIGN3): z_.location=(0,0,0)
plants=[o for o in bpy.data.objects if o.type=='MESH' and o.name not in SAVED and o.data.name.split('.')[0] in KINDS]; seen={}
for o in plants:                                                           # 30 plant shapes, many copies: the file stores each shape once
    if o.data.name not in seen: seen[o.data.name]=True; m=[clean(q) for q in o.data.materials]; o.data.materials.clear(); [o.data.materials.append(q) for q in m]
pl={o.name for o in plants}; rest_=[o for o in bpy.data.objects if o.name not in SAVED and o.name not in pl and o.type in('MESH','FONT','CURVE')]
print('@@ park parts',len(rest_),'plants',len(plants),'shapes',len(seen),flush=True)
new=[tidy(o,12000) for o in rest_]; VL.update()
bym={}
for o in new: bym.setdefault(o.data.materials[0].name if o.data.materials else '',[]).append(o)
for k,L in bym.items():
    for o in L: mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
for k,L in bym.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; VL.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    L[0].name='park_'+k[2:]
keep=[o for o in bpy.data.objects if o.type=='MESH' and o.name not in SAVED]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in keep]
f=OUT+'/hr-park.glb'; bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_animations=False,export_yup=True,export_vertex_color='MATERIAL',export_all_vertex_colors=False,export_cameras=False,export_lights=False); print('@@ saved hr-park',f'{os.path.getsize(f)/1e6:.2f} MB','nodes',len(keep),flush=True)
