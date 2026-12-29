"""Rega's remix (music/glow.wav, 100 BPM, drop at 1.955, soft part from 40.355) on the film: drop at 4.8 (tutor opens), soft part at 43.2 (the light). One bar out of the soft part at 50.4 so it ends with the film. Muffled 30.3 to 32.4 (stuck). Works on plain samples, piece by piece."""
import array, subprocess
R = 48000
def pcm(a, b, flt="anull"):
    return array.array("h", subprocess.check_output(["ffmpeg", "-v", "error", "-i", "music/glow.wav", "-af", f"atrim={a}:{b},asetpts=PTS-STARTPTS,{flt}", "-ac", "2", "-ar", str(R), "-f", "s16le", "-"]))
out = [0.0] * (60 * R * 2)
def put(x, at, gain=lambda t: 1.0):
    """gain(film time) is looked up every 48 samples (1 ms)"""
    o = round(at * R); n = min(len(x) // 2, 60 * R - o)
    for i in range(0, n, 48):
        g = gain((o + i) / R)
        if g: 
            for j in range(2 * i, 2 * min(i + 48, n)): out[2 * o + j] += x[j] * g
ramp = lambda t, a, b: 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)
stuck = lambda t: ramp(t, 30.2, 30.45) * (1 - ramp(t, 32.37, 32.4)); soft = lambda t: 1.5 if t >= 43.19 else 1.0
put(pcm(47.11, 49.96, "lowpass=f=420,volume=5dB"), 0, lambda t: ramp(t, 0, .9) * (1 - ramp(t, 2.6, 2.84)))
put(pcm(0, 47.57), 2.845, lambda t: (1 - stuck(t)) * soft(t) * (1 - ramp(t, 50.388, 50.4)))
put(pcm(27.3, 29.7, "lowpass=f=300,lowpass=f=300"), 30.145, lambda t: .8 * stuck(t))
put(pcm(49.943, 60.1), 50.388, lambda t: soft(t) * ramp(t, 50.388, 50.4) * (1 - ramp(t, 59.55, 59.97)))
b = array.array("h", (max(-32767, min(32767, int(v))) for v in out))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(R), "-ac", "2", "-i", "-", "music/film.wav"], input=b.tobytes(), check=True)
print("clipped samples", sum(1 for v in out if abs(v) > 32767))
