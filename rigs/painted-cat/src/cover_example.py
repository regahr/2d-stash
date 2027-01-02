"""Covers: a moment of the film without its words, moved down, and one line in the film's own letters (inside the profile grid)."""
import os, sys; os.environ['K'] = '1'; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '.'))
import film as F, skia as sk, numpy as np
real = F.say; F.say = lambda *a, **k: None
def make(out, t, line, size, y, dy, zoom=None):
    a = F.image(t); im = sk.Image.fromarray(a, colorType=sk.kRGBA_8888_ColorType)
    s = sk.Surface(1080, 1920); c = s.getCanvas()
    if zoom:                                                                    # the eyes: bigger and in the middle
        k, ex, ey, tx, ty = zoom; c.drawColor(sk.Color(*[int(v) for v in a[300, 900, :3]])); c.translate(tx-ex*k, ty-ey*k); c.scale(k, k); c.drawImage(im, 0, 0, F.SM); c.resetMatrix()
    else:                                                                       # more wall above, soft, without streaks
        q = sk.Paint(ImageFilter=sk.ImageFilters.Blur(70, 0, sk.TileMode.kClamp)); c.drawImageRect(im, sk.Rect.MakeXYWH(0, 2, 1080, 40), sk.Rect.MakeXYWH(0, -20, 1080, dy+80), F.SM, q)
        m = sk.Paint(Shader=sk.GradientShader.MakeLinear([sk.Point(0, 0), sk.Point(0, 50)], [0x00000000, 0xFF000000])); c.saveLayer(sk.Rect.MakeXYWH(0, dy, 1080, 1920)); c.translate(0, dy); c.drawImage(im, 0, 0)
        m.setBlendMode(sk.BlendMode.kDstIn); c.drawRect(sk.Rect.MakeWH(1080, 1920), m); c.restore()
    w = sk.Font(F.S.HAND, size).measureText(line); assert w < 980 and y-size > 240, (line, w)
    real(c, 'cat', line, 540, y, size); s.makeImageSnapshot().save(out, sk.kJPEG, 94); print(out, round(w))
make('cover/cover-1.jpg', 2.6, 'My cat said no.', 142, 395, 190)
make('cover/cover-2.jpg', 4.9, 'I wanted to study.', 122, 375, 275)
make('cover/cover-3.jpg', 12.75, 'Bed. Now.', 220, 800, 0, (2.1, 376, 1046, 540, 1180))
