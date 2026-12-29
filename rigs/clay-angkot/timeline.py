"""Kiri, Bang: the one timetable. Picture, words and sound read only this file. Plain Python, no Blender.
Seconds, metres, degrees. X right, Y away from the lens, Z up. Pixels are on a 1080x1920 picture.
Yaw 0 = faces the lens, + = turns to picture right. The words, times and poses are all here."""
import math, bisect

FPS=30; BPM=125; LEN=29.76; N=int(math.ceil(LEN*FPS)); FOV=46.0; W,H=1080,1920
F_PX=(H/2)/math.tan(math.radians(FOV/2))

E=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(max(0.,min(1.,x)))
def K(t,k):
    if t<=k[0][0]: return k[0][1]
    for a,b in zip(k,k[1:]):
        if t<b[0]: return a[1]+(b[1]-a[1])*E((t-a[0])/(b[0]-a[0]))
    return k[-1][1]
def KV(t,k): return tuple(K(t,[(a,v[i]) for a,v in k]) for i in range(len(k[0][1])))
pulse=lambda t,a,b,r=.12:E((t-a)/r)*(1-E((t-b+r)/r))
sh=lambda t,f,p=0:math.sin(2*math.pi*f*t+p)
ramp=lambda t,a,b:E((t-a)/(b-a))
add=lambda *v:tuple(map(sum,zip(*v)))
sub=lambda a,b:tuple(x-y for x,y in zip(a,b))
mul=lambda a,s:tuple(x*s for x in a)
mix=lambda a,b,f:tuple(x+(y-x)*f for x,y in zip(a,b))
dot=lambda a,b:sum(x*y for x,y in zip(a,b))
norm=lambda a:mul(a,1/(math.sqrt(dot(a,a)) or 1))
cross=lambda a,b:(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])

# ---------------------------------------------------------------- the timetable
VO=dict(                                              # who, start, planned length, words
 L1=('MAS',.04,.91,'Kiri, Bang...'),
 L2a=('MAS',2.10,.60,'Ya udah...'),        L2b=('MAS',3.05,.80,'...depan aja.'),
 L3=('BAPAK',3.99,1.10,'Nggak nyampe, Mas.'), L4=('MAS',5.44,1.60,'Kamis saya ujian, Pak.'),
 L5=('BAPAK',7.44,1.70,'Sini, ke saya aja dulu.'), L6=('MAS',9.49,.80,'Kiri, Bang.'),
 L7=('BAPAK',10.69,.80,'Kiri, Bang!'),     L8=('BAPAK',12.29,1.60,'Besok saya geser satu.'),
 L9=('MAS',14.54,.80,'Kiri, Bang.'),       L10=('MAS',16.44,.60,'Kiri, B...'),
 L11=('BAPAK',17.54,.80,'Napas dulu.'),    L12=('MAS',18.54,.85,'Kiri, Bang.'),
 L13=('MAS',21.39,.85,'Kiri, Bang.'),      L14=('SOPIR',23.29,.70,'Siap, Mas!'),
 L15=('BAPAK',24.89,1.00,'Nah... nyampe.'), L16=('BAPAK',26.16,2.30,'Kalo di daerah kamu, bilangnya apa?'))
HIT=dict(dot=.96,snap=1.44,peck1=2.70,peck2=2.95,swallow0=3.55,swallow1=3.85,blink=3.85,
 palm1=10.56,brake1=11.52,palm2=15.60,sink=17.04,palm3=19.68,leave=22.32,seat2=22.56,seat3=22.80,cap=23.04,brake2=24.00,bok=28.80)
DARK=(14.16,16.08,19.92)
CAM=[(0,'C1'),(2.10,'C1'),(4.04,'C2'),(12.40,'C2'),(14.10,'C3'),(24.00,'C3'),(24.79,'C4')]
CAMS=dict(C1=((-.32,-1.55,1.26),(-.10,0,1.10)), C2=((0,-2.00,1.26),(0,0,1.10)),
          C3=((-.10,-3.70,1.60),(.15,-.50,.98)), C4=((0,-3.75,1.27),(0,-.20,1.02)))
CAM_FOV=dict(C1=46.,C2=46.,C3=46.,C4=46.)
CUSHION_Y=(.02,-.52,-1.03)                              # BAPAK's three seats: hand rings and cushions
CUSHION_X=(.22,.50,.62)                                 # fanned out, so a seat he left is not hidden behind him
SHIFT_C1=-60.                                          # px: whole picture left, so the rooster's eye clears Instagram's buttons
SPEED=[(0,5.5),(11.52,5.5),(12.02,0),(13.04,0),(14.04,5.5),(24.00,5.5),(24.50,0),(25.34,0),(26.34,2.2)]
STREETYAW=[(0,10.5),(3.04,10.5),(6.54,0),(23.44,0),(24.24,-18),(25.34,-18),(28.04,-9.7)]
BAPAK=[(13.99,'S1'),(14.37,'S2'),(15.90,'S2'),(16.28,'S3'),(19.74,'S3'),(20.12,'OUT')]
SEAT_HEAD=dict(S1=(.236,0,1.20),S2=(.53,-.52,1.20),S3=(.53,-1.02,1.20),      # knee to knee on Monday, further on screen each day
               OUT=(.70,-1.75,1.20))
SEAT_HIP=dict(S1=(.46,.02,.50),S2=(.57,-.52,.50),S3=(.56,-1.02,.50),OUT=(.80,-1.75,.50))
FRONT=[(24.34,.62),(24.79,.22)]
SOPIRX=[(23.22,-.31),(24.00,-.31),(24.54,-.38),(24.84,-.45)]
T_OUT=24.50                                            # MAS is on the pavement from here
# text, em first/last, forming from-to, place while forming (centre), goal (centre), arrives
WORD3D=dict(
 W2=('Kiri, Bang.',.052,.050,(9.51,10.19),(.030,-.45,1.060),(.034,-.40,.986),10.56),
 W3=('Kiri, Bang!',.085,.085,(10.98,11.14),(.06,-.34,1.00),(-.45,-2.10,1.78),11.46),
 W4=('Kiri, Bang.',.088,.080,(14.56,15.24),(-.02,-.30,.90),(.060,-.68,.960),15.60),
 W5=('kiri, b',.085,.045,(16.46,16.99),(-.04,-.30,.90),(-.12,-.75,.35),17.38),
 W6=('Kiri, Bang.',.095,.095,(18.56,19.05),(-.02,-.30,.90),(.130,-1.295,1.035),19.42),
 W7=('Kiri, Bang.',.100,.100,(21.41,22.14),(-.02,-.30,.85),(-.119,-1.62,1.151),23.04))
# words on the picture: (from, to, text, x anchor, anchor kind, y, size)
TEXT=[(2.10,3.05,'Ya udah...',65,'l',300,66),(3.05,3.89,'Ya udah... depan aja.',65,'l',300,66),
 (3.99,5.29,'Nggak nyampe, Mas.',1015,'r',434,84),(5.44,7.24,'Kamis saya ujian, Pak.',65,'l',408,58),
 (7.44,9.34,'Sini, ke saya aja dulu.',1015,'r',408,58),(12.29,14.09,'Besok saya geser satu.',1015,'r',434,76),
 (17.54,18.54,'Napas dulu.',1015,'r',434,84),(23.29,24.29,'Siap, Mas!',65,'l',434,88),
 (24.89,26.09,'Nah... nyampe.',1015,'r',434,88),(26.16,LEN,'Kalo di daerah kamu,',540,'c',344,64),
 (26.16,LEN,'bilangnya apa?',540,'c',418,64)]
PILLS=[(4.04,14.04,'SENIN'),(14.24,15.99,'SELASA: Bapak geser 1 kursi'),(16.16,19.84,'RABU: Bapak geser 2 kursi'),(20.00,23.24,'KAMIS: ujian')]
MOUTH=dict(L1='eeea',L2a='aoa',L2b='eaaa',L3='aaea',L4='aeaaoeaa',L5='eeeaaaaoo',L6='eea',L7='eea',L8='eoaaeeao',
 L9='eea',L10='eea',L12='eea',L13='eea',L14='eaa',L15='aae',L16='aoeaeaaoeaaaa')

# ---------------------------------------------------------------- sound cues: (time, file in sound-stash or 'code:...', dB next to the voice peak)
def _cues():
    c=[(.02,'ui/r3_pop_2',-20),(.50,'ui/r3_pop_4',-20),(1.44,'wood-and-drill/r7_knock_b1',-8),
       (HIT['peck1'],'wood-and-drill/r7_knock_a1',-8),(HIT['peck2'],'wood-and-drill/r7_knock_a2',-8),
       (3.60,'code:bok',-8),(17.40,'code:bokup',-14),(HIT['bok'],'code:bokask',-14),(11.14,'air-and-whoosh/r8_whoosh',-14)]
    c+=[(1.48+.04*i,'ui/r3_tap_%d'%(1+i%4),-14) for i in range(5)]
    for t,n in ((HIT['palm1'],0),(HIT['palm2'],2),(HIT['palm3'],4)): c+=[(t,'stone/r_palm_stone_tap',-12),(t,'ui/r6_text_chime@%d'%n,-12)]
    for t in (HIT['brake1'],HIT['brake2']): c+=[(t,'code:brake',-8),(t,'cloth-and-body/r_cloth_b',-14),(t,'ice-and-glass/r7_tap_b',-18)]
    for t in (13.99,15.90,19.74): c+=[(t,'air-and-whoosh/r3_slide_whoosh',-13),(t,'cloth-and-body/r8_tug',-12)]
    c+=[(17.38,'ui/r3_tap_3',-14),(17.46,'ui/r3_tap_4',-14),(20.99,'cloth-and-body/r7_breath_a',-12),
        (HIT['leave'],'ui/r6_text_chime@0',-14),(HIT['seat2'],'ui/r6_text_chime@2',-12),(HIT['seat3'],'ui/r6_text_chime@4',-10),
        (HIT['cap'],'wood-and-drill/r7_knock_b2',-4),(HIT['cap'],'ui/r6_text_chime@7',-9)]
    return sorted(c)
CUES=_cues()
# music volume, dB next to the voices (to = time,dB pairs, linear between)
MUSIC=[(0,-15),(2.08,-15),(2.12,-18),(13.24,-18),(13.3,-20),(15.0,-12),(20.79,-12),(21.24,-48),(23.96,-48),(24.04,-9),(24.8,-9),(24.89,-18),(28.3,-18),(28.6,-12),(LEN,-12)]

# ---------------------------------------------------------------- camera
def camera(t):
    """position, look-at, sideways picture shift in px."""
    i=0
    for j,(a,_) in enumerate(CAM):
        if t>=a: i=j
    a,na=CAM[i]; b,nb=CAM[min(i+1,len(CAM)-1)]
    u=0. if b<=a else max(0.,min(1.,(t-a)/(b-a)))
    f=E(u**1.6) if i==1 else E(u)                      # the first move back starts gently: the pecks stay close
    p=mix(CAMS[na][0],CAMS[nb][0],f); q=mix(CAMS[na][1],CAMS[nb][1],f)
    sx=SHIFT_C1*(1-f) if i==1 else (SHIFT_C1 if i==0 else 0.)
    return p,q,sx
def fov(t):
    i=0
    for j,(a,_) in enumerate(CAM):
        if t>=a: i=j
    a,na=CAM[i]; b,nb=CAM[min(i+1,len(CAM)-1)]
    u=0. if b<=a else max(0.,min(1.,(t-a)/(b-a)))
    return CAM_FOV[na]+(CAM_FOV[nb]-CAM_FOV[na])*E(u)
def basis(t):
    p,q,sx=camera(t); f=norm(sub(q,p)); r=norm(cross(f,(0,0,1))); u=cross(r,f)
    return p,f,r,u,sx,(H/2)/math.tan(math.radians(fov(t)/2))
def project(t,P,b=None):
    """-> (x, y, depth) on the 1080x1920 picture."""
    p,f,r,u,sx,fp=b or basis(t); d=sub(P,p); z=dot(d,f); k=fp/max(z,1e-4)
    return (W/2+sx+dot(d,r)*k, H/2-dot(d,u)*k, z)
front_on=lambda t:camera(t)[0][1]<-2.30                # driver, wheel and front seats

# ---------------------------------------------------------------- street
def _road():
    T=[0.]
    for (a,va),(b,vb) in zip(SPEED,SPEED[1:]): T.append(T[-1]+(va+vb)/2*(b-a))
    return T
_ROAD=_road(); _ST=[a for a,_ in SPEED]
def s(t):
    i=max(0,bisect.bisect_right(_ST,t)-1); a,va=SPEED[i]
    if i+1<len(SPEED): b,vb=SPEED[i+1]; v=va+(vb-va)*(t-a)/(b-a)
    else: v=va
    return _ROAD[i]+(va+v)/2*(t-a)
def streetyaw(t): return K(t,STREETYAW)
def street(t):
    """-> function: street (x, y, z) -> world, and the road driven."""
    a=math.radians(streetyaw(t)); c,n=math.cos(a),math.sin(a)
    return (lambda x,y,z:(x*c+y*n,-x*n+y*c,z)), s(t)
BOARD_X=1.31; BOARD_Z=1.73
def board_at(t):
    """-> x, z, half width, half height. After the swap it is lower and smaller: whole in the window, clear of BAPAK."""
    return (BOARD_X,BOARD_Z,.675,.275) if t<23.64 else (1.60,1.40,.45,.21)
def board_y(t): return 9.0+s(t) if t<23.64 else 5.2+s(t)-s(T_OUT)

# ---------------------------------------------------------------- light and days
def light(t):
    f=1.
    for d in DARK: f=min(f,K(t,[(d-.17,1.),(d-.03,.30),(d+.05,.30),(d+.29,1.)]) if d-.17<t<d+.29 else 1.)
    return f
day=lambda t:sum(t>=d for d in DARK)                   # 0 Monday .. 3 Thursday
MAS_SHIRT=('E9E2D0','7FB3D5','D9805B','F6F3EA'); BATIK=(('7A4A2B','E2B96B'),('2F4E7A','D8C48F'),('3F6B4A','E0C98A'),('7B2D35','E6C27A'))

# ---------------------------------------------------------------- people
def mouth_of(who,t,rest):
    for k,(w,a,d,_) in VO.items():
        if w==who and a<=t<a+d and k in MOUTH:
            n=len(MOUTH[k]); x=(t-a)/d*n
            env=ENV[k]; loud=env[min(len(env)-1,int((NT(t)-NT(a))*30))]         # the mouth opens with the voice itself
            if loud<.14: return 'flat'
            c=MOUTH[k][min(int(x),n-1)]
            return 'a' if loud>.65 and c=='e' else c
    return rest
def windup(who,t):
    """chin up just before a line, down on its first sound, settle."""
    return sum(K(t,[(a-.25,0),(a-.08,1),(a+.10,-.6),(a+.35,0)]) for w,a,_,_ in VO.values() if w==who and a-.25<t<a+.35)
def tip(t):
    """forward tip of the bodies at a brake, degrees, + towards the lens."""
    a=0.
    for b in (HIT['brake1'],HIT['brake2']):
        a+=K(t,[(b,0),(b+.28,13),(b+.60,-4),(b+.95,0)]) if b<t<b+.95 else 0.
    return a
def lean(P,hipz,deg): return (P[0],P[1]-(P[2]-hipz)*math.sin(math.radians(deg)),P[2])
def bob(t): return .007*sh(t,1.7)+.003*sh(t,4.3)
def side(yaw):
    """unit vectors of a person: to their picture-right side at yaw 0, and forward."""
    a=math.radians(yaw); return (math.cos(a),math.sin(a),0),(math.sin(a),-math.cos(a),0)

def mas(t):
    d=dict(who='MAS',day=day(t),shirt=MAS_SHIRT[day(t)],blink=any(b<=t<b+.2 for b in (2.0,6.2,8.9,13.6,18.2,21.0)))
    if t>=T_OUT:
        tr,_=street(t); hy=board_y(t)-.6
        d.update(out=True,pack=BACKPACK,head=tr(.76,hy,1.20),hip=tr(.76,hy,.56),yaw=-streetyaw(t),chest=-streetyaw(t),pitch=0,eye=(0,0),brow=(.012,0),
            mouth=mouth_of('MAS',t,'smile'),sweat=False)
        S=d['head']; w=math.radians(18)*sh(t,1.6); el=add(S,(-.30,0,-.22))
        d['handR']=add(S,(-.16-.07*math.sin(w*4),0,.24)); d['handL']=add(S,(.22,0,-.62))
        return d
    hx=K(t,[(2.10,-.20),(4.04,-.235)])
    yaw=K(t,[(0,8),(1.18,8),(1.32,26),(1.47,20),(1.75,30),(2.08,30),(2.40,2),(3.95,2),(4.35,30),(13.6,30),(15.2,32),
             (20.0,32),(20.35,36),(20.65,16),(20.95,32),(21.35,0),(23.0,0),(23.5,8)])
    chest=K(t,[(0,20),(2.1,20),(4.04,35),(20.0,35),(21.3,15)])
    pitch=K(t,[(0,0),(1.22,0),(1.34,-16),(1.75,-10),(2.10,-9),(2.45,4),(3.9,3),(4.3,0),(11.0,0),(13.3,0),(16.9,0),(17.2,-12),(17.9,-10),(18.4,0),(20.9,0),(21.1,-5),(21.4,0)])
    eye=KV(t,[(0,(.000,0)),(1.20,(0,0)),(1.32,(.014,-.010)),(1.75,(.014,-.008)),(2.08,(.014,-.008)),(2.25,(-.006,.008)),(3.9,(-.006,.008)),(4.3,(.006,0))])
    brow=KV(t,[(0,(.026,-.006)),(1.18,(.028,-.006)),(1.34,(.040,.016)),(1.9,(.034,.012)),(2.20,(.000,.004)),(3.9,(.000,.004)),(4.2,(.034,.006)),(5.4,(.028,-.004)),
              (9.4,(.022,-.004)),(10.56,(.020,.008)),(10.9,(-.004,.014)),(11.6,(.026,.026)),(12.6,(.030,.006)),(14.5,(.006,-.004)),(16.4,(.016,-.008)),(17.1,(.040,.006)),
              (17.9,(.008,-.006)),(18.8,(.012,.012)),(20.0,(.034,-.006)),(21.4,(-.002,-.006)),(23.3,(.018,.016))])
    rest=K_STEP(t,[(0,'o'),(.96,'o'),(1.34,'a'),(1.75,'flat'),(2.2,'flat'),(4.0,'o'),(4.6,'frown'),(9.0,'flat'),(10.56,'o'),(10.9,'smile'),(11.5,'o'),
                   (12.4,'frown'),(13.9,'flat'),(15.6,'smile'),(16.2,'flat'),(17.1,'o'),(17.6,'flat'),(19.7,'smile'),(20.1,'frown'),(21.0,'flat'),(23.2,'o')])
    tp=tip(t-.07)
    head=add(lean((hx,0,1.20),.50,tp),(0,0,bob(t-.1)))
    wu=windup('MAS',t); pitch+=4*wu; head=add(head,(0,0,.006*wu))
    d.update(out=False,head=head,hip=(-.46,.02,.50),yaw=yaw,chest=chest,pitch=pitch,eye=eye,brow=brow,mouth=mouth_of('MAS',t,rest),sweat=t<1.6)
    bp=lean(BACKPACK,.50,tp); d['pack']=bp                    # the backpack rides with him at the brakes
    d['handR']=add(bp,(-.10,-.05,.175)); d['handL']=add(bp,(.11,-.05,.175))
    return d
def K_STEP(t,k):
    v=k[0][1]
    for a,x in k:
        if t>=a: v=x
    return v
BACKPACK=(-.16,-.18,.76)                                # centre; .34 x .16 x .32, top .92

def bapak(t):
    seat=K_STEP(t,[(0,'S1'),(13.99,'S1>S2'),(14.37,'S2'),(15.90,'S2>S3'),(16.28,'S3'),(19.74,'S3>OUT'),(20.12,'OUT')])
    front=t>=FRONT[0][0]
    d=dict(who='BAPAK',day=day(t),front=front,visible=True,blink=any(b<=t<b+.2 for b in (4.9,8.2,12.0,15.0,25.9,27.8)),sweat=False)
    d['batik']=BATIK[day(t)]
    if front:
        x=K(t,FRONT); d.update(head=add((x,-1.92,1.20),(0,0,bob(t-.1))),hip=(x+.2,-1.92,.50),chest=-8,yaw=K(t,[(24.3,-20),(24.8,0)]),pitch=0,
            bag=(x+.02,-2.02,.66),eye=(0,0),brow=(.012,.004),mouth=mouth_of('BAPAK',t,'smile'),handR=(x-.10,-2.12,.78),handL=(x+.14,-2.10,.78))
        return d
    if '>' in seat:
        a,b=seat.split('>'); t0={'S1':13.99,'S2':15.90,'S3':19.74}[a]; f=E((t-t0)/.38)
        head=mix(SEAT_HEAD[a],SEAT_HEAD[b],f); hip=mix(SEAT_HIP[a],SEAT_HIP[b],f)
    else: head,hip=SEAT_HEAD[seat],SEAT_HIP[seat]
    d['visible']=seat!='OUT'
    if t<4.04: head=add(head,(.37*(1-E((t-2.10)/1.94)),0,0))          # out of the first picture, comes in with the move back
    chest=K(t,[(0,-35),(10.88,-35),(11.05,-8),(11.6,-8),(12.2,-35),(14.0,-35),(14.4,-55),(15.6,-55),(15.85,-45),(16.3,-55),(19.7,-55),(19.95,-40)])
    yaw=K(t,[(0,-30),(10.88,-30),(11.05,5),(11.55,5),(12.2,-30),(14.0,-30),(14.45,-78),(15.88,-78),(16.05,-40),(16.3,-78),(19.6,-78),(19.85,-40)])
    brow=KV(t,[(0,(.006,.004)),(3.99,(.022,0)),(5.4,(.016,.004)),(7.44,(.020,.014)),(10.6,(-.006,.010)),(11.6,(.008,.010)),(12.3,(.026,.022)),(13.9,(.012,.008)),(16.4,(.022,0)),(19.5,(.016,.014))])
    rest=K_STEP(t,[(0,'flat'),(7.0,'smile'),(10.5,'flat'),(12.0,'smile'),(16.4,'flat'),(19.7,'smile')])
    tp=tip(t-.07)
    head=add(lean(head,.50,tp),(0,0,bob(t-.1)))
    bag=lean((hip[0]-.20,hip[1]-.15,.65),.50,tp)                 # the bag rides with him
    nod=K(t,[(4.10,0),(4.35,1),(4.60,1),(4.90,0)])
    yaw=yaw+(-6-yaw)*nod; head=add(head,(0,-.07*nod,-.035*nod))
    wu=windup('BAPAK',t); head=add(head,(0,0,.006*wu))
    for t0 in (13.99,15.90,19.74):                            # he lands on the next seat and settles
        u=(t-t0-.38)/.35
        if 0<u<1: head=add(head,(0,-.03*math.sin(math.pi*u),-.012*math.sin(math.pi*u)))
    d.update(head=head,hip=hip,chest=chest,yaw=yaw,pitch=-20*nod+4*wu,brow=brow,mouth=mouth_of('BAPAK',t,rest),eye=(0,0),bag=bag)
    restR=add(bag,(-.08,-.04,.13)); d['handL']=add(bag,(.09,-.03,.13))
    point=(.22,-.36,.90); offer=(.112,-.325,.915)
    d['handR']=KV(t,[(0,restR),(7.30,restR),(7.75,offer),(10.88,offer),(11.10,restR),(12.20,restR),(12.45,(-.01,-.18,.90)),
        (13.05,(-.01,-.18,.90)),(13.30,point),(13.90,point),(14.20,restR),(14.45,(.14,-.62,.89)),(15.90,(.14,-.62,.89)),
        (16.15,restR),(16.45,(.200,-1.235,.965)),(19.75,(.200,-1.235,.965)),(19.95,restR)]) if t<20.0 else restR
    give=sum(K(t,[(h,0),(h+.07,1),(h+.30,0)]) for h in (10.56,15.60,19.42) if h<t<h+.30)   # the palm gives as the word lands
    d['handR']=add(d['handR'],(0,0,-.015*give))
    d['gesture']='palm' if 7.6<t<10.88 or 14.4<t<15.91 or 16.4<t<19.73 else ('fist' if 10.88<=t<11.1 or 15.91<=t<16.1 or 19.73<=t<20.0 else
                 ('one' if 12.35<t<13.3 else ('point' if 13.3<=t<14.0 else 'rest')))
    return d

NT=lambda t:t                                             # planned -> real time, set at the end of the file
def sopir(t):
    x=K(t,SOPIRX); sing=t>14.0 and t<23.04
    off=-.75*(1-E((t-HIT['leave'])/.50)); x+=off
    head=(x,-1.92,1.14-K(t,[(24.00,.095),(24.54,0)])+(.012*sh(NT(t),BPM/60/2) if t<23.04 else 0))
    return dict(who='SOPIR',head=head,hip=(-.56,-1.92,.42),chest=0,yaw=K(t,[(0,-6),(23.05,-6),(23.3,22),(24.6,22),(24.9,-4)])+(8*sh(NT(t),BPM/60/4) if t<23.04 else 0),
        pitch=K(t,[(23.0,0),(23.15,8),(23.6,0)]),brow=(.004,.004) if t<23.04 else (.026,.022),eye=(0,0),blink=False,sweat=False,
        cap_tip=K(t,[(23.04,0),(23.11,14),(23.20,14),(23.50,0)]),
        mouth=mouth_of('SOPIR',t,('o' if sh(NT(t),BPM/60)>0 else 'e') if sing else ('o' if 23.04<=t<23.3 else 'smile')),
        handR=(x-.03,-2.35,.80-K(t,[(24.00,.06),(24.54,0)])),handL=(x-.19,-2.35,.80-K(t,[(24.00,.06),(24.54,0)])))

def ayam(t):
    """-> head centre, neck base, beak direction, beak open 0..1, lid 0..1, throat 0..1, visible."""
    if t>=FRONT[0][0]:
        x=K(t,FRONT); h=(x-.14,-2.10,.95)
        return dict(head=h,base=(x-.06,-2.08,.76),dir=norm((-1,-.35,0)),open=.6 if 28.80<=t<29.0 else 0,lid=0,throat=0,visible=True)
    b=bapak(t); hip=b['hip']
    up=.035*E((t-13.6)/.6)                                     # he cranes up so the partition does not hide him
    rest_h=(.27+(hip[0]-.46),hip[1]-.20,.868+up); rest_b=(rest_h[0]+.04,rest_h[1],.69+up)
    h0=(.17,-.14,1.02); base=(.235,-.14,.83)
    f=E((t-3.92)/.3)
    head=h0; d=norm((-1,-.12,0)); lid=0.; thr=0.; op=.25
    if t<1.22: head=add(h0,(0,0,.004*sh(t,3))); op=.25
    elif t<1.44: k=E((t-1.30)/.07); head=add(h0,(.03*k,0,.01*k)); op=K(t,[(1.22,.25),(1.30,1.5),(1.40,1.5),(1.44,0)])
    elif t<1.74: op=0
    elif t<2.08: d=norm((-.78,-.63,0)); op=0
    elif t<2.55: d=norm((-1,-.12,0)); op=0
    else:
        op=max(K(t,[(a,0),(a+.05,1.3),(a+.12,0)]) for a,_ in GULPS)
        for p in (HIT['peck1'],HIT['peck2']):
            k=K(t,[(p-.10,0),(p,1),(p+.03,1),(p+.13,0)]) if p-.10<t<p+.13 else 0.
            if k:
                head=mix(h0,((.020 if p==HIT['peck1'] else -.045),-.245,.975),k); base=add(base,(-.055*k,-.02*k,.04*k)); d=norm(mix(d,(-.55,-.10,-.83),k)); op=.5*(1-k)
        if HIT['swallow0']<t<HIT['swallow1']: thr=(t-HIT['swallow0'])/(HIT['swallow1']-HIT['swallow0']); head=add(h0,(0,0,.02*math.sin(math.pi*thr))); d=norm((-1,-.12,.35*math.sin(math.pi*thr)))
        if HIT['blink']<=t<HIT['blink']+.2: lid=1.
        if 3.60<t<3.75: op=.5
    duck=.100*pulse(t,3.15,4.50,.30)                     # BAPAK slides in behind: the comb stays under his mouth
    head=add(head,(0,0,-duck)); base=add(base,(0,0,-duck))
    if t>=3.92:
        head=mix(head,rest_h,f); base=mix(base,rest_b,f)
        d=norm(K_STEP(t,[(0,(-1,-.12,0)),(5.44,(-1,.30,0)),(7.44,(-.9,-.4,0)),(8.4,(-1,-.3,-.1)),(10.7,(-.6,-.8,0)),(12.3,(-.7,-.7,0)),(13.5,(-.5,-.85,0)),
                        (17.1,(-1,-.2,-.35)),(17.9,(-.9,-.45,0))]))
        lid=1. if any(a<=t<a+.2 for a in (6.9,9.8,15.3,18.9)) else 0.
        op=.6 if 17.40<=t<17.60 else 0.
        base=lean(base,.50,tip(t-.07)); head=lean(head,.50,tip(t-.14))     # in front of his chest at a brake, the head a touch late
    return dict(head=head,base=base,dir=d,open=op,lid=lid,throat=thr,visible=b['visible'])

# ---------------------------------------------------------------- the words made of clay
ADV=dict(zip("kirbangKB,.!… ",(.555,.306,.512,.583,.580,.588,.576,.619,.616,.256,.256,.290,.77,.197)))
TRACK=.050; SIZE=1.12                                    # space between letters; drawn size of one em
def wide(c,e): return (ADV.get(c,.55)+TRACK)*SIZE*e
def _layout(text,a,b):
    """letter index -> (char, x offset from the centre in m, em). em goes a..b over the word."""
    n=len(text); em=[a+(b-a)*i/max(1,n-1) for i in range(n)]
    w=[wide(c,e) for c,e in zip(text,em)]; x=-sum(w)/2; out=[]
    for c,e,wi in zip(text,em,w): out.append((c,x+wi/2,e)); x+=wi
    return out
W1_TEXT='kiri, bang...'
W1_EM=(.060,.046)                                        # smaller got unreadable on a phone
W1_POP=(-.05,.02,.10,.18,.26,None,.42,.50,.58,.66,.78,.86,.94)
W1_END=(.078,-.380,1.000)                                 # right end of the line; it runs level across the picture
def _pop(t,a):
    return 0. if t<a else K(t,[(a,0),(a+.07,1.12),(a+.13,1.0)])
GULPS=((2.12,2.24),(2.32,2.45))
CUT_AT=(2.45,2.41,2.37,2.24,2.21,2.18,2.15)            # b a n g . . .
def word1(t):
    """the first word: -> list of (char, pos, em, roll degrees)."""
    out=[]; L=_layout(W1_TEXT,*W1_EM); x0,x1=L[0][1],L[-1][1]; ay=ayam(t)
    for i,(c,x,em) in enumerate(L):
        if c==' ': continue
        sc=_pop(t,W1_POP[i])
        if not sc: continue
        f=(x-x0)/(x1-x0); r=basis(t)[2]; P=add(W1_END,mul(r,x-x1)); roll=0.
        if i<5:                                          # kiri, falls on the backpack and is pecked up
            t0=1.24+.04*i
            if t>=t0:
                u=min(1,(t-t0)/.24); mid=(L[0][1]+L[4][1])/2; land=(-.100+1.12*(x-mid),-.262,.905+.006*(i%2))
                P=mix(P,land,u*u); roll=(-9 if i%2 else 8)*u; sc*=1+.10*u
                if t0+.24<t<t0+.40: P=add(P,(0,0,.02*math.sin(math.pi*(t-t0-.24)/.16)))
            eaten=HIT['peck1'] if i>=2 else HIT['peck2']          # the near ones first, then "ki"
            if t>=eaten:                                          # held in the beak and drawn up into it
                g=(t-eaten)/.17
                if g>=1: continue
                tip_=add(ay['head'],mul(ay['dir'],.105),(0,-.05,-.008))
                P=mix(land,add(tip_,((x-mid)*.6*(1-g),0,0)),E(g*1.8)); sc*=1-.6*E(g)
        else:                                            # bang... goes to the beak
            if t>=1.34:
                beak=add(ay['head'],mul(ay['dir'],.095),(0,-.03,-.006))
                k=E((t-1.34)/.10)
                wd=1.35*sum(wide(ch,e) for ch,_,e in L[6:]); got=1.35*(x-L[6][1])
                eat=CUT_AT[i-6]                          # the dots go first, b last
                pulled=sum(1.35*wide(ch,e)*E((t-CUT_AT[j]+.05)/.05) for j,(ch,_,e) in enumerate(L[6:]))
                if t>=eat: continue
                grip=add(beak,(got-wd+.030+pulled,0,-.022+.022*got/wd))
                P=mix(P,grip,k); roll=-8*k; sc*=1+.35*k
        out.append((c,P,em*sc,roll))
    return out
def crumb(t):
    """the last crumb of the word, dropping from the beak on "Nggak nyampe"."""
    if not 4.20<=t<5.00: return None
    a=ayam(4.20); u=(t-4.20)/.8
    return add(a['head'],mul(a['dir'],.10),(-.05*u,-.06,-.42*u*u-.02)),.028
def words3d(t):
    out=word1(t)
    for name,(text,a,b,(f0,f1),place,goal,arr) in WORD3D.items():
        end=dict(W2=arr+.42,W3=arr+.10,W4=arr+.40,W5=arr,W6=arr+.40,W7=23.55)[name]
        if not f0<=t<end: continue
        L=_layout(text,a,b); chars=[i for i,(c,_,_) in enumerate(L) if c!=' ']; step=(f1-f0-.13)/max(1,len(chars)-1)
        leave=dict(W2=10.30,W3=11.14+.0,W4=15.28,W5=17.04,W6=19.08,W7=HIT['leave'])[name]
        u=max(0,min(1,(t-leave)/(arr-leave))); roll=0.; grow=1.
        if name=='W7':
            C=mix(place,goal,u); C=(C[0],C[1],place[2]+(goal[2]-place[2])*u**2.6); C=add(C,(0,0,-.05*math.sin(math.pi*max(0,min(1,(t-23.60+.96-.15)/.30)))))
            if t>23.24: C=add(C,(0,0,-1.5*(t-23.24)**2)); roll=-25*(t-23.24)/.3
        elif name=='W5': v=u*u; C=mix(place,goal,v); roll=-12*E(u*2)
        else: C=mix(place,goal,E(u))
        fit=dict(W2=1.08,W4=.74,W6=.66,W7=.93).get(name,1.)         # on a palm: about two hands long
        grow=1+(fit-1)*E(u)
        if name in ('W2','W4','W6') and t>arr+.31: grow*=1-.7*E((t-arr-.31)/.10)
        if name=='W7':                                       # pulled towards the lens: same place on the picture, in front of his cap
            eye=CAMS['C3'][0]; near=1+(1.08/(C[1]-eye[1])-1)*E(u*1.7); C=add(eye,mul(sub(C,eye),near)); grow*=near
        for n,i in enumerate(chars):
            c,x,em=L[i]; sc=_pop(t,f0+step*n)
            if sc: out.append((c,add(C,(x*grow,0,0)),em*sc*grow,roll))
    return out

# ================================================================ fit to the real voices
# Everything above is the first timetable ("planned time"). Below it is laid on the real voice lengths ("real time").
# Every name a reader uses is in real time. NT(planned) -> real, OT(real) -> planned. A literal time in a reader needs NT().
import types, wave, array
from pathlib import Path
# line -> (file name in voice/lines if you bring your own voice, its length in s). No voices are in this repo.
LINES=dict(L1=('mas-3-d',.56),L2a=('mas-2-2',.73),L2b=('mas-2-3',.71),L3=('bapak-1-1',1.22),L4=('mas-2-4',1.43),
 L5=('bapak-2-2',1.83),L6=('mas-2-5',.56),L7=('bapak-1-4',.62),L8=('bapak-2-4',1.57),L9=('mas-1-8',.56),L10=('mas-2-7',.49),
 L11=('bapak-1-6',1.13),L12=('mas-1-5',.57),L13=('mas-1-9',.62),L14=('sopir-1-1',.76),L15=('bapak-1-7',1.31),L16=('bapak-1-8',1.98))
HALF=30/BPM
def _env(cut,dur):
    """loudness of one voice line, 30 values a second, 1 = its loudest. Reads voice/lines/<cut>.wav (mono, 16 bit)
    when there is one; else it makes syllables, about five a second, so the mouths still move."""
    p=Path(__file__).resolve().parent/'voice/lines'/(cut+'.wav')
    if not p.exists(): return [.25+.75*abs(math.sin(math.pi*5*i/30+.4)) for i in range(max(1,int(dur*30)))]
    with wave.open(str(p)) as f:
        rate=f.getframerate(); a=array.array('h',f.readframes(f.getnframes()))
    n=rate//30; v=[math.sqrt(sum(x*x for x in a[i:i+n])/n) for i in range(0,len(a),n)]
    top=max(v) or 1.; return [x/top for x in v]
ENV={k:_env(cut,d) for k,(cut,d) in LINES.items()}
_PLAN_LEN,_PLAN_VO=LEN,dict(VO)
LEN=16*4*60/BPM; N=int(math.ceil(LEN*FPS-1e-6))          # 16 bars at the music's own 125 BPM

def _anchors():
    starts={}; ends={}; shift=0.
    for k,(_,a,d,_w) in _PLAN_VO.items():
        nd=d-2*HALF if k=='L1' else max(d,LINES[k][1]); starts[a]=round(a+shift,3); ends[round(a+d,3)]=round(a+shift+nd,3); shift+=nd-d
    return {0.:0.,**ends,**starts,_PLAN_LEN:LEN},starts
_A,_STARTS=_anchors()
def _lin(x,pts):
    i=max(0,min(len(pts)-2,bisect.bisect_right([p[0] for p in pts],x)-1)); (a,b),(c,d)=pts[i],pts[i+1]
    return b+(x-a)*(d-b)/(c-a)
_P0=sorted(_A.items())
_HITKEYS=('dot','snap','peck1','peck2','palm1','brake1','palm2','sink','palm3','leave','seat2','seat3','cap','brake2','bok')
for _x in sorted([HIT[k] for k in _HITKEYS]+list(DARK)):    # hits and day changes sit on the half beat
    for _a in [a for a in _A if abs(a-_x)<.03 and a not in _STARTS]: del _A[_a]
    _A[_x]=round(round(_lin(_x,_P0)/HALF)*HALF,3)
_PTS=sorted(_A.items()); _BACK=[(b,a) for a,b in _PTS]
assert all(a[1]<b[1] for a,b in zip(_PTS,_PTS[1:])),'time runs backwards'
def NT(t): return _lin(t,_PTS)
def OT(t): return _lin(t,_BACK)

# the drawing code keeps running in planned time, in its own copy of the names
_O=dict(globals())
for _n,_f in list(_O.items()):
    if isinstance(_f,types.FunctionType) and _f.__globals__ is globals():
        _g=types.FunctionType(_f.__code__,_O,_f.__name__,_f.__defaults__,_f.__closure__); _O[_n]=_g
_O['LEN']=_PLAN_LEN
_O['VO']={k:(w,a,OT(NT(a)+LINES[k][1])-a,words) for k,(w,a,_,words) in _PLAN_VO.items()}   # mouths move as long as the voice

def _wrap(name):
    f=_O[name]
    def g(t,*a): return f(OT(t),*a)
    g.__name__=name; g.__doc__=f.__doc__; return g
for _n in ('camera','fov','basis','project','front_on','s','streetyaw','street','board_at','board_y','light','day',
           'mouth_of','tip','bob','mas','bapak','sopir','ayam','word1','crumb','words3d'):
    if _n=='mouth_of':
        def mouth_of(who,t,rest): return _O['mouth_of'](who,OT(t),rest)
    else: globals()[_n]=_wrap(_n)

_r=lambda t:round(NT(t),3)
_kv=lambda k:[(_r(a),v) for a,v in k]
VO={k:(w,_r(a),LINES[k][1],words) for k,(w,a,_,words) in _PLAN_VO.items()}
HIT={k:_r(v) for k,v in HIT.items()}; DARK=tuple(map(_r,DARK)); T_OUT=_r(T_OUT)
CAM,SPEED,STREETYAW,BAPAK,FRONT,SOPIRX,MUSIC=map(_kv,(CAM,SPEED,STREETYAW,BAPAK,FRONT,SOPIRX,MUSIC))
TEXT=[(_r(a),_r(b),*r) for a,b,*r in TEXT]; PILLS=[(_r(a),_r(b),x) for a,b,x in PILLS]
CUES=[(_r(t),n,d) for t,n,d in CUES]
W1_POP=tuple(None if a is None else _r(a) for a in W1_POP); CUT_AT=tuple(map(_r,CUT_AT))
GULPS=tuple((_r(a),_r(b)) for a,b in GULPS)
WORD3D={k:(x,a,b,(_r(f[0]),_r(f[1])),p,g,_r(arr)) for k,(x,a,b,f,p,g,arr) in WORD3D.items()}
