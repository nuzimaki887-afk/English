# Speaking pitch of the chosen takes in each recording, as recorded.
import sys, numpy as np
sys.path.insert(0, "."); sys.path.insert(0, "voice2")
from vad import env
from edl2 import EDL
from pitch import f0_track
T = lambda v: float(str(v).rstrip("x"))
for R in "AB":
    db, x, sr = env(f"voice2/rec{R}48k.wav")
    allp = []; per = {}
    for lb, (r, ps) in EDL.items():
        if r != R: continue
        a, b = T(ps[0][0]), T(ps[-1][1])
        t = f0_track(x[int(a * sr):int(b * sr)], sr)
        per[lb] = float(np.median(t)) if len(t) else 0
        allp.append(t)
    allp = np.concatenate(allp)
    print(R, "median %.1f Hz" % np.median(allp), "p10 %.1f p90 %.1f" % (np.percentile(allp, 10), np.percentile(allp, 90)), "frames", len(allp))
    print("  per line:", " ".join("%s=%.0f" % (k[:12], v) for k, v in per.items()))
