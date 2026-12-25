"""Draw chosen moments of the long film (stills, checks, the rough sketch). No motion blur.
blender -b --factory-startup --python-exit-code 1 -P render.py -- OUTDIR ENGINE(WB|EEVEE|CYCLES) PERCENT SAMPLES SPEC
SPEC = times in seconds "0.9,3.0"  or  frames "f0:930:1" (from:to:step). Files: OUTDIR/f0027.png. Finished files are skipped."""
import sys,os,time
A=sys.argv[sys.argv.index('--')+1:]; OUT,ENG,PCT,SPP,SPEC=os.path.abspath(A[0]),A[1],float(A[2]),int(A[3]),A[4]
D0=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(D0+'/scene.py').read().replace('__file__',repr(D0+'/scene.py')),'scene','exec'))
W,H=int(1080*PCT/100+.5),int(1920*PCT/100+.5)
if PCT==67: W,H=723,1286
settings(ENG,W,H,SPP); os.makedirs(OUT,exist_ok=True)
if SPEC.startswith('f'): a,b,s=map(int,SPEC[1:].split(':')); frames=list(range(a,b,s))
else: frames=[int(round(float(x)*30)) for x in SPEC.split(',')]
for f in frames:
    p=f'{OUT}/f{f:04d}.png'
    if os.path.exists(p): continue
    t1=time.time(); apply(f/30); sc.render.filepath=p[:-4]+'.part.png'; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'.part.png',p)
    print('@@',f,f'{time.time()-t1:.2f}s',flush=True)
print('@@ done',len(frames),flush=True)
