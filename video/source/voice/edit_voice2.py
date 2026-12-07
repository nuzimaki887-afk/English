# Cut the best take of every line out of the recordings into clean, evenly processed clips.
# Recording A holds Sai's lines. Recording C holds Allen's lines in the voice we use now; it is kept as recorded
# (only a soft noise gate takes out the room rumble between words). Recording B, an older take of Allen's lines
# read by Sai, is no longer used; lines cut from B would get a lower pitch here.
#   wb/aenv/bin/python voice2/edit_voice2.py [label ...]      (run from the scratchpad folder)
# Writes voice2/clips/<label>.wav, voice2/voice.json, and wb/voice.js + wb/voice.json for the renderer.
import sys, os, json, wave, subprocess, tempfile, numpy as np
sys.path.insert(0, "."); sys.path.insert(0, "voice2")
from vad import env
from edl2 import EDL
from pitch import f0_track

SR = 48000
# Allen's voice (default "praat"): Praat's overlap-add resynthesis lowers the pitch and makes the vocal tract sound
# a little bigger, and keeps the words as clear as the original take. "ffmpeg" is the older tape-speed + rubberband way.
ALLEN_RATE = float(os.environ.get("ALLEN_RATE", "0.90"))
ALLEN_RB = float(os.environ.get("ALLEN_RB", "0.85"))
ALLEN_METHOD = os.environ.get("ALLEN_METHOD", "praat")      # "ffmpeg", "praat" or "none"
ALLEN_FORMANT = float(os.environ.get("ALLEN_FORMANT", "0.91"))  # praat: vocal-tract size
ALLEN_PITCH = float(os.environ.get("ALLEN_PITCH", "0.77"))      # praat: pitch ratio
OUTDIR = os.environ.get("OUTDIR", "voice2/clips")

REC = {}
SRC = {"A": "voice2/recA48k.wav", "B": "voice2/recB48k.wav", "C": "voice2/recC48k_gated.wav"}  # C: recC48k.wav after highpass + agate
for R in sorted({r for r, _ in EDL.values()}):
    db, x, sr = env(SRC[R]); assert sr == SR
    REC[R] = (db, x.astype(np.float64))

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

def grow(db, t, step, limit):
    """Move a cut point outward through the quiet around a take (the recordings are noise-gated, so the
    soft start and tail of a word sit just outside the loud part). Stop before any other speech."""
    i = int(round(t * 100)); dipped = False; n = 0
    while n < limit:
        j = i + step
        if j < 0 or j >= len(db): break
        if db[j] < -60: dipped = True
        if dipped and db[j] > -50: break       # that is the neighbouring take
        i = j; n += 1
    return i / 100

def overlap_add(a, b, n):
    if n <= 0 or len(a) < n or len(b) < n: return np.concatenate([a, b])
    mid = a[-n:] * ramp(n, False) + b[:n] * ramp(n)
    return np.concatenate([a[:-n], mid, b[n:]])

def level(y):
    hop = SR // 100; k = len(y) // hop
    return 20 * np.log10(np.sqrt((y[:k * hop].reshape(k, hop) ** 2).mean(1) + 1e-12))

def tighten(y, max_gap=0.55, keep=0.36, thr=-47):
    """Shorten long pauses inside a line."""
    hop = SR // 100; e = level(y); on = e > thr
    idx = np.where(on)[0]
    if len(idx) < 2: return y, 0.0
    cuts = []; first, last = idx[0], idx[-1]; i = first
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
        out = overlap_add(out[:a], out[b:], ms(12)); shift += (b - a)
    return out, shift / SR

def trim(y, lead=0.02, tail=0.07, thr=-58):
    e = level(y); on = np.where(e > thr)[0]
    if not len(on): return y
    a = max(0, int((on[0] / 100 - lead) * SR)); b = min(len(y), int(((on[-1] + 1) / 100 + tail) * SR))
    return faded(y[a:b], ms(8), ms(45))

def build(label):
    R, ps = EDL[label]; db, x = REC[R]
    items = list(ps); out = None; pending_gap = None
    for n, it in enumerate(items):
        if not isinstance(it, tuple): pending_gap = float(it); continue
        a, b = it
        is_first = out is None; is_last = n == len(items) - 1
        ta = T(a) if exact(a) else grow(db, T(a), -1, 5 if is_first else 2)
        tb = T(b) if exact(b) else grow(db, T(b), +1, 10 if is_last else 3)
        fin = ms(5) if exact(a) else ms(10)
        fout = ms(14) if exact(b) else (ms(50) if is_last else ms(20))
        seg = faded(x[int(ta * SR):int(tb * SR)], fin, fout)
        if is_first: out = seg
        elif pending_gap is not None: out = np.concatenate([out, np.zeros(int(pending_gap * SR)), seg])
        else: out = overlap_add(out, seg, ms(8))
        pending_gap = None
    return tighten(out)

def wwav(p, y):
    y = np.clip(y, -1, 1); w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y * 32767).astype("<i2").tobytes()); w.close()
def rwav(p):
    w = wave.open(p); assert w.getframerate() == SR and w.getnchannels() == 1
    return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768

TMP = tempfile.mkdtemp(prefix="ev2_")
def lower(y):
    """Allen's lower voice."""
    if ALLEN_METHOD == "none": return trim(y)
    if ALLEN_METHOD == "praat":
        import parselmouth
        from parselmouth.praat import call
        pad = np.zeros(SR // 4); snd = parselmouth.Sound(np.concatenate([pad, y, pad]), sampling_frequency=SR)
        f0 = snd.to_pitch(time_step=0.01, pitch_floor=75, pitch_ceiling=400).selected_array["frequency"]; f0 = f0[f0 > 0]
        med = float(np.median(f0)) if len(f0) else 160.0
        out = call(snd, "Change gender", 75, 400, ALLEN_FORMANT, med * ALLEN_PITCH, 1.0, 1.0)
        return trim(np.asarray(out.values[0], dtype=np.float64))
    pad = np.zeros(SR // 2); src = os.path.join(TMP, "in.wav"); dst = os.path.join(TMP, "out.wav")
    wwav(src, np.concatenate([pad, y, pad]))
    af = f"asetrate={SR}*{ALLEN_RATE},aresample={SR},atempo={1 / ALLEN_RATE:.5f},rubberband=pitch={ALLEN_RB}:formant=preserved:pitchq=quality,aresample={SR}"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-af", af, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)
    return trim(rwav(dst))

only = sys.argv[1:]
labels = [lb for lb in EDL if not only or lb in only]
raw = {}; saved = {}
for lb in labels:
    y, cut = build(lb); saved[lb] = cut
    raw[lb] = lower(y) if EDL[lb][0] == "B" else trim(y)

# One pass per voice so every line of that voice sounds the same: low cut, gentle compression, a little
# presence, then loudness to about -16 LUFS. One second of silence keeps lines apart.
CHAIN = "highpass=f=80,acompressor=threshold=-24dB:ratio=3:attack=6:release=120:makeup=3,equalizer=f=3200:t=q:w=1.2:g=2"
def process(lbs, tag):
    gap = np.zeros(SR); cat = []; spans = {}; pos = 0
    for lb in lbs:
        y = raw[lb]; spans[lb] = (pos + len(gap), pos + len(gap) + len(y)); cat += [gap, y]; pos += len(gap) + len(y)
    cat.append(gap); src = os.path.join(TMP, tag + "_raw.wav"); dst = os.path.join(TMP, tag + "_proc.wav")
    wwav(src, np.concatenate(cat))
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", "-i", src, "-af", CHAIN + ",loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    ln = f"loudnorm=I=-16:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-af", CHAIN + "," + ln + f",aresample={SR}", "-ar", str(SR), "-c:a", "pcm_s16le", dst], check=True)
    proc = rwav(dst)
    return {lb: proc[a:b] for lb, (a, b) in spans.items()}, m["input_i"]

done = {}
for R, tag in (("A", "sai"), ("B", "allen_b"), ("C", "allen")):
    lbs = [lb for lb in labels if EDL[lb][0] == R]
    if not lbs: continue
    d, lufs = process(lbs, tag); done.update(d)
    f0 = np.concatenate([f0_track(d[lb], SR) for lb in lbs])
    print(f"{tag}: {len(lbs)} lines, {sum(len(d[lb]) for lb in lbs) / SR:.1f} s, was {lufs} LUFS, median pitch {np.median(f0):.0f} Hz")

FPS = 30
os.makedirs(OUTDIR, exist_ok=True)
manifest = json.load(open("voice2/voice.json")) if only and os.path.exists("voice2/voice.json") else {}
for lb in labels:
    y = done[lb]; wwav(f"{OUTDIR}/{lb}.wav", y)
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
manifest = {lb: manifest[lb] for lb in EDL if lb in manifest}
if OUTDIR == "voice2/clips": json.dump(manifest, open("voice2/voice.json", "w"))
if not only and OUTDIR == "voice2/clips":
    json.dump(manifest, open("wb/voice.json", "w"))
    open("wb/voice.js", "w").write("// Recorded lines (Sai's and Allen's): length (s) and a mouth-open curve at 30 fps.\n// Made by voice2/edit_voice2.py.\nconst VOICE = " + json.dumps(manifest) + ";\n")
for lb in labels: print(f"{lb:20s} {manifest[lb]['dur']:6.2f}s" + (f"   (pauses shortened by {saved[lb]:.2f}s)" if saved[lb] > 0.01 else ""))
print("total:", round(sum(manifest[lb]["dur"] for lb in labels), 1), "s")
