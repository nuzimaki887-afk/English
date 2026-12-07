# Speech islands (from loudness) with the words whisper heard in each, to choose takes and cut points.
#   wb/aenv/bin/python voice2/islands.py A|B [t0 t1] [gap_s] [thr_db]
import json, sys, numpy as np
sys.path.insert(0, ".")
from vad import env
R = sys.argv[1]; db, x, sr = env(f"voice2/rec{R}48k.wav")
t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else len(db) / 100
gap = float(sys.argv[4]) if len(sys.argv) > 4 else 0.22
floor = np.percentile(db, 10); thr = float(sys.argv[5]) if len(sys.argv) > 5 else floor + 12
words = [w for s in json.load(open(f"voice2/rec{R}_words.json")) for w in s["words"]]
on = db > thr; runs = []; i = int(t0 * 100); end = int(t1 * 100)
while i < end:
    if on[i]:
        j = i
        while j < end and on[j]: j += 1
        runs.append([i, j]); i = j
    else: i += 1
merged = []
for r in runs:
    if merged and r[0] - merged[-1][1] < gap * 100: merged[-1][1] = r[1]
    else: merged.append(r)
merged = [m for m in merged if m[1] - m[0] >= 6]
print(f"# rec{R}: noise floor {floor:.1f} dB, threshold {thr:.1f} dB, peak {db.max():.1f} dB, median speech {np.median(db[on]):.1f} dB")
for k, (a, b) in enumerate(merged):
    ws = [w for w in words if (w["s"] + w["e"]) / 2 >= a / 100 - 0.05 and (w["s"] + w["e"]) / 2 <= b / 100 + 0.05]
    pk = db[a:b].max(); nxt = (merged[k + 1][0] - b) / 100 if k + 1 < len(merged) else 0
    print(f"[{a/100:7.2f}-{b/100:7.2f}] {pk:5.1f}dB gap>{nxt:4.2f} | " + "".join(w["w"] for w in ws).strip())
