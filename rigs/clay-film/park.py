"""The park without anybody in it. CYCLES_DEVICE=METAL|CUDA blender -b --factory-startup --python-exit-code 1 -P park.py -- OUTDIR PERCENT SAMPLES
Four places: the desk clearing, the long-neck's corner, the hatchery, and the orange sky."""
import sys,os
A=sys.argv[sys.argv.index('--')+1:]; OUT,PCT,SPP=os.path.abspath(A[0]),float(A[1]),int(A[2]); D0=os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT,exist_ok=True)
exec(compile(open(D0+'/scene.py').read().replace('__file__',repr(D0+'/scene.py')),'scene','exec'))
settings('CYCLES',int(1080*PCT/100+.5),int(1920*PCT/100+.5),SPP)
for name,t in (('desk',1.0),('corner',13.6),('hatchery',18.0),('orange',29.6)):
    apply(t); mw=DK.matrix_world.copy(); DK.parent=None; DK.matrix_world=mw
    for o in(E,LNROOT,LH,LBG,LUMP,RP,EG,BB,*HND,CV,PHN,RINGS,CART): [setattr(q,'hide_render',True) for q in tree(o)]
    sc.render.filepath=f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
print('@@ done',flush=True)
