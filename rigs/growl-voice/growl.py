"""A real voice with a funny growl, for animal characters.   python3 growl.py plan.json outdir     python3 growl.py   = a test with plain tones
Each line = the growl first, a bit quieter, then the words with a little of the same growl under them. Needs numpy and ffmpeg."""
import json,os,subprocess,sys
import numpy as np
SR=48000
def run(args,data=None): return subprocess.run(['ffmpeg','-v','error','-y',*args],input=data,capture_output=True,check=True).stdout
RAW=['-f','f32le','-ar',str(SR),'-ac','2']
def load(path,af='anull'): return np.frombuffer(run(['-i',path,'-af',af,*RAW,'-']),'f4').reshape(-1,2).astype(float)
def save(path,x): os.makedirs(os.path.dirname(path) or '.',exist_ok=True); run([*RAW,'-i','-','-c:a','pcm_s24le',path],x.astype('f4').tobytes())
def effect(x,af): return np.frombuffer(run([*RAW,'-i','-','-af',af,*RAW,'-'],x.astype('f4').tobytes()),'f4').reshape(-1,2).astype(float)
def pitch(x,p): return x if p==1 else effect(x,f'asetrate={int(SR*p)},aresample={SR},atempo={1/p:.5f}')          # same speed, other height
def level(x,db): return x*10**(db/20)/max(1e-6,np.sqrt((x**2).mean()))
def fade(x,a,b):
    x=x.copy(); i,j=min(len(x),int(a*SR)),min(len(x),int(b*SR)); x[:i]*=np.linspace(0,1,i)[:,None]; x[len(x)-j:]*=np.linspace(1,0,j)[:,None]; return x
def cut(x,span): return x[int(span[0]*SR):int(span[1]*SR)]

def line(take,growl,words,height=1.,speed=1.,lead=.55,lead_db=-21,words_db=-17,under_db=-26,far=False):
    """growl, words: (from, to) seconds in the take. Returns the sound and how many seconds of growl come before the first word."""
    g=pitch(cut(take,growl),height); w=pitch(cut(take,words),height)
    if not len(g) or not len(w): raise ValueError(f'growl {growl} or words {words} lie outside the take')
    if speed!=1: w=effect(w,f'atempo={speed}')
    w=level(fade(w,.01,.05),words_db); n=min(int(lead*SR),len(g)); first=level(fade(g[len(g)-n:],.08,.06),lead_db)
    k=int(.05*SR); loud=np.convolve(np.abs(w).mean(1),np.ones(k)/k,'same'); loud/=max(1e-9,loud.max())            # the growl follows the words
    loop=np.r_[g,g[::-1]]; under=np.tile(loop,(len(w)//len(loop)+1,1))[:len(w)]
    y=np.r_[first,w+level(under,under_db)*loud[:,None]*1.4]
    if far:                                                               # shouted from a distance: two echoes
        z=np.zeros((len(y)+int(.4*SR),2)); z[:len(y)]=y
        for q,gain in ((.13,.28),(.27,.13)): i=int(q*SR); z[i:i+len(y)]+=y*gain
        y=z
    return y,n/SR

def build(plan,out,base='.'):
    take=load(os.path.join(base,plan['take']),plan.get('tone','anull')); report=[]
    for l in plan['lines']:
        l=dict(l); name,at=l.pop('name'),l.pop('word_at',None); y,lead=line(take,**l); save(os.path.join(out,name+'.wav'),y)
        report.append((name,round(lead,3),None if at is None else round(at-lead,3)))
    return report                                                         # name, growl seconds, where to start the file

def test():
    t=np.arange(int(3*SR))/SR; x=np.where(t<1,.3*np.sign(np.sin(2*np.pi*55*t)),np.where(t>1.2,.3*np.sin(2*np.pi*220*t),0)); x=np.stack([x,x],1)
    y,lead=line(x,(0,1),(1.2,2.8)); assert abs(lead-.55)<.001 and abs(len(y)/SR-2.15)<.01
    db=lambda a:20*np.log10(np.sqrt((a**2).mean())); assert db(y[:int(.55*SR)])<db(y[int(.55*SR):])-2
    q,_=line(x,(0,1),(1.2,2.8),speed=1.13); assert len(q)<len(y)
    h,_=line(x,(0,1),(1.2,2.8),height=1.17); assert abs(len(h)-len(y))<.06*SR
    s=h[int(.8*SR):int(1.8*SR),0]; f=np.argmax(np.abs(np.fft.rfft(s)))/(len(s)/SR); assert abs(f-220*1.17)<4,f
    assert np.isfinite(y).all() and np.abs(y).max()<1; print('growl.py: test ok')
if __name__=='__main__':
    if len(sys.argv)<3: test()
    else:
        for name,lead,start in build(json.load(open(sys.argv[1])),sys.argv[2],os.path.dirname(os.path.abspath(sys.argv[1]))): print(name,'growl',lead,'s','' if start is None else f'start the file at {start} s')
