"""python3 index.py -> index.jpg : every pose of the map with its name.  uv run --no-project --with pillow python index.py"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H=Path(__file__).resolve().parent; P=json.loads((H/'poses.json').read_text()); f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',30)
L=[(2,5),(2,3),(3,4),(5,6),(6,7)]; n=5; w=400
im=Image.new('RGB',(n*w,-(-len(P)//n)*(w+50)),'white'); d=ImageDraw.Draw(im)
for i,(k,v) in enumerate(P.items()):
    x,y=i%n*w,i//n*(w+50); j=json.loads((H/f"joints/{v['joints']}.json").read_text()); q=w/j['w']
    im.paste(Image.open(H/f"pictures/{v['joints']}.jpg").resize((w,w)),(x,y+50)); d.text((x+10,y+10),k,font=f,fill='#111')
    pt=lambda a:(x+j['pts'][a][0]*q,y+50+j['pts'][a][1]*q)
    for a,b in L: d.line([pt(a),pt(b)],fill='#D4FF3F',width=6)
    for a in range(2,8): c=pt(a); d.ellipse([c[0]-7,c[1]-7,c[0]+7,c[1]+7],fill='#E5261F')
im.save(H/'index.jpg',quality=85)
