# For every piece edge: dB there, and the speech islands nearby, to catch clipped words.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "voice")
from vad import env
from edl import EDL
db, _, _ = env("voice/rec48k.wav")
def isl(a, b, thr=-40):
    on = db[int(a*100):int(b*100)] > thr; out = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            if j - i >= 3: out.append((int(a*100)+i, int(a*100)+j))
            i = j
        else: i += 1
    return " ".join(f"[{s/100:.2f}-{e/100:.2f}]" for s, e in out)
for k, ps in EDL.items():
    for p in ps:
        if not isinstance(p, tuple): continue
        for side, v in (("in", p[0]), ("out", p[1])):
            exact = isinstance(v, str); t = float(str(v).rstrip("x"))
            if exact: continue
            near = max(db[int(t*100)-3:int(t*100)+3])
            flag = "  <-- CLIPS?" if near > -40 else ""
            w = (t - 0.6, t + 0.15) if side == "in" else (t - 0.15, t + 0.6)
            print(f"{k:16s} {side:3s} {t:7.2f} max{near:6.1f}dB  {isl(*w)}{flag}")
