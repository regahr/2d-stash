"""python3 example.py          writes out/example.html: open it, it plays in a loop
python3 example.py preview    also writes preview.png (needs Playwright, see the README)
Two grey-box prints stand in for your own pictures. The times are the ones of the braid film."""
import json, os, subprocess, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from photo_flash import FPS, flash, land, pop, placed, scaled

FLASH, FLASH2, TOTAL = .6, 3.35, 5.2                       # the film: 11.6 and 14.35
FONT = "'DIN Condensed','Oswald','Arial Narrow',sans-serif"


def card(people, colour):
    """your picture goes where the coloured window is"""
    heads = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#EFB78F"/><rect x="{x - r}" y="{y + r}" width="{2 * r}" height="{1610 - y - r}" rx="60" fill="#FFD45E"/>'
                    for x, y, r in people)
    return ('<rect x="52" y="322" width="1000" height="1480" rx="10" fill="#33141F" opacity=".18"/>'
            f'<rect x="30" y="290" width="1020" height="1500" rx="12" fill="#FFFDF5"/><rect x="70" y="330" width="940" height="1280" fill="{colour}"/>'
            f'{heads}<text x="540" y="1730" font-family="{FONT}" font-weight="700" font-size="92" text-anchor="middle" fill="#33141F">PICTURE DAY</text>')


FIRST = card([(720, 700, 170), (360, 1080, 150)], '#3D78B8')
SECOND = card([(500, 1100, 170)], '#4F8CCB')


def word(t, s, t0):
    sx, sy = pop(t, t0)
    return scaled(f'<text x="540" y="345" font-family="{FONT}" font-weight="700" font-size="100" text-anchor="middle" fill="#33141F">{s}</text>', sx, sy, 540, 310)


def frame(t):
    if t < FLASH: return '<rect width="1080" height="1920" fill="#8F9FD0"/>' + flash(t, FLASH)
    o = '<rect width="1080" height="1920" fill="#F6E2BE"/>'
    o += placed(FIRST, *land(t, FLASH + .07, FLASH + .40, scale=(1.0, .84), turn=(0.0, -2.0)))
    if t >= FLASH2 + .05:                                  # the second print drops on top of the first
        k, r = land(t, FLASH2 + .05, FLASH2 + .20)
        o += placed(SECOND, .84 * k, r)
    if t >= FLASH2 + .10: o += word(t, 'RETAKE', FLASH + .2)
    elif t >= FLASH + .2: o += word(t, 'FRIDAY', FLASH + .2)
    return o + flash(t, FLASH) + flash(t, FLASH2, hold=1, fade=5, peak=.85)


def svg(t):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920">{frame(t)}</svg>'


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    frames = [svg(i / FPS) for i in range(round(TOTAL * FPS))]
    open(os.path.join(HERE, 'out/example.html'), 'w').write(
        '<!doctype html><meta charset="utf-8"><title>Photo flash</title><style>body{margin:0;background:#000;display:grid;place-items:center;height:100vh}'
        f'svg{{height:100vh}}</style><div id="s"></div><script>const F={json.dumps(frames)};let t0;'
        f'function go(t){{t0??=t;document.getElementById("s").innerHTML=F[Math.floor((t-t0)/1000*{FPS})%F.length];requestAnimationFrame(go)}}requestAnimationFrame(go)</script>\n')
    print(len(frames), 'frames -> out/example.html')
    if 'preview' in sys.argv:
        stills = [FLASH + .03, FLASH + .2, FLASH + 1.5, FLASH2 + .10, FLASH2 + 1.0]
        open(os.path.join(HERE, 'out/stills.json'), 'w').write(json.dumps([svg(t) for t in stills]))
        subprocess.run(['node', os.path.join(HERE, 'preview.mjs')], check=True)
