# Transcribe a finished video and check that every scripted line is heard where the timing says it is.
#   stt/bin/python verify_final8.py model video.mp4 timing.json
import sys, re, json, subprocess, difflib, numpy as np
from faster_whisper import WhisperModel
model, video, timing = sys.argv[1:4]
m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=4)
raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"])
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ").replace("&", " and ")).split()
T = json.load(open(timing)); bad = 0; n = 0
PROMPT = "K-pop, Seoul, Hallyu, BoA, Seo Taiji and Boys, PSY, Gangnam Style, BTS, Dynamite, KATSEYE, HYBE, KCON, noraebang, Koreatown, FIFTY FIFTY, Cupid, diffusion."
for sc in T:
    for b in sc["beats"]:
        a0 = max(0, b["at"] - 0.35); a1 = b["at"] + (b["len"] or 4) + 0.45
        seg = np.concatenate([np.zeros(4000, np.float32), x[int(a0 * 16000):int(a1 * 16000)], np.zeros(4000, np.float32)])
        segs, _ = m.transcribe(seg, language="en", beam_size=5, condition_on_previous_text=False, temperature=[0.0], initial_prompt=PROMPT)
        heard = " ".join(s.text.strip() for s in segs)
        A, B = norm(b["text"]), norm(heard); r = difflib.SequenceMatcher(None, A, B).ratio(); n += 1
        diff = [f"{tag}:{' '.join(A[i1:i2])}>{' '.join(B[j1:j2])}" for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B).get_opcodes() if tag != "equal"]
        ok = r > 0.93
        if not ok: bad += 1
        print(f"{'OK ' if ok else '?? '}{b['at']:7.2f} {b['who']:5s}| {heard}" + (f"\n        DIFF {diff}" if diff else ""), flush=True)
print("VERIFY_FINAL_DONE", n, "lines,", bad, "to check")
