# Transcribe every edited clip so the cuts can be checked by reading.
import sys, json, wave, numpy as np
from faster_whisper import WhisperModel
sys.path.insert(0, "voice"); from edl import EDL
m = WhisperModel(sys.argv[1] if len(sys.argv) > 1 else "medium.en", device="cpu", compute_type="int8", cpu_threads=4)
only = sys.argv[2:]
for lb in EDL:
    if only and lb not in only: continue
    import subprocess
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"voice/clips/{lb}.wav", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    y16 = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
    y16 = np.concatenate([np.zeros(8000, np.float32), y16, np.zeros(8000, np.float32)])
    segs, _ = m.transcribe(y16, language="en", beam_size=5, condition_on_previous_text=False)
    print(f"{lb:18s}|", " ".join(s.text.strip() for s in segs), flush=True)
