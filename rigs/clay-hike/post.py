"""After the render: the golden grade, the glow of the lamps, rain, the rock that wipes the picture, then words, day signs and the end card.
  python3 post.py look RAW LOOK [procs]                  RAW holds the render folders A/, B/ and C/ (those you have)
  python3 post.py words LOOK OUT en|id|none [n,n,...]    pictures with words, as PNG
  python3 post.py movie LOOK OUT.mp4 en|id|none [SOUND.wav]
Fonts and a logo are yours to bring (all optional): FONT_WORDS=a.ttf FONT_CARD=b.ttf LOGO=logo.png"""
import glob, json, math, os, random, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = 1062                                                        # 35.4 s at 30 pictures a second
WIPE = (8.80, 9.20)                                                  # the rock edge passes: stage B before it, stage C behind it
WIPE_ROCK = os.path.join(HERE, "wipe_rock.jpg")                      # a strip of the wet rock face, rendered by this engine


def ramp(x, a, b): return min(1., max(0., (x - a) / (b - a)))


# ------------------------------------------------------------------ part 1
def grade(c):
    """stills2 / lib colour.py, 'golden': the same numbers for every picture."""
    lum = np.clip(c @ np.array((.2126, .7152, .0722), "f4"), 0, 1)[..., None]
    c = c + .28 * (c * c * (3 - 2 * c) - c)
    c = c + (1 - lum) ** 2 * np.array((-.05, .045, .085), "f4") + lum ** 1.3 * np.array((.06, .012, -.075), "f4")
    h, w = c.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w * .72)) ** 2 + ((yy - h / 2) / (h * .72)) ** 2)
    return np.clip(c * (1 - .18 * np.clip(r - .45, 0, 1) ** 1.5)[..., None], 0, 1).astype("f4")


def blur(a, sigma):
    r = max(1, int(round(sigma)))
    for _ in range(3):
        for ax in (0, 1):
            pad = [(r + 1, r) if k == ax else (0, 0) for k in range(2)]
            s = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax, dtype="f8"); n = a.shape[ax]
            a = ((s.take(range(2 * r + 1, 2 * r + 1 + n), axis=ax) - s.take(range(0, n), axis=ax)) / (2 * r + 1)).astype("f4")
    return a


def bloom(a, glass, metal, strength, dots):
    """still.py bloom: light from the lit glass, and a point for each far lamp. dots are in a 540 x 960 picture."""
    h, w = glass.shape; k = w / 540.
    if glass.max() > .05:
        soft = 1. - np.exp(-(1.3 * blur(glass, 1.6 * k) + 2.2 * blur(glass, 4.5 * k) + 3.0 * blur(glass, 12 * k) + 2.0 * blur(glass, 28 * k)))
        s = (soft * strength * (1. - .55 * glass) * (1. - .88 * metal))[..., None]
        a = 1. - (1. - a) * (1. - np.clip(s * np.array((.80, 1.0, .22), "f4"), 0, 1))
    for dx, dy, hp, gain in dots:
        px, py = dx * k, dy * k
        if hp > 60 or gain <= 0 or not (-10 < px < w + 10 and -10 < py < h + 10): continue
        sc = max(1.25, min(2.6, .09 * hp)) * k; R = int(14 * sc) + 1
        x0, x1, y0, y1 = max(0, int(px) - R), min(w, int(px) + R), max(0, int(py) - R), min(h, int(py) + R)
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; d2 = (xx - px) ** 2 + (yy - py) ** 2
        part = a[y0:y1, x0:x1]
        if hp < 24:
            core = (np.exp(-d2 / (2 * sc * sc)) * min(1., (24 - hp) / 10) * min(1., gain))[..., None]
            part = part * (1 - core) + np.array((.90, 1.0, .50), "f4") * core
        halo = np.exp(-d2 / (2 * (3.6 * sc) ** 2))[..., None] * (.55 * strength + .12) * gain
        a[y0:y1, x0:x1] = 1. - (1. - part) * (1. - np.clip(halo * np.array((.80, 1.0, .22), "f4"), 0, 1))
    return a


_R = random.Random(5)
STREAKS = [(_R.random(), _R.random(), _R.uniform(.6, 1.3)) for _ in range(900)]


def rain_amount(p):
    """(how many streaks, how strong): first drops from 8.00, full in the storm, thin and gold as it breaks, gone at 14.40."""
    if p < 8.0 or p >= 14.4: return 0, 0.
    if p < 9.0: return int(30 + 250 * ramp(p, 8.0, 9.0)), .22 + .18 * ramp(p, 8.0, 9.0)
    if p < 11.9: return 900, .46
    return int(900 - 600 * ramp(p, 11.9, 13.0)), .40 * (1 - ramp(p, 13.0, 14.4))


def rain(img, T, face):
    n, alpha = rain_amount(T)
    if not n or alpha <= .01: return img
    lay = Image.new("L", img.size, 0); d = ImageDraw.Draw(lay); W, H = img.size; k = W / 1080
    fx, fy, fr = (face[0] * k, face[1] * k, face[2] * k * 1.5) if face else (-999, -999, 0)
    for i in range(n):
        x, y, s = STREAKS[i]
        Y = (y * H + T * 2100 * s * k) % (H + 120) - 60; X = (x * (W + 300) - 150 + Y * .30) % (W + 60) - 30
        if i % 3 == 0 and (X - fx) ** 2 + (Y - fy) ** 2 < fr * fr: continue          # a third fewer over his face
        ln = 46 * s * k
        d.line([(X, Y), (X + ln * .29, Y + ln)], fill=int(255 * alpha * min(1., s)), width=max(1, int(round(1.6 * k * s))))
    return Image.composite(Image.new("RGB", img.size, (214, 222, 236)), img, lay)


def stage_of(n):
    return "A" if n < 105 else "B" if n < 270 else "C"


# ------------------------------------------------------------------ the rock edge that wipes the picture
def _band(W, H_):
    """A strip of wet rock, dark, its two edges broken, smeared along its own way."""
    bw = int(W * .56)
    tex = np.asarray(Image.open(WIPE_ROCK).convert("RGB").resize((bw, H_), Image.LANCZOS), "f4") / 255. * .50
    rg = random.Random(12); rows = 17

    def wavy():
        pts = [rg.uniform(-1, 1) for _ in range(rows)]
        return np.interp(np.linspace(0, rows - 1, H_), np.arange(rows), pts)
    left, right = wavy() * W * .045, wavy() * W * .045
    x = np.arange(bw)[None, :]; soft = W * .012
    alpha = np.clip((x - (W * .05 + left[:, None])) / soft, 0, 1) * np.clip(((bw - W * .05 + right[:, None]) - x) / soft, 0, 1)
    smear = max(3, int(W * .10))                                     # it is moving: the whole strip is drawn out sideways

    def drag(a):
        pad = [(0, 0), (smear, smear)] + [(0, 0)] * (a.ndim - 2)
        c = np.cumsum(np.pad(a, pad, mode="constant" if a.ndim == 2 else "edge"), axis=1, dtype="f8")
        return ((c[:, smear:] - c[:, :-smear]) / smear).astype("f4")
    a2 = drag(alpha.astype("f4")); t2 = drag(tex)
    w = a2.shape[1]
    if t2.shape[1] != w: t2 = t2[:, :w] if t2.shape[1] > w else np.pad(t2, ((0, 0), (0, w - t2.shape[1]), (0, 0)), mode="edge")
    return t2, np.clip(a2, 0, 1)


def wipe(b_img, c_img, T):
    """Right to left at one even speed. Before the edge the log, behind it the storm ridge."""
    W, H_ = b_img.size
    tex, alpha = _band(W, H_); bw = tex.shape[1]
    u = (T + 1 / 60 - WIPE[0]) / (WIPE[1] - WIPE[0])
    cx = W + bw * .5 - u * (W + bw)
    out = np.array(b_img, "f4") / 255.
    new = np.asarray(c_img, "f4") / 255.
    edge = int(round(min(max(cx, 0), W)))
    out[:, edge:] = new[:, edge:]
    x0 = int(round(cx - bw / 2)); lo, hi = max(0, x0), min(W, x0 + bw)
    if hi > lo:
        a = alpha[:, lo - x0:hi - x0, None]
        out[:, lo:hi] = out[:, lo:hi] * (1 - a) + tex[:, lo - x0:hi - x0] * a
    return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype("u1"))


# ------------------------------------------------------------------ part 1: the look of each picture
def graded(src, i, meta):
    a = np.asarray(Image.open(f"{src}/f{i:04d}.jpg").convert("RGB"), "f4") / 255.
    a = grade(a)

    def mask(slot):
        p = f"{src}/m{slot}{i:04d}.jpg"
        return np.asarray(Image.open(p).convert("L"), "f4") / 255. if os.path.exists(p) else np.zeros(a.shape[:2], "f4")
    g = mask("g"); g[g < .08] = 0
    hide = 8.88 <= i / 30 <= 9.12 or (stage_of(i) == "C" and i < 289)    # no far lamps through the rock, none before 9.63 s
    a = bloom(a, g, mask("k"), meta["glow"], [] if hide else meta["dots"])
    img = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("u1")).resize((1080, 1920) if a.shape[1] > 720 else (720, 1280), Image.LANCZOS)
    return rain(img, i / 30, meta.get("face"))


def look_one(job):
    i, raw, dst, metas = job
    stage = stage_of(i)
    if WIPE[0] <= i / 30 < WIPE[1] and os.path.exists(f"{raw}/B/f{i:04d}.jpg") and os.path.exists(f"{raw}/C/f{i:04d}.jpg"):
        b, c = graded(f"{raw}/B", i, metas["B"][i]), graded(f"{raw}/C", i, metas["C"][i])
        wipe(b, c, i / 30).save(f"{dst}/l{i:04d}.jpg", quality=94); return i
    if os.path.exists(f"{raw}/{stage}/f{i:04d}.jpg"):
        graded(f"{raw}/{stage}", i, metas[stage][i]).save(f"{dst}/l{i:04d}.jpg", quality=94); return i
    return None


def load_meta(d):
    out = {}
    for p in sorted(glob.glob(f"{d}/meta_*.json")):
        out.update({int(k): v for k, v in json.load(open(p)).items()})
    return out


def look(raw, dst, procs=4):
    os.makedirs(dst, exist_ok=True)
    metas = {s: load_meta(f"{raw}/{s}") for s in "ABC"}
    jobs = [(i, raw, dst, {s: {i: m[i]} for s, m in metas.items() if i in m}) for i in range(FRAMES)]
    with Pool(procs) as pool: made = [i for i in pool.imap_unordered(look_one, jobs, 4) if i is not None]
    json.dump({i: metas[stage_of(i)][i] for i in sorted(made)}, open(f"{dst}/meta_film.json", "w"))
    print("looked", len(made), "of", FRAMES)


# ------------------------------------------------------------------ part 2: words, day signs, the light, the end card
FONT_WORDS, FONT_CARD, LOGO = (os.environ.get(k) for k in ("FONT_WORDS", "FONT_CARD", "LOGO"))
LIME, INK, WHITE, GREY = (212, 255, 63), (11, 12, 14), (241, 242, 240), (201, 205, 210)
# id, film time from and to, English, Bahasa, box on 1080x1920, letter size
WORDS = [("V1", 0.0, 1.95, "That's where|I'm going.", "Aku mau|ke sana.", (190, 292, 890, 500), 96),
         ("V2", 12.1, 13.9, "No, no,|no, nooo!", "Eh, eh,|eh, eeeh!", (320, 330, 960, 600), 124),
         ("V3", 29.0, 30.65, "That'll do|for today.", "Segini|dulu, deh.", (190, 330, 890, 552), 100)]
# a line said by a real voice: from, to, words, the second each word starts
SAID = {"id": (12.1, 14.2, "Eh, eh,|aduh!", [12.10, 12.75, 13.65])}
PILLS = [(2.15, 3.33, "DAY 1", "HARI 1", False), (25.2, 26.6, "DAY 1 DONE", "HARI 1 BERES", True)]
PILL_BOX = {False: (366, 700, 686, 796), True: (330, 440, 850, 536)}
BALL, PASS, LOGO_T, MARK_AT, MARK_D = 31.1, [31.1, 31.25, 31.4, 31.55], 31.8, (357, 348), 96
# the end card: English, Bahasa, box, letter size, weight, from when, colour, colour of the last word
CARD = (("Hard goals,|cut into days.", "Gunungnya gede,|naiknya dicicil.", (120, 440, 960, 648), 96, 620, 32.0, WHITE, LIME),
        ("learnhalve.com", "learnhalve.com", (120, 676, 960, 730), 48, 500, 32.4, GREY, GREY))
K = 720 / 1080
FONTS = {}


def font(px, weight=0):
    if (px, weight) not in FONTS:
        path = FONT_CARD if weight else FONT_WORDS
        if path:
            f = ImageFont.truetype(path, px)
            if weight:
                try: f.set_variation_by_axes([weight])
                except OSError: pass                                 # not a variable font
        else:
            if not FONTS: print("no FONT_WORDS / FONT_CARD: using Pillow's own font. No fonts are shipped here.", flush=True)
            f = ImageFont.load_default(px)
        FONTS[px, weight] = f
    return FONTS[px, weight]


def speech(img, key, T, lang):
    _, a, b, en, idn, box, pen = key; parts = (en if lang == "en" else idn).split("|")
    if key[0] == "V2" and lang in SAID: parts = SAID[lang][2].split("|")
    d = ImageDraw.Draw(img); x0, y0, x1, y1 = (v * K for v in box); px = int(pen * K)
    while px > 16 and max(d.textlength(q, font=font(px)) for q in parts) > (x1 - x0): px -= 1
    f = font(px); shown, total = 99, 0
    if key[0] == "V2":                                              # word by word on his voice, a short shake
        shown = 1 + int(ramp(T, a, a + 1.25) * 3.999)
        if lang in SAID: shown = sum(T >= t - 1e-6 for t in SAID[lang][3])
        if T < a + .4: x0 += 10 * K * math.sin(T * 95); x1 += 10 * K * math.sin(T * 95)
    for i, line in enumerate(parts):
        words = line.split(" "); wide = d.textlength(line, font=f); x = (x0 + x1) / 2 - wide / 2
        for w_ in words:
            total += 1
            if total > shown: break
            d.text((x, y0 + px * (.55 + 1.06 * i)), w_, font=f, fill=WHITE, anchor="lm", stroke_width=max(2, round(6 * K)), stroke_fill=INK)
            x += d.textlength(w_ + " ", font=f)


def pill(img, text, done, T, start, end):
    s = 3; f = font(int(60 * K) * s); wide = f.getlength(text) / s
    w, h = int(wide + 110 * K), int(96 * K)
    lay = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=h * s / 2, fill=INK + (255,))
    r, cx, cy = 30 * K * s, 48 * K * s, h * s / 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=LIME, width=round(6 * K * s), fill=LIME if done else None)
    if done: d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .4), (cx + r * .5, cy - r * .35)], fill=INK, width=round(6 * K * s), joint="curve")
    d.text((90 * K * s, cy), text, font=f, fill=WHITE, anchor="lm")
    grow = min(1., .6 + .4 * ramp(T, start, start + .12)) * (1 - ramp(T, end - .12, end))
    if grow < .05: return
    small = lay.resize((max(1, int(w * grow)), max(1, int(h * grow))), Image.LANCZOS)
    box = PILL_BOX[done]; mid = (box[0] + box[2]) / 2 * K, (box[1] + box[3]) / 2 * K
    img.paste(small, (int(mid[0] - small.width / 2), int(mid[1] - small.height / 2)), small)


def dot(img, x, y, r, glow=1.):
    R = int(r * 4) + 2                                             # r is given in this picture's own dots
    lay = Image.new("L", (R * 2, R * 2), 0); ImageDraw.Draw(lay).ellipse([R - r * 2, R - r * 2, R + r * 2, R + r * 2], fill=int(150 * glow))
    lay = lay.filter(ImageFilter.GaussianBlur(r * .9))
    img.paste(Image.new("RGB", lay.size, LIME), (int(x - R), int(y - R)), lay)
    ImageDraw.Draw(img).ellipse([x - r, y - r, x + r, y + r], fill=LIME)


def ball(img, T, caps):
    """The lime light leaves lantern 1, goes over 2, 3, 4 and becomes the round mark. caps: the four caps on 1080x1920."""
    if not BALL - .25 <= T < LOGO_T or not caps: return
    for i in range(1, 4):
        if T >= PASS[i]: dot(img, caps[i][0] * K, caps[i][1] * K, 7.5 * K, .9)
    if T < BALL: x, y = caps[0]; dot(img, x * K, y * K, (13.5 * ramp(T, BALL - .25, BALL) + 1.5) * K); return
    if T >= PASS[-1]: u = ramp(T, PASS[-1], LOGO_T); u = u * u * (3 - 2 * u); a, b, lift = caps[3], MARK_AT, 60
    else:
        i = max(k for k in range(3) if PASS[k] <= T); u = ramp(T, PASS[i], PASS[i + 1]); u = u * u * (3 - 2 * u); a, b, lift = caps[i], caps[i + 1], 40
    r = 10 + (MARK_D / 2 - 10) * (ramp(T, PASS[-1] + .08, LOGO_T) ** 2)
    dot(img, (a[0] + (b[0] - a[0]) * u) * K, (a[1] + (b[1] - a[1]) * u - lift * math.sin(math.pi * u)) * K, r * K)


def end(img, T, lang):
    if T < LOGO_T: return
    mk = int(round(MARK_D * K)); cx, cy = MARK_AT[0] * K, MARK_AT[1] * K; d = ImageDraw.Draw(img)
    if LOGO:                                                         # a 640 px tall file: mark in the left square, name from x = 800
        im = Image.open(LOGO).convert("RGBA"); sc = mk / 640
        mark = im.crop((0, 0, 640, 640)).resize((mk, mk), Image.LANCZOS); img.paste(mark, (int(round(cx - mk / 2)), int(round(cy - mk / 2))), mark)
        name = im.crop((800, 0, im.width, 640)); name = name.resize((int(round(name.width * sc)), mk), Image.LANCZOS)
        cut = int(name.width * ramp(T, LOGO_T, LOGO_T + .3))
        if cut > 1:
            part = name.crop((0, 0, cut, mk)); img.paste(part, (int(round(cx - mk / 2 + 800 * sc)), int(round(cy - mk / 2))), part)
    else:
        d.ellipse([cx - mk / 2, cy - mk / 2, cx + mk / 2, cy + mk / 2], fill=LIME)       # your mark goes here
    for en, idn, box, px, weight, t0, col, accent in CARD:
        if T < t0: continue
        parts = (en if lang == "en" else idn).split("|"); x0, y0, x1, y1 = (v * K for v in box); size = int(px * K)
        while size > 14 and max(d.textlength(q, font=font(size, weight)) for q in parts) > (x1 - x0): size -= 1
        f = font(size, weight)
        for i, line in enumerate(parts):
            top = y0 + (y1 - y0) / len(parts) * (i + .5); x = (x0 + x1) / 2 - d.textlength(line, font=f) / 2
            last = line.split(" ")[-1]; head = line[:len(line) - len(last)]
            d.text((x, top), head, font=f, fill=col, anchor="lm")
            d.text((x + d.textlength(head, font=f), top), last, font=f, fill=accent if i == len(parts) - 1 else col, anchor="lm")


def with_words(i, look_dir, meta, lang):
    global K
    img = Image.open(f"{look_dir}/l{i:04d}.jpg").convert("RGB"); T = i / 30
    if lang == "none": return img
    K = img.width / 1080                                              # words, sign and logo are drawn at the picture's own size
    for key in WORDS:
        if key[1] <= T < (SAID[lang][1] if key[0] == "V2" and lang in SAID else key[2]): speech(img, key, T, lang)
    for a, b, en, idn, done in PILLS:
        if a <= T < b: pill(img, en if lang == "en" else idn, done, T, a, b)
    ball(img, T, meta.get(i, {}).get("caps"))
    end(img, T, lang)
    return img


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "look": look(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 4)
    else:
        look_dir, out, lang = sys.argv[2:5]; meta = load_meta(look_dir)
        have = sorted(int(os.path.basename(p)[1:5]) for p in glob.glob(f"{look_dir}/l*.jpg"))
        if mode == "words":
            os.makedirs(out, exist_ok=True)
            pick = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else have
            for i in pick: with_words(i, look_dir, meta, lang).save(f"{out}/s{i:04d}.png")
        else:
            missing = FRAMES - len(have)
            if missing: raise SystemExit(f"{missing} pictures are missing: render all of A, B and C first")
            size = "%dx%d" % Image.open(f"{look_dir}/l0000.jpg").size
            wav = ["-i", sys.argv[5], "-c:a", "aac", "-b:a", "160k", "-shortest"] if len(sys.argv) > 5 else []
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", size, "-r", "30", "-i", "-", *wav,
                                   "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
            for i in have: ff.stdin.write(with_words(i, look_dir, meta, lang).tobytes())
            ff.stdin.close()
            if ff.wait(): raise SystemExit("ffmpeg failed")
            print(out)
