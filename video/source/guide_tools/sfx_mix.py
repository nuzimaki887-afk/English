# Builds the sound-effects track for the video from a list of timed events.
#   python sfx_mix.py events.json out.wav [samples_dir]
# events.json: {"total": seconds, "events": [{"t": sec, "kind": "...", "dur": sec?}, ...]}
# If samples_dir has real recordings named <kind>.wav (e.g. applause.wav), those are used instead of the synth.
import json, sys, os
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 44100
spec = json.load(open(sys.argv[1])); out = sys.argv[2]; sdir = sys.argv[3] if len(sys.argv) > 3 else None
N = int((spec["total"] + 2) * SR)
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
rng = np.random.default_rng(7)

def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)
def hp(x, f, order=2): return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)
def lp(x, f, order=2): return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR

def pop():
	t = tt(0.12); f = 380 + 900 * (t / 0.12); ph = 2 * np.pi * np.cumsum(f) / SR
	return np.sin(ph) * np.exp(-t / 0.035) * 0.5 + hp(rng.standard_normal(len(t)), 3000) * np.exp(-t / 0.004) * 0.15
def shutter():
	out = np.zeros(int(0.25 * SR))
	for at, g in ((0.0, 0.8), (0.085, 0.6)):
		t = tt(0.06); click = bp(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t / 0.008) * g
		click += np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.015) * 0.25 * g
		i = int(at * SR); out[i:i + len(t)] += click
	return out * 0.55
def whoosh(d=0.55, rising=True):
	t = tt(d); n = rng.standard_normal(len(t)); env = np.sin(np.pi * t / d) ** 2
	lo = bp(n, 300, 1200); hi = bp(n, 1500, 6000); mix = t / d if rising else 1 - t / d
	return (lo * (1 - mix) + hi * mix) * env * 0.35
def pencil(d, level=0.05):
	t = tt(max(0.05, d)); n = bp(rng.standard_normal(len(t)), 2200, 7500)
	strokes = np.abs(np.sin(2 * np.pi * (5 + rng.random() * 3) * t + rng.random() * 6)) ** 1.5
	grain = 0.6 + 0.4 * lp(np.abs(rng.standard_normal(len(t))), 60) / 0.5
	env = np.minimum(1, t / 0.03) * np.minimum(1, (t[::-1]) / 0.05)
	return n * strokes * np.clip(grain, 0, 1.5) * env * level
def ding():
	t = tt(0.9); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / dcy) for f, a, dcy in ((1567.98, 0.5, 0.45), (2093.0, 0.3, 0.3), (3135.96, 0.15, 0.18))) * 0.42
def thump():
	t = tt(0.45); f = 40 + 90 * np.exp(-t / 0.05); ph = 2 * np.pi * np.cumsum(f) / SR
	return (np.sin(ph) * np.exp(-t / 0.18) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.03) * 0.3) * 0.55
def ticks(d):
	out = np.zeros(int(d * SR) + SR // 10); k = 0
	for at in np.arange(0, d, 0.06):
		t = tt(0.012); f = 2400 + 1600 * at / max(d, 0.1)
		c = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.003) * 0.12; i = int(at * SR); out[i:i + len(t)] += c; k += 1
	return out
def beep(f=880, d=0.16):
	t = tt(d); return np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.005) * np.exp(-t / (d * 0.6)) * 0.3
def sparkle():
	out = np.zeros(int(1.0 * SR))
	for k in range(12):
		at = rng.random() * 0.7; f = 2000 + rng.random() * 3000; t = tt(0.15)
		i = int(at * SR); out[i:i + len(t)] += np.sin(2 * np.pi * f * t) * np.exp(-t / 0.05) * 0.07
	return out

def ping():
	t = tt(1.4)
	x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((2350, 0.5, 0.6), (3720, 0.3, 0.35), (5480, 0.18, 0.22), (1175, 0.22, 0.8)))
	x += hp(rng.standard_normal(len(t)), 4000) * np.exp(-t / 0.003) * 0.3
	return x * 0.33
def ripple(d=1.8):
	t = tt(d); n = rng.standard_normal(len(t)); env = np.sin(np.pi * np.minimum(1, t / d)) ** 1.5
	sweep = bp(n, 350, 2200) * env * 0.22
	tone = sum(np.sin(2 * np.pi * f * t + 2.5 * np.sin(2 * np.pi * 0.8 * t)) for f in (523.25, 659.25, 783.99)) * env * 0.045
	return sweep + tone
def flick():
	t = tt(0.06); c = bp(rng.standard_normal(len(t)), 2000, 8000) * np.exp(-t / 0.006) * 0.55
	t2 = tt(0.6); f = 700 + 900 * t2 / 0.6; w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t2 / 0.3) * 0.05 * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * t2))
	out = np.zeros(len(t2)); out[:len(t)] += c; return out + w
def tada():
	t = tt(1.3); out = np.zeros(len(t))
	for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
		st = int(i * 0.07 * SR); u = t[:len(t) - st]
		out[st:] += (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(4 * np.pi * f * u)) * np.exp(-u / 0.55) * 0.075
	return out
def step():
	t = tt(0.12); return lp(rng.standard_normal(len(t)), 450) * np.exp(-t / 0.018) * 0.22

samples = {}
if sdir and os.path.isdir(sdir):
	for f in os.listdir(sdir):
		if f.endswith(".wav"):
			sr, x = wavfile.read(os.path.join(sdir, f)); x = x.astype(np.float32)
			if x.ndim > 1: x = x.mean(axis=1)
			x /= (np.abs(x).max() + 1e-9)
			if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
			samples[f[:-4]] = x

def place(x, t, gain=1.0, pan=0.0):
	i = int(t * SR); n = min(len(x), N - i)
	if n <= 0 or i < 0: return
	L[i:i + n] += x[:n] * gain * (1 - max(0, pan)); R[i:i + n] += x[:n] * gain * (1 + min(0, pan))

for e in spec["events"]:
	k, t = e["kind"], e["t"]
	if k in samples: place(samples[k] * e.get("gain", 0.5), t); continue
	if k == "pop": place(pop(), t, 1.0, pan=rng.uniform(-0.3, 0.3))
	elif k == "shutter": place(shutter(), t, 2.4)
	elif k == "whooshIn": place(whoosh(0.5, False), t, 0.8)
	elif k == "whooshOut": place(whoosh(0.6, True), t, 0.8)
	elif k == "whoosh": place(whoosh(0.45, True), t, 0.6)
	elif k == "pencil": place(pencil(e.get("dur", 0.5), 0.045), t)
	elif k == "scribble": place(pencil(e.get("dur", 0.5), 0.065), t)
	elif k == "ding": place(ding(), t)
	elif k in ("impact", "thump"): place(thump(), t, 0.55)
	elif k == "ticks": place(ticks(e.get("dur", 1)), t)
	elif k == "beep": place(beep(880), t)
	elif k == "beepHi": place(beep(1320, 0.5), t)
	elif k == "sparkle": place(sparkle(), t)
	elif k == "ping": place(ping(), t)
	elif k == "ripple": place(ripple(e.get("dur", 1.8)), t)
	elif k == "swish": place(whoosh(0.3, True), t, 0.45)
	elif k == "flick": place(flick(), t)
	elif k == "tada": place(tada(), t)
	elif k == "step": place(step(), t, 0.8, pan=rng.uniform(-0.2, 0.2))

st = np.stack([L, R], 1)
peak = np.abs(st).max() + 1e-9
st = np.tanh(st / max(peak, 1.0) * 1.2) * 0.85  # gentle limiter
wavfile.write(out, SR, (st * 32767).astype(np.int16))
print("wrote", out, f"{N / SR:.1f}s peak_in={peak:.2f} events={len(spec['events'])} samples={list(samples)}")
