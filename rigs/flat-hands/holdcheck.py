"""python3 holdcheck.py : one picture per hold -> work/holds.jpg"""
import json,subprocess,shutil
from pathlib import Path
import film
from timeline import *
T=[.5,tT1+.8,tI+.2,tI+1.2,tT2+.6,tT2+1.3,tP-.05,tP+1.35,tP+1.8,tN+.3,tNE+.35,tNE+.78,tNE+.95,tO+.8,tK+.7,tK+1.0,tJ+.95,tNH-.5,tNH+.5,tM+.8,tLH+.3,tT3+.6]
fr=[round(t*FPS) for t in T]
for i in fr: Path(f'work/svg/f{i:04d}.svg').write_text(film.svg(i/FPS))
Path('work/pick.json').write_text(json.dumps(fr)); shutil.rmtree('work/pick',ignore_errors=True)
subprocess.run(['node','render.mjs','1','work/pick.json','work/pick'],check=True)
for n,i in enumerate(fr): shutil.move(f'work/pick/f{i:04d}.jpg',f'work/pick/h{n:02d}.jpg')
subprocess.run(['ffmpeg','-y','-v','error','-i','work/pick/h%02d.jpg','-vf','crop=1000:520:80:860,scale=660:-1,tile=3x8:padding=6','-frames:v','1','-q:v','3','work/holds.jpg'],check=True)
