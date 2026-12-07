# Transcribe windows of a finished video's audio (to confirm the voice lands where the timing says).
#   stt/bin/python checkmix.py model video.mp4 a-b [a-b ...]
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device="cpu", compute_type="int8", cpu_threads=4)
raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", sys.argv[2], "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"])
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
for r in sys.argv[3:]:
    a, b = map(float, r.split("-")); seg = x[int(a * 16000):int(b * 16000)]
    segs, _ = m.transcribe(seg, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    out = []
    for s in segs:
        out.append(f"[{a + s.start:.1f}] {s.text.strip()}")
    print(r, "\n  " + "\n  ".join(out), flush=True)
