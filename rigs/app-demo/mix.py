"""python3 mix.py <silent.mp4> <voice-dir> <out.mp4> [music.wav]  Voice lines go to their slots, small sounds on the visible actions, music (if any) dips under the voice."""
import os, subprocess, sys
vid, vdir, out = sys.argv[1:4]; music = sys.argv[4] if len(sys.argv) > 4 else None
S = os.environ["SOUND_STASH"] + "/sounds/"
SLOT = {1: (.35, 6.55), 2: (7.4, 2.6), 3: (10.4, 4.3), 4: (15.2, 3.8), 5: (19.45, 8.7), 6: (28.5, 3.7), 7: (32.6, 11.6), 8: (45.3, 4.9), 9: (50.8, 3.6), 10: (54.8, 3.8)}   # start, longest
T, C, N, P = "ui/r3_typing.wav", "ui/r3_click_send.wav", "ui/r3_click_new.wav", "ui/r3_pop_%d.wav"
CUE = [(4.8, C, .8), (7.3, T, .5), (8.4, C, .8), (10.3, T, .5), (12.0, N, .8), (12.9, P % 1, .6), (15.1, T, .5), (16.8, C, .8), (22.2, C, .8), (22.5, T, .5), (25.7, P % 2, .6), (27.6, C, .8), (32.4, C, .9),
  (34.8, "ui/r3_tap_1.wav", .7), *[(36.6 + .06 * i, P % (1 + i % 4), .45) for i in range(5)], (38.1, "ui/r3_tap_2.wav", .7), *[(40.2 + .06 * i, P % (1 + i % 4), .45) for i in range(4)], (41.4, "ui/r3_tap_3.wav", .7), (42.2, "air-and-whoosh/r6_morph_swell.wav", .7), (43.5, "ui/r6_text_chime.wav", .7),
  (45.2, T, .5), (48.0, N, .8), (48.6, "ui/r6_text_chime.wav", .4), (51.0, "ui/r3_tap_4.wav", .9), (51.9, P % 3, .6), (54.2, C, .8), (56.2, "ui/r3_snap_body.wav", .7), (57.0, P % 4, .7)]
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
def lift(p, want=-17):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "apad=whole_dur=4,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return want - float(o.rsplit("I:", 1)[1].split("LUFS")[0])
a, f, v = ["-i", vid], [], []; n = 1
# line 7 is cut into its phrases, each one lands on its picture: (from, to) in the line, start in the film
SEVEN = {"take": [(0, 1.6, 32.6), (1.6, 2.95, 34.6), (2.95, 5.7, 35.5), (5.7, 7.1, 38.0), (7.1, 10.1, 39.0), (10.1, 99, 42.35)]}
for i, (t, room) in SLOT.items():
    if i == 7:
        for a0, b0, at in SEVEN["take"]: a += ["-i", f"{vdir}/7.wav"]; f.append(f"[{n}]atrim={a0}:{b0},asetpts=PTS-STARTPTS,aresample=48000,volume={lift(vdir + "/7.wav"):.1f}dB,acompressor=threshold=0.12:ratio=2.5:attack=8:release=120:makeup=1.5,adelay={int(at * 1000)}:all=1[v7{n}]"); v.append(f"[v7{n}]"); n += 1
        continue
    p = f"{vdir}/{i}.wav"; d = dur(p); k = max(1, d / room)
    if k > 1.001: print("line", i, f"{d:.2f}s is longer than its room {room}s, sped up {k:.2f}")
    a += ["-i", p]; f.append(f"[{n}]aresample=48000,atempo={k:.4f},volume={lift(p):.1f}dB,acompressor=threshold=0.12:ratio=2.5:attack=8:release=120:makeup=1.5,adelay={int(t * 1000)}:all=1[v{i}]"); v.append(f"[v{i}]"); n += 1
f.append("".join(v) + f"amix={len(v)}:normalize=0,apad=whole_dur=60[voice]")
c = []
for t, s, g in CUE: a += ["-i", S + s]; f.append(f"[{n}]aresample=48000,volume={g * .35:.3f},adelay={int(t * 1000)}:all=1[c{n}]"); c.append(f"[c{n}]"); n += 1
f.append("".join(c) + f"amix={len(c)}:normalize=0,apad=whole_dur=60[fx]")
if music: a += ["-i", music]; f += [f"[{n}]aresample=48000,volume=-4dB,equalizer=f=2200:t=q:w=0.9:g=-3,apad=whole_dur=60[m]", "[voice]asplit[va][vb]", "[m][vb]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=350[md]", "[va][fx][md]amix=3:normalize=0[mix]"]
else: f.append("[voice][fx]amix=2:normalize=0[mix]")
f.append("[mix]volume=2.5dB,alimiter=limit=0.87:level=false,aresample=48000[a]")
subprocess.check_call(["ffmpeg", "-v", "error", "-y", *a, "-filter_complex", ";".join(f), "-map", "0:v", "-map", "[a]", "-t", "60", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
