"""After the render: the golden grade, bloom, grain, vignette, then the words and day pills from timeline.py.
python3 words.py RAWDIR OUTDIR name:t,..."""
import os, sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timeline as T

FONT = os.environ.get('ANGKOT_FONT') or str(HERE / 'fonts/TitanOne-Regular.ttf')      # Titan One, SIL OFL
INK, CREAM = (43, 29, 25), (255, 243, 220)
FONTS = {}
GRADE = 1.
rng = np.random.default_rng(5)


def font(size):
    if size not in FONTS:                                              # no file: Pillow's own free font (10.1 or newer)
        FONTS[size] = ImageFont.truetype(FONT, size) if Path(FONT).is_file() else ImageFont.load_default(size)
    return FONTS[size]


def grade(c, k=GRADE):
    """The golden grade, carried over from my hiking film: teal in the shadows, amber in the light, a little more contrast."""
    lum = np.clip(c @ np.array((.2126, .7152, .0722), np.float32), 0, 1)[..., None]
    g = c + .28 * (c * c * (3 - 2 * c) - c)
    g = g + (1 - lum) ** 2 * np.array((-.05, .045, .085), np.float32) + lum ** 1.3 * np.array((.06, .012, -.075), np.float32)
    return np.clip(c + k * (g - c), 0, 1).astype(np.float32)


def finish(im):
    im = im.convert('RGB').resize((1080, 1920), Image.LANCZOS)
    a = grade(np.asarray(im, np.float32) / 255)
    bright = Image.fromarray((np.clip((a - .85) / .15, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28))
    a = 1 - (1 - a) * (1 - np.asarray(bright, np.float32) / 255 * .25)
    yy, xx = np.mgrid[0:1920, 0:1080]
    r = ((xx - 540) / 540) ** 2 + ((yy - 960) / 960) ** 2
    a *= (1 - .18 * np.clip((r - .4) / 1.4, 0, 1))[..., None]
    a += rng.normal(0, .0075, a.shape[:2])[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def overlay(im, t):
    d = ImageDraw.Draw(im)
    for a, b, txt, x, anc, y, size in T.TEXT:
        if a <= t < b:
            while font(size).getlength(txt) > 950: size -= 2
            d.text((x, y), txt, font=font(size), fill=CREAM, anchor={'l': 'lm', 'r': 'rm', 'c': 'mm'}[anc], stroke_width=7, stroke_fill=INK)
    for a, b, txt in T.PILLS:
        if a <= t < b:
            w = font(50).getlength(txt) + 60
            d.rounded_rectangle([540 - w / 2, 286, 540 + w / 2, 362], radius=38, fill=INK)
            d.text((540, 324), txt, font=font(50), fill=CREAM, anchor='mm')
    return im


if __name__ == '__main__':
    raw, out, items = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    for item in items.split(','):
        name, t = item.rsplit(':', 1)
        overlay(finish(Image.open(raw / (name + '.png'))), float(t)).save(out / (name + '.png'))
