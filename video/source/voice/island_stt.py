# Transcribe each speech island on its own (accurate text and times per phrase, even where takes pile up).
#   stt/bin/python voice2/island_stt.py A|B|C model      (THR=-47 for C: it has light background hiss, not silence)
import json, os, sys, wave, numpy as np
from faster_whisper import WhisperModel
sys.path.insert(0, ".")
from vad import env
R, model = sys.argv[1], sys.argv[2]
THR, GAP = float(os.environ.get("THR", -52)), float(os.environ.get("GAP", 0.18))
db, x, sr = env(f"voice2/rec{R}48k.wav")
on = db > THR; runs = []; i = 0
while i < len(on):
    if on[i]:
        j = i
        while j < len(on) and on[j]: j += 1
        runs.append([i, j]); i = j
    else: i += 1
merged = []
for r in runs:
    if merged and r[0] - merged[-1][1] < GAP * 100: merged[-1][1] = r[1]
    else: merged.append(r)
merged = [m for m in merged if m[1] - m[0] >= 8]
w = wave.open(f"voice2/rec{R}16k.wav"); x16 = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=4)
PROMPT = "K-pop, Seoul, Hallyu, BoA, noraebang, Seo Taiji and Boys, PSY, Gangnam Style, BTS, Dynamite, FIFTY FIFTY, Cupid, KCON, KATSEYE, HYBE, SM, YG, JYP, Koreatown, Solid, R&B, hearth, diffusion, hierarchical, stimulus, contagious, relocation."
out = []
for a, b in merged:
    s0 = max(0, int((a / 100 - 0.2) * 16000)); s1 = min(len(x16), int((b / 100 + 0.2) * 16000))
    segs, _ = m.transcribe(x16[s0:s1], language="en", beam_size=5, condition_on_previous_text=False, initial_prompt=PROMPT, vad_filter=False, temperature=[0.0], without_timestamps=True, max_new_tokens=int(40 + (b - a) / 100 * 12))
    text = " ".join(s.text.strip() for s in segs)
    out.append({"a": a / 100, "b": b / 100, "pk": float(db[a:b].max()), "text": text})
    print(f"[{a/100:7.2f}-{b/100:7.2f}] {text}", flush=True)
json.dump(out, open(f"voice2/rec{R}_islands.json", "w"), indent=1)
print("ISLANDS_DONE", R, len(out), flush=True)
