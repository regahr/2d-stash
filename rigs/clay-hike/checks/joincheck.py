"""Do joins hide, and does anything pop? Pictures that change much more than the pictures round them, and light that blinks.
python3 checks/joincheck.py LOOK          (the folder post.py look made)
Every time it names must be a change you planned (here: the trunk, the rock, his head coming up, the thud)."""
import glob, os, sys
from multiprocessing import Pool
from PIL import Image, ImageStat, ImageChops


def small(p):
    im = Image.open(p); im.draft("L", (270, 480)); return int(os.path.basename(p)[1:5]), im.convert("L").resize((90, 160))


if __name__ == "__main__":
    with Pool(4) as pool: pics = dict(pool.map(small, sorted(glob.glob(f"{sys.argv[1]}/l????.jpg")), 8))
    d = {i: ImageStat.Stat(ImageChops.difference(pics[i - 1], pics[i])).mean[0] for i in pics if i - 1 in pics}
    jumps = []
    for i in sorted(d):
        near = sorted(d[j] for j in range(i - 6, i + 7) if j != i and j in d)
        if near and d[i] > 6 and d[i] > 2.5 * near[len(near) // 2] + 1: jumps.append((round(i / 30, 2), round(d[i], 1)))
    print("sudden changes (second, change):", jumps)
    mean = {i: ImageStat.Stat(im).mean[0] for i, im in pics.items()}
    flick = [round(i / 30, 2) for i in sorted(pics) if i - 1 in pics and i + 1 in pics
             and (mean[i] - mean[i - 1]) * (mean[i + 1] - mean[i]) < 0 and min(abs(mean[i] - mean[i - 1]), abs(mean[i + 1] - mean[i])) > 1.5]
    print("light that goes up and down:", len(flick), flick[:20])
