# Median speaking pitch (Hz) of a mono signal, from autocorrelation on voiced 40 ms frames.
import numpy as np

def f0_track(y, sr, fmin=65.0, fmax=320.0):
    y = np.asarray(y, dtype=np.float64)
    step = 4 if sr >= 32000 else 1          # work at ~12 kHz: plenty for pitch
    if step > 1:
        k = len(y) // step; y = y[:k * step].reshape(k, step).mean(1); sr = sr / step
    n = int(sr * 0.04); hop = int(sr * 0.01)
    lo, hi = int(sr / fmax), int(sr / fmin)
    peak = np.sqrt((y ** 2).mean() + 1e-12)
    out = []
    win = np.hanning(n)
    for i in range(0, len(y) - n, hop):
        f = y[i:i + n]
        if np.sqrt((f ** 2).mean()) < 0.35 * peak: continue      # skip quiet / unvoiced frames
        f = (f - f.mean()) * win
        ac = np.correlate(f, f, "full")[n - 1:]
        if ac[0] <= 0: continue
        ac = ac / ac[0]
        seg = ac[lo:hi]
        j = int(np.argmax(seg)); r = seg[j]
        if r < 0.5: continue
        # prefer the shortest lag that is nearly as strong (avoids octave-down errors)
        for jj in range(1, len(seg) - 1):
            if seg[jj] > 0.9 * r and seg[jj] >= seg[jj - 1] and seg[jj] >= seg[jj + 1]:
                j = jj; break
        out.append(sr / (lo + j))
    return np.array(out)

def f0_median(y, sr):
    t = f0_track(y, sr)
    return float(np.median(t)) if len(t) else 0.0
