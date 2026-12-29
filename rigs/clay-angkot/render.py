"""Quick pictures. blender -b --factory-startup --python-exit-code 1 -P render.py -- OUTDIR EEVEE|CYCLES PERCENT name:t,...  (t in real seconds)"""
import bpy, sys, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import camlight as C, scene as S, people, timeline as T

out, engine, pct, ts = sys.argv[sys.argv.index('--') + 1:][:4]
sc = S.Scene()
C.setup(engine, int(pct), 48 if engine == 'CYCLES' else 32)
for item in ts.split(','):
    name, _, v = item.rpartition(':'); t = float(v)
    name = name or 'f%04d' % round(t * T.FPS)
    t0 = time.time(); people.REACH.clear(); sc.apply(t)
    bpy.context.scene.render.filepath = str(Path(out) / (name + '.png'))
    bpy.ops.render.render(write_still=True)
    proj = lambda P: tuple(round(v) for v in T.project(t, P)[:2])
    info = dict(MAS=proj(T.mas(t)['head']), BAPAK=proj(T.bapak(t)['head']), AYAM=proj(T.ayam(t)['head']),
                board=proj((T.board_at(t)[0], T.board_y(t), T.board_at(t)[1])), reach=[r for r in people.REACH if r[2] > .98])
    print('@@', name, round(t, 2), 'sec', round(time.time() - t0, 1), json.dumps(info), flush=True)
