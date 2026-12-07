# Transcribe every edited clip and compare it with the script line, so bad cuts show up by reading.
#   stt/bin/python voice2/verify2.py [model] [label ...]
import sys, re, json, subprocess, difflib, numpy as np
from faster_whisper import WhisperModel
sys.path.insert(0, "voice2"); sys.path.insert(0, "wb")
from edl2 import EDL
from rerecord_script import numbered
TEXT = {r[4]: r[5] for r in numbered()}
m = WhisperModel(sys.argv[1] if len(sys.argv) > 1 else "medium.en", device="cpu", compute_type="int8", cpu_threads=4)
only = sys.argv[2:]
import os
CLIPS = os.environ.get("CLIPS", "voice2/clips")
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ").replace("&", " and ")).split()
out = {}
for lb in EDL:
    if only and lb not in only: continue
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{CLIPS}/{lb}.wav", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
    y = np.concatenate([np.zeros(8000, np.float32), y, np.zeros(8000, np.float32)])
    segs, _ = m.transcribe(y, language="en", beam_size=5, condition_on_previous_text=False, temperature=[0.0],
                           initial_prompt="K-pop, Seoul, Hallyu, BoA, Seo Taiji and Boys, PSY, Gangnam Style, BTS, Dynamite, KATSEYE, HYBE, KCON, noraebang, Koreatown, FIFTY FIFTY, Cupid, diffusion.")
    heard = " ".join(s.text.strip() for s in segs); out[lb] = heard
    a, b = norm(TEXT[lb]), norm(heard)
    r = difflib.SequenceMatcher(None, a, b).ratio()
    diff = [f"{tag}:{' '.join(a[i1:i2])}>{' '.join(b[j1:j2])}" for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes() if tag != "equal"]
    print(f"{'OK ' if r > 0.97 else '?? '}{lb:20s}| {heard}" + (f"\n      DIFF {diff}" if diff else ""), flush=True)
json.dump(out, open("voice2/verify_out.json" if not only and CLIPS == "voice2/clips" else "voice2/verify_part.json", "w"), indent=1)
print("VERIFY_DONE")
