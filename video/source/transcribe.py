# Local speech-to-text with word timings (nothing leaves this machine except the one-time model download).
#   stt/bin/python transcribe.py audio.wav model out.json
import sys, json, time, wave
import numpy as np
from faster_whisper import WhisperModel
audio, model_name, out = sys.argv[1:4]
m = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
t0 = time.time()
w = wave.open(audio); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
segs, info = m.transcribe(x, language="en", word_timestamps=True, vad_filter=False, beam_size=5,
    condition_on_previous_text=False,
    initial_prompt="Umm, so, uh, like... the the K-pop, K-pop spread. Hey everyone! I'm Sai. Seoul, Hallyu, noraebang, Seo Taiji, PSY, Gangnam Style, BTS, Dynamite, KCON, KATSEYE, HYBE, Cheonggyecheon, Heunginjimun.")
res = []
for s in segs:
    res.append({"start": s.start, "end": s.end, "text": s.text, "words": [{"w": w.word, "s": w.start, "e": w.end, "p": w.probability} for w in s.words]})
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text}", flush=True)
json.dump(res, open(out, "w"), indent=1)
print("done in", round(time.time() - t0, 1), "s", file=sys.stderr)
