"""One sound track for a short film, from a plain JSON plan: python3 mix.py plan.json out.wav [film.mp4 out.mp4]
Needs ffmpeg and Python 3, no packages. How to write a plan: README.md. CC BY 4.0, regahr, 2d-stash."""
import json,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
def ff(*a):
    p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-y',*map(str,a)],capture_output=True,text=True,timeout=300)
    if p.returncode:sys.exit(p.stderr[-1500:])
    return p.stderr
def loudness(f):return float(re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS',ff('-i',f,'-af','ebur128','-f','null','-'))[-1])
S='aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo'
ROOM={'music':-17,'effect':1,'voice':-9}   # how much of each goes into the shared room, dB. 'dry' sounds never do
def bus(path,cues,base,L):
    if not cues:return ff('-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',L,'-c:a','pcm_f32le',path)
    inp=[];F=[]
    for i,c in enumerate(cues):
        pan=c.get('pan',0);tone=c.get('tone') or 'anull';inp+=['-i',os.path.join(base,c['file'])]
        F.append(f"[{i}]{S},{tone},pan=stereo|c0={min(1,1-pan):.3f}*c0|c1={min(1,1+pan):.3f}*c1,volume={c.get('gain',0)}dB,adelay={round(c['at']*1000)}:all=1[o{i}]")
    F.append(''.join(f'[o{i}]' for i in range(len(cues)))+f'amix=inputs={len(cues)}:normalize=0:duration=longest,apad=whole_dur={L},atrim=0:{L}[x]')
    ff(*inp,'-filter_complex',';'.join(F),'-map','[x]','-c:a','pcm_f32le',path)
def dip_line(dips):   # each dip: from, to, how many dB down. Soft edges, so no clicks
    e='+'.join(f"(-{d})*min(1,max(0,min((t-{a})/0.08,({b}-t)/0.05)))" for a,b,d in dips)
    return f",asetnsamples=n=64,volume='pow(10,({e})/20)':eval=frame" if dips else ''
def mix(plan,base,out):
    L=plan['length'];T=tempfile.mkdtemp();p=lambda n:os.path.join(T,n+'.wav');by={k:[] for k in('music','effect','voice','dry','bed')}
    for c in plan['cues']:by[c['kind']].append(c)
    with ThreadPoolExecutor(4) as pool:list(pool.map(lambda k:bus(p(k),by[k],base,L),by))
    ff('-f','lavfi','-i','aevalsrc=random(0)*exp(-8*t)|random(1)*exp(-8*t):d=0.8:s=48000','-af','highpass=f=250,lowpass=f=4500','-c:a','pcm_f32le',p('room'))
    ff('-i',p('music'),'-i',p('effect'),'-i',p('voice'),'-i',p('dry'),'-i',p('bed'),'-i',p('room'),'-filter_complex',
     f"[0]anull{dip_line(plan.get('dips',[]))}[mu];[2]asplit=3[v][k0][vr];[k0]apad=pad_dur=3[key];[mu][key]sidechaincompress=threshold=0.04:ratio=2.5:attack=25:release=350,asplit[m][mr];[1]asplit[f][fr];"
     f"[mr]volume={ROOM['music']}dB[a];[fr]volume={ROOM['effect']}dB[b];[vr]volume={ROOM['voice']}dB[c];[a][b][c]amix=inputs=3:normalize=0[s];[s][5]afir=dry=1:wet=1:irnorm=2,volume=-10dB[wet];"
     f"[m][f][v][3][4][wet]amix=inputs=6:normalize=0:duration=longest,acompressor=threshold=0.18:ratio=2:attack=15:release=180,apad=whole_dur={L},atrim=0:{L}[x]",'-map','[x]','-c:a','pcm_f32le',p('raw'))
    goal=plan.get('loudness',-14);g=goal-loudness(p('raw'))
    for _ in range(3):   # louder until it reaches the goal, with a ceiling so nothing breaks up
        ff('-i',p('raw'),'-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.77:level=0:attack=2:release=60,aresample=48000','-c:a','pcm_s24le',out);g+=goal-loudness(out)
    print('loudness',loudness(out),'| parts',{k:loudness(p(k)) for k in by if by[k]})
if __name__=='__main__':
    if len(sys.argv) not in(3,5):sys.exit(__doc__)
    plan=json.load(open(sys.argv[1]));mix(plan,os.path.dirname(os.path.abspath(sys.argv[1])),sys.argv[2])
    if len(sys.argv)==5:ff('-i',sys.argv[3],'-i',sys.argv[2],'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t',plan['length'],'-movflags','+faststart',sys.argv[4])
