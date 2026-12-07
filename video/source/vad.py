# Speech islands from the loudness envelope (10 ms frames): prints [start-end] runs above a threshold.
import sys, wave, numpy as np
def env(path):
    w = wave.open(path); sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    raw = w.readframes(n)
    if sw == 2: x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    else:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3); x = ((b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)) << 8 >> 8).astype(np.float32) / 8388608
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    hop = sr // 100; k = len(x) // hop
    rms = np.sqrt((x[:k * hop].reshape(k, hop) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(rms), x, sr
if __name__ == "__main__":
    db, _, _ = env(sys.argv[1]); t0, t1 = float(sys.argv[2]), float(sys.argv[3]); thr = float(sys.argv[4]) if len(sys.argv) > 4 else -40
    a, b = int(t0 * 100), int(t1 * 100); on = db[a:b] > thr
    runs = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            runs.append([a + i, a + j]); i = j
        else: i += 1
    merged = []
    for r in runs:  # bridge gaps under 120 ms (inside words)
        if merged and r[0] - merged[-1][1] < 12: merged[-1][1] = r[1]
        else: merged.append(r)
    print(" ".join(f"[{s/100:.2f}-{e/100:.2f}]" for s, e in merged if e - s >= 4))
