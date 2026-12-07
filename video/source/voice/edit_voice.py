# Cut Sai's best takes out of the raw recording into clean, evenly processed line clips.
#   python3 voice/edit_voice.py            (run from the scratchpad folder)
# Writes voice/clips/<label>.wav, voice/voice.json, and wb/voice.js + wb/voice.json for the renderer.
import sys, os, json, wave, subprocess, numpy as np
sys.path.insert(0, "."); sys.path.insert(0, "voice")
from vad import env
from edl import EDL

SR = 48000
db, x, sr = env("voice/rec48k.wav")
assert sr == SR
x = x.astype(np.float64)
ROOM = x[int(233.8 * SR):int(235.9 * SR)]  # background room sound, used to fill inserted pauses

def T(v): return float(str(v).rstrip("x"))
def exact(v): return isinstance(v, str)
def ms(n): return int(SR * n / 1000)

def ramp(n, up=True):
    r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, max(n, 1)))
    return r if up else r[::-1]

def faded(seg, fin, fout):
    seg = seg.copy()
    if fin: seg[:fin] *= ramp(fin)
    if fout: seg[-fout:] *= ramp(fout, False)
    return seg

def room(n):
    reps = int(np.ceil(n / len(ROOM))) + 1
    r = np.tile(ROOM, reps)[:n].copy()
    f = min(ms(20), n // 2)
    if f: r[:f] *= ramp(f); r[-f:] *= ramp(f, False)
    return r

def speech_edges(a, b, thr=-42):
    seg = db[int(a * 100):int(b * 100)]
    on = np.where(seg > thr)[0]
    # ignore lone blips: need 3 frames in a row
    good = [i for i in on if i + 2 < len(seg) and (seg[i:i + 3] > thr).all()]
    if not good: return a, b
    lo = good[0]; hi = max(i for i in on if i <= len(seg) - 1 and (seg[max(0, i - 2):i + 1] > thr).all())
    return a + lo / 100, a + (hi + 1) / 100

def overlap_add(a, b, n):
    """Join two clips with an n-sample crossfade."""
    if n <= 0 or len(a) < n or len(b) < n: return np.concatenate([a, b])
    mid = a[-n:] * ramp(n, False) + b[:n] * ramp(n)
    return np.concatenate([a[:-n], mid, b[n:]])

def tighten(y, max_gap=0.50, keep=0.32, thr=-40):
    """Shorten long pauses inside a line."""
    hop = SR // 100; k = len(y) // hop
    e = 20 * np.log10(np.sqrt((y[:k * hop].reshape(k, hop) ** 2).mean(1) + 1e-12))
    on = e > thr
    idx = np.where(on)[0]
    if len(idx) < 2: return y
    cuts = []
    first, last = idx[0], idx[-1]
    i = first
    while i < last:
        if not on[i]:
            j = i
            while j < last and not on[j]: j += 1
            if (j - i) / 100 > max_gap:
                drop = (j - i) / 100 - keep
                a = i * hop + int((keep / 2) * SR)
                cuts.append((a, a + int(drop * SR)))
            i = j
        else: i += 1
    out = y; shift = 0
    for a, b in cuts:
        a -= shift; b -= shift
        out = overlap_add(out[:a], out[b:], ms(15)); shift += (b - a)
    return out

def build(label, ps):
    items = list(ps)
    # trim line ends to the actual speech (with a little air), unless the edge is an exact cut
    first, last = items[0], items[-1]
    a0, b1 = first[0], last[1]
    if not exact(a0):
        lo, _ = speech_edges(T(a0), T(a0) + 1.2); a0 = max(T(a0), lo - 0.07)
    if not exact(b1):
        _, hi = speech_edges(T(b1) - 1.2, T(b1)); b1 = min(T(b1), hi + 0.14)
    items[0] = (a0, first[1]) if len(items) > 1 else (a0, b1)
    if len(items) > 1: items[-1] = (last[0], b1)
    out = None; pending_gap = None
    for n, it in enumerate(items):
        if not isinstance(it, tuple): pending_gap = float(it); continue
        a, b = it
        is_first = out is None; is_last = n == len(items) - 1
        fin = ms(4) if exact(a) else (ms(12) if is_first else ms(10))
        fout = ms(4) if exact(b) else (ms(70) if is_last else ms(25))
        seg = faded(x[int(T(a) * SR):int(T(b) * SR)], fin, fout)
        if is_first: out = seg
        elif pending_gap is not None:
            g = room(int(pending_gap * SR))
            out = np.concatenate([out, g * 1.0, seg]) if len(g) else np.concatenate([out, seg])
        else:
            out = overlap_add(out, seg, ms(6) if exact(a) else ms(10))
        pending_gap = None
    return tighten(out)

os.makedirs("voice/clips", exist_ok=True)
labels = list(EDL)
raw = {lb: build(lb, EDL[lb]) for lb in labels}

# Process everything in one pass so every line sounds the same: low cut, light noise reduction,
# gentle compression, then loudness to about -16 LUFS. One second of silence keeps lines apart.
gap = np.zeros(SR)
cat = []; spans = {}; pos = 0
for lb in labels:
    y = raw[lb]; spans[lb] = (pos + len(gap), pos + len(gap) + len(y)); cat += [gap, y]; pos += len(gap) + len(y)
cat.append(gap)
cat = np.concatenate(cat)
def wwav(p, y):
    y = np.clip(y, -1, 1); w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y * 32767).astype("<i2").tobytes()); w.close()
def rwav(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768
wwav("voice/_cat_raw.wav", cat)
chain = "highpass=f=85,afftdn=nr=10:nf=-48:tn=1,acompressor=threshold=-24dB:ratio=3:attack=6:release=120:makeup=3,equalizer=f=3200:t=q:w=1.2:g=2"
r = subprocess.run(["ffmpeg", "-hide_banner", "-y", "-i", "voice/_cat_raw.wav", "-af", chain + ",loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
js = r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1]; m = json.loads(js)
ln = f"loudnorm=I=-16:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", "voice/_cat_raw.wav", "-af", chain + "," + ln + ",aresample=48000", "-ar", "48000", "-c:a", "pcm_s16le", "voice/_cat_proc.wav"], check=True)
proc = rwav("voice/_cat_proc.wav")

FPS = 30
manifest = {}
for lb in labels:
    a, b = spans[lb]; y = proc[a:b]
    wwav(f"voice/clips/{lb}.wav", y)
    # mouth: loudness per video frame -> 0..1. Overall level sets how wide; dips between syllables close it a bit.
    n = int(np.ceil(len(y) / SR * FPS)); ds = []
    for i in range(n):
        c = int((i + 0.5) * SR / FPS); w = y[max(0, c - ms(16)):c + ms(16)]
        ds.append(20 * np.log10(np.sqrt((w ** 2).mean() + 1e-12)) if len(w) else -90)
    ds = np.array(ds); p95 = np.percentile(ds, 95)
    absv = np.clip((ds - (p95 - 22)) / 22, 0, 1)
    locmax = np.array([ds[max(0, i - 3):i + 4].max() for i in range(n)])
    rel = np.clip((ds - (locmax - 9)) / 9, 0, 1)
    raw_v = (absv * (0.45 + 0.55 * rel)) ** 1.1
    raw_v = np.append(raw_v[1:], 0.0)  # lips lead the sound by a frame
    envv = []; prev = 0.0
    for v in raw_v:
        prev = prev * 0.3 + v * 0.7 if v > prev else prev * 0.5 + v * 0.5
        envv.append(round(float(prev), 2))
    manifest[lb] = {"dur": round(len(y) / SR, 3), "env": envv}
json.dump(manifest, open("voice/voice.json", "w"))
json.dump(manifest, open("wb/voice.json", "w"))
open("wb/voice.js", "w").write("// Sai's recorded lines: length (s) and a mouth-open curve at 30 fps. Made by voice/edit_voice.py.\nconst VOICE = " + json.dumps(manifest) + ";\n")
for f in ("voice/_cat_raw.wav",): os.remove(f)
print("integrated in:", m["input_i"], "LUFS")
for lb in labels: print(f"{lb:18s} {manifest[lb]['dur']:6.2f}s")
print("total Sai speech:", round(sum(v["dur"] for v in manifest.values()), 1), "s")
