"""Writes every sprite as SVG: python3 export.py svg    Then PNG previews and tight crops: node crop.mjs svg png"""
import sys,os,math
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from catch_me import *
OUT=sys.argv[1] if len(sys.argv)>1 else 'svg';os.makedirs(OUT,exist_ok=True)
def save(name,body,title,box=(-600,-700,1200,1100)):
    x,y,w,h=box;open(f'{OUT}/{name}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}"><title>{title}</title>{body}</svg>\n')
NOW[0]=1.6   # a moment when nobody blinks
fl=lambda x,y,n=0:N('float',flt(x,y,40,n,.42))
# ---- dad: hip x, hip y, lean, head turn, (eyes, mouth, worry, look), (left hand, right hand), feet, head shift, body width | float x, y, stars
F1=((-150,40),(-150,20))
DAD={
'scared-with-float':('dad, shoulders in the water, holding the float',(0,150,0,0,('shut','tight',3,0),((-36,8),(36,8)),None,(0,2)),(0,8,0)),
'looking-up-with-float':('dad, holding the float, looking up at her',(0,150,0,0,('open','flat',5,9),((-36,8),(36,8)),None,(0,0)),(0,8,0)),
'startled':('dad, arms thrown up',(0,-4,0,-8,('wide','oh',6,0),((-117,-209),(117,-194))),None),
'face-in-water':('dad, face down to blow bubbles',(0,88,50,64,('shut','blow',4,2),((2,26),(118,26))),None),
'proud':('dad, hands on hips, big grin',(0,6,0,0,('happy','laugh',0,8),((-58,-4),(58,-4))),None),
'kick-with-float':('dad, lying flat, kicking, one star',(0,23,82,60,('shut','tight',3,0),((250,2),(292,2)),((-150,25),(-150,35)),(0,0)),(272,8,1)),
'stomping':('dad, marching off angry',(0,3,0,0,('down','tight',-7,9),((-28,-28),(28,-28)),None,(0,0),.74),None),
'oof':('dad, float shoved into his belly',(0,6,-9,0,('wide','oh',6,9),((-98,-108),(73,-147)),None,(0,0),.74),(34,-46,2)),
'giving-in':('dad, eyes shut, sigh, takes the float',(0,6,0,12,('shut','tight',6,1),((-26,-44),(34,-44)),None,(0,18),.74),(4,-46,2)),
'gliding':('dad, swimming flat without the float',(0,22,82,60,('happy','smile',0,0),((255,8),(285,14)),F1),None),
'arms-up':('dad, he did it',(0,6,0,0,('happy','laugh',0,0),((-80,-204),(80,-204))),None),
'ready-to-catch':('dad, arms open for the jump',(0,6,0,0,('wide','laugh',0,9),((-158,-74),(162,-90))),None)}
for k,(title,a,f) in DAD.items():
    s,arms,_=man(*a);save('dad-'+k,s+(fl(*f) if f else '')+arms,title)
# ---- girl: x, y, (eyes, mouth, brows, look), (left hand, right hand), size, turn, feet, elbow sides, head turn | pigtail lift
GIRL={
'catch-me':('girl, arms out, about to jump',(('happy','laugh',None,-5),((-66,26),(66,26)),1,0,((-15,168),(15,168))),0),
'flinch':('girl, a tiny scared moment, one foot back',(('wide','tight',-5,-3),((-28,42),(28,42)),1,0,((-11,168),(31,142))),0),
'strict':('girl, hands on hips, frown',(('open','frown',6,-6),HIPS),0),
'folded-arms':('girl, arms folded',(('open','frown',4,-5),FOLD,1,0,None,(-1,1),-6),0),
'one-eyebrow':('girl, arms folded, one eyebrow up',(('open','frown','raise',-7),FOLD,1,0,None,(-1,1),3),0),
'blowing':('girl, showing how to blow bubbles',(('shut','blow',None,0),((-56,74),(27,96)),1,0,None,(1,-1),-16),0),
'scared':('girl, eyes shut, hands together',(('shut','tight',-4,0),((-9,72),(9,72)),1,0,((-11,168),(11,168))),0),
'laughing':('girl, she laughs again',(('happy','laugh',None,-5),HIPS,1,0,((-11,168),(11,168))),0),
'jumping':('girl, in the air',(('happy','laugh',None,-4),((-64,6),(64,18)),1,-13,((-28,146),(30,142))),18)}
for k,(title,a,lift) in GIRL.items():
    TAIL[1]=lift;save('girl-'+k,girl_(0,0,*a),title)
TAIL[1]=0
# the wrist tap: "I'm waiting". Both arms go on top of the body, the finger knocks on the bare wrist
def wrist_tap(face=('open','frown',6,-7),turn=-9):
    a,b=((-62,54),(-40,47));s=girl_(0,0,face,(None,None),1,0,None,(1,-1),turn)
    s+=N('arm_left',seg((-22,54),a,32,32,11,-1,SUIT,SKIN,8.5))+N('arm_right',seg((22,54),b,32,35,11,-1,SUIT,SKIN,-8))
    return s+N('knock',''.join(P(f'M{-53+24*math.cos(q):.1f} {44+24*math.sin(q):.1f} l{12*math.cos(q):.1f} {12*math.sin(q):.1f}',w=4) for q in(-2.7,-2.1,-1.5)))
save('girl-wrist-tap',wrist_tap(),'girl, finger on her bare wrist: I am waiting')
# ---- together
s,arms,_=man(0,6,0,0,('happy','laugh',0,9),((96,-31),(126,-49)))
save('hug',N('dad',s)+N('girl',girl_(102,-149,('happy','laugh',None,0),((-58,66),(50,100)),.9,6,((-24,150),(8,160))))+arms,'the catch: both laugh')
# ---- props
for n in range(4):save(f'float-{n}-stars',flt(0,0,40,n,.42),f'swim float, {n} stars')
save('star',star(0,0,24),'star');save('duck',duck(0,0,0),'rubber duck')
for n,c in(('green','#7BC47F'),('yellow',CAP),('purple','#B58BD6'),('pink','#E88BB0')):save('swimmer-'+n,swimmer(0,0,c,.2,1),f'child swimming past, {n} cap')
save('splash-small',splash(.22,0,0,0,.75),'small splash');save('splash-big',splash(.3,0,0,0,1.7),'big splash')
save('bubbles',bubbles(1,0,0),'bubbles');save('lifeguard',lifeguard(),'lifeguard on his chair')
# ---- the pool, four times of day. Water line y=0, floor y=170, the deck starts at x=250
for n,c in(('morning','#FBEBC2'),('day',WL),('afternoon','#F9D9A0'),('evening','#C9D3E8')):
    b=back(1,95,c)+rail()+deck()+front(1)
    save(f'pool-{n}',b,f'the pool, {n}',(-520,-440,1120,630))
save('pool-day-tall',back(1,95,WL)+rail()+deck()+front(1),'the pool, day, upright',(-205,-643,600,1067))
print(len(os.listdir(OUT)),'sprites')
