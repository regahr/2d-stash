"""Rebuild dull speech with Sidon v0.1 (MIT code and weights), on this computer's CPU. Called by clear_voice.py: repair.py job.json
job.json is a list of [file in, file out]. Out: 48 kHz mono, same length and same timing as the file that went in."""
import json, sys
import numpy as np, soundfile as sf, soxr, torch, transformers
from huggingface_hub import hf_hub_download
from scipy.signal import butter, sosfilt
from revision import REVISION
load = lambda n: torch.jit.load(hf_hub_download('sarulab-speech/sidon-v0.1', n, revision=REVISION), map_location='cpu').eval()
SR = 48000; PAD = 4800                                    # PAD: 0.3 s of silence before each line, at 16 kHz
soft = lambda s: np.convolve(np.abs(s), np.ones(240) / 240, 'same')[::48]
def main(job):
    hear, speak = load('feature_extractor_cpu.pt'), load('decoder_cpu.pt')
    pre = transformers.SeamlessM4TFeatureExtractor(feature_size=80, num_mel_bins=80, padding_value=1.0, sampling_rate=16000, stride=2)
    for src, dst in job:
        x, sr = sf.read(src, dtype='float32', always_2d=True); x = x.mean(1); n = len(x) * SR // sr
        if n > 30 * SR: sys.exit(f'{src}: longer than 30 s, cut it into lines first (it needs a lot of memory)')
        if not np.abs(x).max() > 0: sys.exit(f'{src}: silent file')
        w = soxr.resample(sosfilt(butter(2, 50, 'hp', fs=sr, output='sos'), x), sr, 16000)
        w = np.pad(.9 * w / np.abs(w).max(), (PAD, 24000)).astype('float32')
        with torch.inference_mode():
            f = pre(np.pad(w, (160, 160)), sampling_rate=16000, return_tensors='pt')['input_features']
            y = speak(hear(f)['last_hidden_state'].transpose(1, 2)).view(-1).numpy()
        ref = soft(soxr.resample(x, sr, SR)[:n]); s = PAD * 3   # line it up with the original by its loudness shape
        def fit(d): a = soft(y[s + d:s + d + n]); m = min(len(a), len(ref)); return float(np.dot(a[:m], ref[:m]))
        d = max(range(-1500, 3001, 48), key=fit); sf.write(dst, y[s + d:s + d + n], SR, subtype='FLOAT')
if __name__ == '__main__': main(json.load(open(sys.argv[1])))
