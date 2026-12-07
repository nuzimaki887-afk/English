# Places the recorded line clips (voice2/clips) on the video timeline and mixes them over the sound effects, which dip under the voice.
#   python voice_mix.py cues.json sfx.wav out_mix.wav [out_voice_only.wav]
# cues.json: {"total": seconds, "lines": [{"t": seconds, "clip": "label"}, ...]}
import json, sys, os, wave
import numpy as np
from scipy.signal import resample_poly
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
cues = json.load(open(sys.argv[1])); sfx_path = sys.argv[2]; out = sys.argv[3]
voice_out = sys.argv[4] if len(sys.argv) > 4 else None

def clip(label):
    w = wave.open(os.path.join(HERE, "clips", label + ".wav"))
    y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768
    return resample_poly(y, 147, 160)  # 48 kHz -> 44.1 kHz

sr, sfx = wavfile.read(sfx_path); assert sr == SR
sfx = sfx.astype(np.float64) / 32768
if sfx.ndim == 1: sfx = np.stack([sfx, sfx], 1)
N = max(len(sfx), int((cues["total"] + 1) * SR))
if len(sfx) < N: sfx = np.vstack([sfx, np.zeros((N - len(sfx), 2))])
voice = np.zeros(N)
for c in cues["lines"]:
    y = clip(c["clip"]); i = int(round(c["t"] * SR))
    j = min(N, i + len(y)); voice[i:j] += y[:j - i]

# ducking: follow the voice level (fast down, slow back up) and lower the effects by up to 7 dB
hop = SR // 100; k = N // hop
lvl = np.sqrt((voice[:k * hop].reshape(k, hop) ** 2).mean(1) + 1e-12)
act = np.clip((20 * np.log10(lvl) + 45) / 15, 0, 1)
sm = np.zeros(k); g = 0.0
for i in range(k):
    g = g + (act[i] - g) * (0.35 if act[i] > g else 0.04); sm[i] = g
duck = 10 ** (-7 * sm / 20)
duck = np.interp(np.arange(N), np.arange(k) * hop + hop / 2, duck)
mix = sfx * duck[:, None] + voice[:, None] * 0.98
peak = np.abs(mix).max()
if peak > 0.97: mix *= 0.97 / peak
wavfile.write(out, SR, (mix * 32767).astype(np.int16))
if voice_out: wavfile.write(voice_out, SR, (np.clip(voice, -1, 1) * 32767).astype(np.int16))
print("mixed", len(cues["lines"]), "lines,", round(N / SR, 2), "s, peak", round(float(peak), 3))
