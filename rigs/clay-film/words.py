"""Pictures -> the finished film: words, soft corners, fine still grain, the flash, sound.
python words.py FRAMESDIR OUT.mp4 --font FONT [--wordfont CLAYFONT] [--audio mix.wav] [--width 1080] [--step K] [--label "text"]
--step K: the pictures are every K-th one (rough sketch); a missing picture repeats the nearest earlier one."""
import sys,os,glob,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.dont_write_bytecode=True
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import timeline as TL
a=sys.argv[1:]; SRC,OUT=a[0],a[1]
opt=lambda k,v=None: a[a.index(k)+1] if k in a else v
AUDIO=opt('--audio'); OW=int(opt('--width',1080)); LABEL=opt('--label')
W,H,FPS=1080,1920,TL.FPS; N=TL.N
FONT=opt('--font') or sys.exit('--font FILE is needed: a variable font with weights, for example Geist (SIL OFL)')
def font(px,wt): f=ImageFont.truetype(FONT,px); f.set_variation_by_axes([wt]); return f
E=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)))
# --wordfont FILE: another font for the words, sized to fill the same width, with a dark outline in place of the soft shadow (--plain keeps the shadow)
WF=opt('--wordfont'); OUTLINE=bool(WF) and '--plain' not in a; STILLS=opt('--stills')      # --stills 5.0,20.5: only these moments, as OUT_<t>.jpg
def wfont(px,wt,lines):
    g=font(px,wt)
    if not WF: return g
    want=max(g.getlength(l) for l in lines); f=ImageFont.truetype(WF,px); return ImageFont.truetype(WF,int(min(px*1.12,px*want*1.04/max(f.getlength(l) for l in lines))))
INK=np.array((0xF1,0xF2,0xF0),np.float32)/255
# ---- the words, ready as masks: each word of a line appears at its own time
def words(entry):
    text,times,t_out,x,y,size,style=entry[:7]; lines=text.split('|'); fo=wfont(size,760 if style=='shout' else 660,lines); out=[]; k=0; boxes=[]
    for li,line in enumerate(lines):
        parts=line.split(' '); width=fo.getlength(line); x0=x if x is not None else (W-width)/2; y0=y+li*int(size*1.05)
        for wi,w in enumerate(parts):
            prefix=' '.join(parts[:wi])+(' ' if wi else ''); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).text((x0+fo.getlength(prefix),y0),w,font=fo,fill=255); o=None
            if OUTLINE and style!='friend': o=Image.new('L',(W,H),0); ImageDraw.Draw(o).text((x0+fo.getlength(prefix),y0+5),w,font=fo,fill=255,stroke_width=max(9,size//9),stroke_fill=255); o=np.asarray(o,np.float32)[...,None]/255
            out.append((times[min(k,len(times)-1)],np.asarray(m,np.float32)[...,None]/255,o)); k+=1
        boxes.append((x0,y0,x0+width,y0+size*1.15))
    bx=(min(b[0] for b in boxes)-110,min(b[1] for b in boxes)-90,max(b[2] for b in boxes)+110,max(b[3] for b in boxes)+80)
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).ellipse(bx,fill=255); shade=np.asarray(sh.filter(ImageFilter.GaussianBlur(70)),np.float32)[...,None]/255*(0. if OUTLINE else .62)
    if style=='shout': shade=shade*np.clip(np.minimum(np.arange(W),W-1-np.arange(W))/260,0,1)[None,:,None]**1.5   # no hard edge when it is drawn small
    bub=None
    if style=='friend':                                                   # his own line: a white bubble with a tail to his head, unlike every dinosaur line
        k=2; m=Image.new('L',(W*k,H*k),0); d=ImageDraw.Draw(m); a,b,c,e=x-38,y-26,max(q[2] for q in boxes)+38,boxes[-1][3]+22; tx,ty=entry[7]
        d.rounded_rectangle((a*k,b*k,c*k,e*k),52*k,fill=255); d.polygon([(int(tx-95)*k,int(e-6)*k),(int(tx-5)*k,int(e-6)*k),(tx*k,ty*k)],fill=255); bub=np.asarray(m.resize((W,H),Image.LANCZOS),np.float32)[...,None]/255
    return dict(t0=times[0],t1=t_out,words=out,shade=shade,style=style,bub=bub,box=(x0,y,boxes[-1][2],boxes[-1][3]))
def grown(m,k,cx,cy):                                                     # a word mask scaled by k around (cx,cy)
    if k>=.995: return m
    im=Image.fromarray((m[...,0]*255+.5).astype('u1')); im=im.transform((W,H),Image.AFFINE,(1/k,0,cx-cx/k,0,1/k,cy-cy/k),Image.BICUBIC); return np.asarray(im,np.float32)[...,None]/255
TXT=[words(e) for e in TL.TEXT]
Y_,X_=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.18*np.clip(((X_/W-.5)*1.5)**2+((Y_/H-.5)*1.7)**2-.28,0,1))[...,None]
GR=np.random.default_rng(1).normal(0,.0075,(H,W,1)).astype(np.float32)
have=sorted(int(os.path.basename(p)[1:5]) for p in glob.glob(SRC+'/f????.png')); assert have,'no pictures in '+SRC
missing=N-len([f for f in have if f<N])
print('pictures missing (nearest earlier one repeats):',missing)
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']
if AUDIO: cmd+=['-i',AUDIO]
cmd+=['-vf',f'scale={OW}:-2:flags=lanczos,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-g','60','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart']
if AUDIO: cmd+=['-c:a','aac','-b:a','192k','-t',f'{N/FPS:.3f}']
cmd+=[OUT]; ff=None if STILLS else subprocess.Popen(cmd,stdin=subprocess.PIPE); SF={int(round(float(q)*FPS)):q for q in STILLS.split(',')} if STILLS else {}
j=have[0]; cache=(None,None); hs=set(have); lab=None
if LABEL:
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).text((40,40),LABEL,font=font(38,500),fill=255); lab=np.asarray(m,np.float32)[...,None]/255
for n in range(N):
    t=n/FPS
    if STILLS and n not in SF: continue
    if n in hs: j=n
    if cache[0]!=j: cache=(j,np.asarray(Image.open(f'{SRC}/f{j:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS),np.float32)/255*VG)
    f=cache[1]+GR
    for tx in TXT:
        if tx['t0']-.06<=t<tx['t1']:
            fade=1-E((t-(tx['t1']-.12))/.12); ink_=INK; k_=.55+.45*E((t-tx['t0']-.5)/(tx['t1']-tx['t0']-.9)) if tx['style']=='shout' else 1.
            if tx['bub'] is not None: q=tx['bub']*E((t-tx['t0']+.06)/.10)*fade; f=f*(1-q)+np.array((.985,.98,.96),np.float32)*q; ink_=np.array((.07,.075,.085),np.float32)
            else: f=f*(1-grown(tx['shade'],k_,540,380)*E((t-tx['t0']+.06)/.12)*fade)
            jit=(int(round(10*np.sin(t*61))),int(round(7*np.cos(t*47)))) if tx['style']=='shout' and t<tx['t0']+.55 else (0,0)
            for at,m,o in tx['words']:
                al=E((t-at)/.08)*fade
                if al>0:
                    if o is not None: o=grown(o,k_,540,380); k=(np.roll(o,jit,(1,0)) if jit!=(0,0) else o)*al*.92; f=f*(1-k)+np.array((.10,.085,.07),np.float32)*k
                    m=grown(m,k_,540,380)
                    k=(np.roll(m,jit,(1,0)) if jit!=(0,0) else m)*al; f=f*(1-k)+ink_*k
    fl=TL.flash(t)
    if fl>0: f=f*(1-fl)+fl*np.array((1.,.96,.88),np.float32)
    if lab is not None: f=f*(1-.75*lab)+INK*.75*lab
    if STILLS: Image.fromarray((np.clip(f,0,1)*255+.5).astype('u1')).save(f'{OUT}_{SF[n]}.jpg',quality=90); continue
    ff.stdin.write((np.clip(f,0,1)*255+.5).astype('u1').tobytes())
if STILLS: sys.exit(0)
ff.stdin.close(); assert ff.wait()==0; print('done',N,OUT)
