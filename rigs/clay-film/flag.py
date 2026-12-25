"""python flag.py -> flag.png: a plain two-colour flag. Draw your own mark here."""
import os
from PIL import Image,ImageDraw
im=Image.new('RGB',(732,512),(24,110,115)); ImageDraw.Draw(im).rectangle((0,256,732,512),fill=(240,232,214)); im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'flag.png'))
