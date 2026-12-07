# python3 fullscan.py video.mp4 offsets.json -> lists isolated single-frame jumps (a frame that changes far more
# than the frames around it), skipping the scene cuts, so remaining pops can be looked at one by one
import subprocess, sys, json, numpy as np
f = sys.argv[1]; offs = json.load(open(sys.argv[2]))["offsets"] if len(sys.argv) > 2 else {}
cuts = sorted(float(v) for v in offs.values())
w, h = 320, 180
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
prev = None; d = []
while True:
    b = p.stdout.read(w * h)
    if len(b) < w * h: break
    fr = np.frombuffer(b, np.uint8).astype(np.float32)
    if prev is not None: d.append(np.abs(fr - prev).mean())
    prev = fr
d = np.array(d); fps = 30
out = []
for i in range(len(d)):
    t = (i + 1) / fps
    if any(abs(t - c) < 0.1 for c in cuts): continue
    nb = np.r_[d[max(0, i - 4):i], d[i + 1:i + 5]]
    ref = np.median(nb)
    if d[i] > 1.2 and d[i] > 4 * (ref + 0.1): out.append((round(t, 2), round(float(d[i]), 2), round(float(ref), 2)))
print(len(d) + 1, "frames;", len(out), "isolated jumps")
for o in out: print(o)
