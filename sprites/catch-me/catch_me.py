"""The "Catch me" cast: a dad, his strict daughter, their pool. Every pose is drawn from numbers, so any frame can be made alone.
Python 3, no packages. Each function returns SVG markup. See README.md for the arguments and export.py for ready poses.
CC BY 4.0, regahr, 2d-stash."""
import math
INK='#1F2428';SKIN='#E9B68E';SHADE='#D69B70';NAVY='#34568B';RED='#E4644B';CAP='#F3C545';WATER='#7CC4D8';DEEP='#4FA3BF';TILE='#EAF3F2'
def P(d,fill='none',st=INK,w=4,x=''):return f'<path d="{d}" fill="{fill}" stroke="{st}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x}/>'
def C(x,y,r,f=SKIN,w=4,st=INK):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{st}" stroke-width="{w}"/>'
def El(x,y,a,b,f=SKIN,w=4,rot=0,st=INK):return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}" stroke="{st}" stroke-width="{w}" transform="rotate({rot} {x} {y})"/>'
def G(s,x=0,y=0,k=1,r=0,o=1):return f'<g transform="translate({x} {y}) rotate({r}) scale({k})" opacity="{o}">{s}</g>'
def N(name,s):return f'<g id="{name}">{s}</g>'
def limb(pts,w,col):
    d='M'+' L'.join(f'{x} {y}' for x,y in pts);return P(d,st=INK,w=w+7)+P(d,st=col,w=w)
def star(x,y,r=9):
    p=' '.join(f'{x+(r if i%2==0 else r*.45)*math.sin(i*math.pi/5):.1f},{y-(r if i%2==0 else r*.45)*math.cos(i*math.pi/5):.1f}' for i in range(10));return f'<polygon points="{p}" fill="#D4FF3F" stroke="{INK}" stroke-width="2"/>'
def flt(x,y,r=34,n=0,sq=.42):
    s=El(x,y+6,r,r*sq,'#C9503A')+El(x,y,r,r*sq,RED)
    for i in range(n):
        a=-math.pi/2+i*2*math.pi/max(n,3);s+=star(x+r*.5*math.cos(a),y+r*sq*.5*math.sin(a),r*.24)
    return s
def mouth(k,y=26):
    return {'tight':P(f'M-13 {y} Q-6 {y-5} 0 {y} T13 {y}',w=4),'smile':P(f'M-15 {y-4} Q0 {y+13} 15 {y-4}',w=4),'laugh':P(f'M-17 {y-7} Q0 {y-2} 17 {y-7} Q12 {y+17} 0 {y+17} Q-12 {y+17} -17 {y-7}Z','#7A2E2E',w=4)+P(f'M-12 {y-4} Q0 {y} 12 {y-4}',st='#fff',w=5),'oh':El(0,y+2,8,11,'#7A2E2E'),'flat':P(f'M-10 {y} L10 {y}',w=4),'blow':El(0,y+1,5,6,'#7A2E2E')}[k]
def dad(e='open',m='flat',brow=0,dx=0):
    s=El(-41,4,8,13,SHADE)+El(41,4,8,13,SHADE)
    s+=P('M-40 -20 C-42 20 -34 52 0 58 C34 52 42 20 40 -20 C38 -52 -38 -52 -40 -20Z',SKIN)
    s+=P('M-39 12 C-34 46 -16 57 0 58 C16 57 34 46 39 12 C33 22 26 14 14 13 Q0 9 -14 13 C-26 14 -33 22 -39 12Z','#8C6A55',w=0,x='opacity=".55"')
    s+=P('M-43 -10 C-50 -50 -22 -68 4 -64 C34 -66 50 -40 43 -10 C38 -24 30 -34 14 -36 C-6 -32 -28 -36 -36 -26Z','#3A2A22')
    s+=eyes(e,dx)
    for q in(-1,1):s+=P(f'M{q*30+dx} {-20+brow} L{q*10+dx} {-20-brow}',w=5.5)
    s+=P(f'M{dx} 2 q7 9 -1 11',w=3)+mouth(m)
    return s
NOW=[0]   # film time in seconds: drives blinking and swaying
TAIL=[0,0]   # the girl's pigtails: sway, lift
SUIT='#F08A5D';LIME='#D4FF3F';FLOOR=170;DECK=-46;EDGE=250   # water line is y=0
def eyes(kind,dx=0,g=19,sc=1):
    o=''
    for q in(-1,1):
        x=q*g+dx
        if kind=='shut':o+=P(f'M{x-10} -4 Q{x} 5 {x+10} -4',w=4)+P(f'M{x+q*12} -8 l{q*6} -4',w=2.5)+P(f'M{x+q*12} -1 l{q*6} 2',w=2.5)
        elif kind=='blink':o+=P(f'M{x-9} -2 Q{x} 3 {x+9} -2',w=4)
        elif kind=='happy':o+=P(f'M{x-10} 2 Q{x} -12 {x+10} 2',w=4.5)
        else:
            h={'open':9.5,'wide':13,'down':8}[kind];py={'open':0,'wide':0,'down':3}[kind];px=x+max(-4,min(4,dx*.4));o+=El(x,-3,9 if g<17 else 10,h,'#fff',3)+C(px,-3+py,5.2 if kind!='wide' else 4.2,INK,0)+C(px+1.8,-5+py,1.7,'#fff',0)
    return o
def blinks(e,seed):
    u=(NOW[0]+seed)%2.7
    return 'blink' if e in('open','down') and u<.13 else e
sm=lambda u:u*u*(3-2*u)
def kf(t,*k):
    if t<=k[0][0]:return k[0][1]
    for (a,v),(b,w) in zip(k,k[1:]):
        if t<=b:
            u=sm((t-a)/(b-a)) if b>a else 1
            return tuple(p+(q-p)*u for p,q in zip(v,w)) if isinstance(v,tuple) else v+(w-v)*u
    return k[-1][1]
def st(t,*k):
    r=k[0][1]
    for a,v in k:
        if t>=a:r=v
    return r
def ik(a,b,l1,l2,side):
    dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy) or .01;m=l1+l2-.5
    if d>m:b=(a[0]+dx*m/d,a[1]+dy*m/d);dx,dy=b[0]-a[0],b[1]-a[1];d=m
    c=(l1*l1-l2*l2+d*d)/(2*d);h=math.sqrt(max(0,l1*l1-c*c))*side
    return (a[0]+dx*c/d-dy*h/d,a[1]+dy*c/d+dx*h/d),b
R=lambda p:tuple(round(q,1) for q in p)
def seg(a,b,l1,l2,w,side,c1,c2,hand=0):
    k,b=ik(a,b,l1,l2,side);a,b,k=R(a),R(b),R(k)
    s=P(f'M{a[0]} {a[1]} L{k[0]} {k[1]} L{b[0]} {b[1]}',w=w+7)+P(f'M{k[0]} {k[1]} L{b[0]} {b[1]}',st=c2,w=w)+P(f'M{a[0]} {a[1]} L{k[0]} {k[1]}',st=c1,w=w)
    if not hand:return s
    a_=math.degrees(math.atan2(b[1]-k[1],b[0]-k[0]));h=abs(hand);tq=1 if side>0 else -1
    if hand<0:return s+G(limb([(0,-2),(h*2.1,-2)],h*.62,SKIN)+C(0,0,h)+P(f'M{h*.1} {h*.35} h{h*.6}',w=2.5),b[0],b[1],1,a_)
    return s+G(El(h*.1,-tq*h*.85,h*.62,h*.36,SKIN,3.5,-tq*28)+El(h*.35,0,h*1.18,h*.92)+P(f'M{h*.75} {-h*.3} h{h*.55}M{h*.75} {h*.25} h{h*.55}',w=2.2),b[0],b[1],1,a_)
def rot(p,a):
    a=math.radians(a);return (p[0]*math.cos(a)-p[1]*math.sin(a),p[0]*math.sin(a)+p[1]*math.cos(a))
def brows(g,up,tilt,w=5):return ''.join(P(f'M{q*(g+11)} {-21-up+tilt} L{q*(g-9)} {-21-up-tilt}',w=w) for q in(-1,1))
def look(kind,dx,g,py=0):
    if kind!='roll':return eyes(kind,dx,g)
    return ''.join(El(q*g,-3,10,10,'#fff',3)+C(q*g+3,-9,4.4,INK,0)+P(f'M{q*g-10} -9 H{q*g+10}',w=3) for q in(-1,1))
def dadF(e,m,br,dx):
    e2=blinks(e if e!='roll' else 'open',.4)
    return dad(e2,m,br,dx)+''.join(El(q*29,19,8,5,'#E07A5F',0) .replace('/>',' opacity=".35"/>') for q in(-1,1))+P('M-24 -52 Q-4 -60 14 -56',st='#6B5142',w=5)
def girlF(e,m,br,dx):
    e=blinks(e,1.3);sw=TAIL[0]+3*math.sin(NOW[0]*3.1);up=TAIL[1]
    s=''.join(G(P('M0 0 Q14 6 13 24 Q12 38 4 44 Q-6 34 -6 18 Q-6 6 0 0Z','#5A3A28')+P('M-4 14 Q4 18 12 14',st=LIME,w=5),q*31,12,1,q*(-18-up)+sw) if q>0 else G(P('M0 0 Q-14 6 -13 24 Q-12 38 -4 44 Q6 34 6 18 Q6 6 0 0Z','#5A3A28')+P('M4 14 Q-4 18 -12 14',st=LIME,w=5),q*31,12,1,18+up+sw) for q in(-1,1))
    s+=El(-33,4,6,9,SHADE)+El(33,4,6,9,SHADE)+P('M-33 -8 C-34 24 -22 40 0 41 C22 40 34 24 33 -8Z',SKIN)+P('M-36 -10 C-38 -54 38 -54 36 -10 Q0 -24 -36 -10Z',CAP)+P('M-33 -27 Q0 -41 33 -27',w=7)+El(-12,-34,10,7,'#BFE7F2',3)+El(12,-34,10,7,'#BFE7F2',3)
    s+=look(e,dx,15)+''.join(El(q*24,14,7,4.5,'#E8705A',0).replace('/>',' opacity=".5"/>') for q in(-1,1))
    if br=='raise':s+=P(f'M{-26+dx} -12 L{-7+dx} -8',w=4)+P(f'M{7+dx} -20 Q{17+dx} -27 {27+dx} -19',w=4)
    elif br is not None:s+=''.join(P(f'M{q*24+dx} {-13-br} L{q*6+dx} {-13+br}',w=4) for q in(-1,1))
    return s+(P('M-9 25 Q0 18 9 25',w=4) if m=='frown' else mouth(m,20))
def man(x,hy,ang,hr,face,hands,feet=None,hd=(0,0),wd=1):
    """hip x,y; ang 0 upright 90 lying to the right; hr head turn; hands world targets or None; feet world"""
    W=lambda p:tuple(a+b for a,b in zip((x,hy),rot(p,ang)))
    feet=feet or((x-26,FLOOR),(x+26,FLOOR));s=''
    for q,f in zip((-1,1),feet):s+=N('leg_left' if q<0 else 'leg_right',seg(W((q*24,-4)),f,84,84,26,q*(-1 if ang<30 else 1),SKIN,SKIN))
    back=G(P('M-52 -34 L52 -34 L50 14 Q26 26 4 10 L0 4 L-4 10 Q-26 26 -50 14Z','#E08A3C')+P('M-52 -106 Q-46 -130 -22 -136 L22 -136 Q46 -130 52 -106 L52 -26 L-52 -26Z','#2E7D6B')+P('M-52 -84 H52',st='#F1F2F0',w=9)+P('M-52 -106 Q-46 -130 -22 -136 L22 -136 Q46 -130 52 -106 L52 -26 L-52 -26Z')+P('M-17 -168 L-19 -138 Q0 -122 19 -138 L17 -168Z',SHADE),x,hy,1,ang).replace(') scale(1)',f') scale({wd} 1)',1)
    hp=W((hd[0],-206+hd[1]));s+=N('torso',back)+N('head',G(dadF(*face),hp[0],hp[1],1,hr))
    arms='';
    for q,h in zip((-1,1),hands):
        if h:
            sh=W((q*50*wd,-108));best=max((1,-1),key=lambda z:q*rot((ik(sh,h,62,62,z)[0][0]-x,ik(sh,h,62,62,z)[0][1]-hy),-ang)[0]);arms+=N('arm_left' if q<0 else 'arm_right',seg(sh,h,62,62,22,best,'#2E7D6B',SKIN,14))
    return s,arms,hp
def girl_(x,y,face,hands,k=.9,r=0,feet=None,sides=(1,-1),hr=0):
    L=lambda p:((p[0]-x)/k,(p[1]-y)/k);feet=feet or((-15,168),(15,168));s=''
    for q,f in zip((-1,1),feet):s+=N('leg_left' if q<0 else 'leg_right',seg((q*12,118),f,28,28,13,q*-1,SKIN,SKIN))
    s+=''.join(P(f'M{f[0]-7} {f[1]} h{14+q*3}',w=6) for q,f in zip((-1,1),feet))
    s+=P('M-24 46 Q0 36 24 46 L28 122 Q0 132 -28 122Z',SUIT)+''.join(C(a,b,2.6,'#fff',0) for a,b in((-12,62),(4,70),(15,60),(-16,80),(12,86),(-3,92)))+P('M-29 104 Q0 114 29 104 L36 126 q-6 7 -12 0 q-6 7 -12 0 q-6 7 -12 0 q-6 7 -12 0 q-6 7 -12 0 q-6 7 -12 0Z','#E8704A')+N('head',G(girlF(*face),0,0,1,hr))
    for q,h,sd in zip((-1,1),hands,sides):
        if h:s+=N('arm_left' if q<0 else 'arm_right',seg((q*22,54),h,32,32,11,sd,SUIT,SKIN,8.5))
    return G(s,x,y,k,r)
HIPS=((-27,96),(27,96));FOLD=((16,70),(-16,74));DOWN=((-34,112),(34,112))
def splash(t,t0,x,y,k=1,n=22):
    u=t-t0
    if not 0<=u<.95:return ''
    s=''
    for i in range(n):
        a=(i*61%140-70)*math.pi/180;v=(190+(i*83)%230)*k;px=x+v*math.sin(a)*u;py=y-v*math.cos(a)*u+520*u*u
        if py<y+6:s+=C(round(px),round(py),round((4+(i*7)%7)*k**.5,1),'#E9F8FC' if i%3 else WATER,2.5)
    r=u/.95;s+=''.join(f'<ellipse cx="{x}" cy="{y+4}" rx="{(40+j*34)*k*(.4+r):.0f}" ry="{(9+j*6)*k*(.4+r):.0f}" fill="none" stroke="#fff" stroke-width="4" opacity="{1-r:.2f}"/>' for j in(0,1));return s
def bubbles(t,x,y):
    return ''.join(C(round(x+((i*37)%50-25)+4*math.sin(t*9+i)),round(y+34-((t*60+i*17)%46)),4+(i*3)%6,'#E9F8FC',2.5) for i in range(9))
def swimmer(x,y,c,t,k=.62):
    a=t*5;return G(limb([(-8,0),(-30+8*math.cos(a),-14-16*math.sin(a)),(-46+22*math.cos(a),4-14*math.sin(a))],11,SKIN)+C(0,-4,20)+P('M-21 -6 C-20 -34 20 -34 21 -6Z',c)+El(8,-2,6,5,'#BFE7F2',3)+P('M26 6 q16 -10 30 0',st='#fff',w=4),x,y+3*math.sin(a),k)
def duck(x,y,t):return G(P('M-26 0 Q-30 -20 -12 -16 Q-6 -40 10 -36 Q24 -32 18 -16 Q34 -10 24 4 Q0 14 -26 0Z',CAP)+C(10,-26,3,INK,0)+P('M19 -26 L32 -22 L19 -18Z',RED,w=3),x,y+3*math.sin(t*6),1,5*math.sin(t*5))
WL='#F6E7C8'
def lifeguard():return P('M-24 0 L-16 -104 M24 0 L16 -104 M-20 -50 H20',w=7)+f'<rect x="-24" y="-112" width="48" height="12" fill="#fff" stroke="{INK}" stroke-width="4"/>'+limb([(-8,-114),(-12,-84)],9,SKIN)+limb([(8,-114),(12,-84)],9,SKIN)+P('M-16 -160 H16 L14 -112 H-14Z',RED)+P('M0 -152 v24 M-10 -140 h20',st='#fff',w=5)+C(0,-178,15)+P('M-17 -182 Q0 -204 17 -182Z','#fff')+P('M-9 -178 h18',w=5)
def back(t,cx,light):
    s=f'<rect x="-1400" y="-1200" width="2800" height="2400" fill="{TILE}"/>'
    s+=''.join(P(f'M{x} -900V-70',st='#D5E3E1',w=1.5) for x in range(-1000,1001,50))+''.join(P(f'M-1000 {y}H1000',st='#D5E3E1',w=1.5) for y in range(-900,-70,50))
    for x in range(-900,1000,190):s+=f'<rect x="{x}" y="-430" width="120" height="150" rx="6" fill="{light}" stroke="{INK}" stroke-width="4"/>'+P(f'M{x+60} -430v150M{x} -355h120',w=3)
    glow={'#F6E7C8':.30,'#F9D9A0':.42,'#C9D3E8':.10,'#FBEBC2':.38}[light]
    s+=''.join(f'<path d="M{x} -278 h120 l92 248 h-150Z" fill="{light}" opacity="{glow}"/>' for x in range(-900,1000,190))
    s+=f'<rect x="-1400" y="-92" width="2800" height="34" fill="#D9CDB8" stroke="{INK}" stroke-width="4"/>'
    s+=G(lifeguard(),-190,-76,.8)
    s+=f'<rect x="-1400" y="-62" width="2800" height="70" fill="#A6D9E6"/>'
    s+=swimmer(-700+(t*46)%1300,-36,'#B58BD6',t)+swimmer(500-(t*30)%1100,-40,'#7BC47F',t+1,.55)
    s+=P('M-1400 -14 H1400',st='#fff',w=5)+''.join(C(x,-14,7,RED if (x//40)%2 else '#fff',2.5) for x in range(-1000,1001,40))
    s+='<defs><linearGradient id="dp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9AD6E4"/><stop offset="1" stop-color="#6FB9D0"/></linearGradient></defs><rect x="-1400" y="0" width="2800" height="184" fill="url(#dp)"/>'
    s+=f'<rect x="-1400" y="184" width="2800" height="900" fill="#BFE0E4"/>'+P('M-1400 184 H1400',w=4)+''.join(P(f'M{x} 184 l{(x-cx)*.5:.0f} 420',st='#9CCBD4',w=2.5) for x in range(-1000,1001,60))+''.join(P(f'M-1400 {y}H1400',st='#9CCBD4',w=2.5) for y in(214,256,312,388,480))
    return s
def deck():
    s=f'<rect x="{EDGE}" y="{DECK}" width="900" height="900" fill="#E7DDC9" stroke="{INK}" stroke-width="5"/><rect x="{EDGE-8}" y="{DECK-4}" width="920" height="18" fill="#fff" stroke="{INK}" stroke-width="4"/>'
    s+=''.join(P(f'M{EDGE} {y}H1100',st='#CFC3AB',w=2) for y in range(20,500,46))
    return s
def rail():  # wide pool steps with a hand rail along the back, only on the lesson side of the pool
    st_=''.join(f'<rect x="{x}" y="{y}" width="{EDGE-x+4}" height="900" fill="#E7DDC9" stroke="{INK}" stroke-width="4"/>' for x,y in((118,78),(196,22)))
    d='M300 -46 V-128 Q300 -140 288 -138 L150 -58 V70';return P(d,w=11)+P(d,st='#C9D3D8',w=5)+st_
def front(t):
    d='M-1400 0 '+' '.join(f'q15 {-6-2*math.sin(t*2+i):.1f} 30 0' for i in range(87))
    s=f'<path d="{d} V900 H-1400Z" fill="{WATER}" opacity=".66"/>'+P(d,w=4)
    for i in range(26):
        x=-900+(i*173)%1800+8*math.sin(t+i);y=34+(i*67)%210;s+=P(f'M{x:.0f} {y} q14 -8 28 0 t28 0',st='#fff',w=3,x='opacity=".6"')
    s+=''.join(P(f'M{-1000+i*97+10*math.sin(t*1.3+i):.1f} 9 h{26+10*math.sin(t*2+i*2):.1f}',st='#fff',w=4,x='opacity=".75"') for i in range(21))
    return s
def tap(t,*ts):  # finger knocking on the bare wrist
    y=0
    for a in ts:y=max(y,1-abs(t-a)/.09)
    return ((-62,54),(-40,30+17*max(0,y)))
