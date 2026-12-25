"""From picture(t) to a video file, with nothing but ffmpeg. Fast moments can be looked at several times inside one picture, like an open shutter, so steel and cloth blur."""
import subprocess
import time

import numpy as np


def film(picture, out, start, stop, w, h, fps=30, samples=lambda t: 1, shutter=.45, crf=17):
    """picture(t) gives an RGBA array of h x w. samples(t): how many looks for this moment (1 calm, 6 to 16 for a strike)."""
    if w % 2 or h % 2:
        raise SystemExit(f'{w}x{h}: width and height must be even. Try scale .5 or .25')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
                          '-c:v', 'libx264', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(round(start * fps), round(stop * fps)):
        t = i / fps
        n = max(1, samples(t))
        if n == 1:
            im = picture(t)[:, :, :3]
        else:                                                            # light adds up, colour numbers do not: average in linear light
            s = sum((picture(t + shutter / fps * k / n)[:, :, :3].astype(np.float32) / 255) ** 2.2 for k in range(n)) / n
            im = (s ** (1 / 2.2) * 255 + .5).astype(np.uint8)
        p.stdin.write(np.ascontiguousarray(im).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit('ffmpeg stopped')
    print(f'{out}: {stop - start:.1f} s of film in {time.time() - t0:.0f} s')


def jumps(picture_small, seconds, fps=60):
    """Does the picture jump where one part hands over to the next? Give a small picture function and the seconds of the joins."""
    e = 1 / fps
    d = lambda a, b: float(np.abs(a.astype(np.float32) - b.astype(np.float32)).mean())
    for s in seconds:
        a, b, x, y, z = (picture_small(s + q) for q in (-2 * e, -e - 1e-4, -1e-4, 1e-4, e + 1e-4))
        before, over, after = d(a, b), d(x, y), d(y, z)
        print(f'{s:6.2f}  before {before:5.2f}  over the join {over:5.2f}  after {after:5.2f}', '  <-- look' if over > 1 and over > 1.3 * max(before, after) else '')
