"""python3 mix_end.py <silent.mp4> <music.wav> <out.mp4> <line.wav>  Song at full level plus the small sounds of mix.py; the voice only says the end line, each phrase on its picture, and the song dips under it."""
import os, re, subprocess, sys
vid, music, out, line = sys.argv[1:5]
END = [(0, .62, 54.75), (.62, 1.95, 55.6), (2.24, 3.93, 56.95)]   # from, to in the line, start in the film: Halve / Hard goals / cut into days
src = open("mix.py").read(); ns = {"os": os}
exec(src[src.index('S = "'):src.index("SLOT =")] + src[src.index("T, C, N, P ="):src.index("dur = lambda")], ns)
a, f, c = ["-i", vid, "-i", music], [], []
for n, (t, s, g) in enumerate(ns["CUE"], 2):
    a += ["-i", ns["S"] + s]; f.append(f"[{n}]aresample=48000,volume={g * .5:.3f},adelay={int(t * 1000)}:all=1[c{n}]"); c.append(f"[c{n}]")
v = []
for a0, b0, at in END:
    n += 1; a += ["-i", line]; f.append(f"[{n}]atrim={a0}:{b0},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.015,afade=t=out:st={b0 - a0 - .04:.3f}:d=0.04,volume=VOLdB,volume={3 if at > 56 else 0}dB,acompressor=threshold=0.12:ratio=2.5:attack=8:release=120:makeup=1.5,adelay={int(at * 1000)}:all=1[v{n}]"); v.append(f"[v{n}]")
o = subprocess.run(["ffmpeg", "-hide_banner", "-i", line, "-af", "apad=whole_dur=4,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
f = [x.replace("VOLdB", f"{-13 - float(o.rsplit('I:', 1)[1].split('LUFS')[0]):.1f}dB") for x in f]
f.append("".join(v) + f"amix={len(v)}:normalize=0,apad=whole_dur=60[voice]")
f += ["".join(c) + f"amix={len(c)}:normalize=0,apad=whole_dur=60[fx]", "[1]aresample=48000,apad=whole_dur=60[m]", "[voice]asplit[va][vb]", "[m][vb]sidechaincompress=threshold=0.04:ratio=2.2:attack=30:release=350[md]", "[va][md][fx]amix=3:normalize=0[mix]"]
base = ";".join(f)
def loud(extra):
    o = subprocess.run(["ffmpeg", "-hide_banner", *a, "-filter_complex", base + ";[mix]" + extra + "ebur128=peak=true[a]", "-map", "[a]", "-t", "60", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
g = -14 - loud("")
fin = f"[mix]volume={g:.2f}dB,alimiter=limit=0.84:level=false,aresample=48000[a]"
subprocess.check_call(["ffmpeg", "-v", "error", "-y", *a, "-filter_complex", base + ";" + fin, "-map", "0:v", "-map", "[a]", "-t", "60", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out])
print("gain", round(g, 2))
