# Match every script line to its best take in a recording (phrase transcripts from island_stt.py).
#   python3 voice2/match_takes.py A|B        -> report + voice2/match_<R>.json
# Lines were read in order with retakes, so this picks, in order, the best-matching stretch for each line.
import json, re, sys, difflib
sys.path.insert(0, "wb")
from rerecord_script import numbered
R = sys.argv[1]; WHO = "SAI" if R == "A" else "ALLEN"
isl = json.load(open(f"voice2/rec{R}_islands.json"))
NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine", "10": "ten", "17": "seventeen", "26": "twentysix", "38": "thirtyeight", "89": "eightynine", "100": "onehundred", "159": "onefiftynine", "225": "twotwentyfive"}
def norm(t):
    t = t.lower().replace("%", " percent").replace("&", " and ").replace("k-pop", "kpop").replace("k pop", "kpop").replace("6,000", "six thousand").replace("u.s.", "us").replace("l.a.", "la")
    t = re.sub(r"[^a-z0-9. ]", " ", t); t = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", t)
    return [NUM.get(w, w) for w in t.split()]
W = []  # (token, island index)
for k, s in enumerate(isl):
    for w in norm(s["text"]): W.append((w, k))
toks = [w for w, _ in W]; n = len(toks)
lines = [r for r in numbered() if r[2] == WHO]
cands = []
for (_, _, _, num, label, text) in lines:
    l = norm(text); L = len(l); best = []
    for p in range(n):
        top = (0, None)
        for q in range(p + max(1, int(L * 0.6)), min(n, p + int(L * 1.5) + 2) + 1):
            sm = difflib.SequenceMatcher(None, l, toks[p:q], autojunk=False).ratio()
            if sm > top[0]: top = (sm, q)
        if top[0] >= 0.55: best.append((top[0], p, top[1]))
    # keep local maxima only
    best.sort(key=lambda c: -c[0]); keep = []
    for c in best:
        if all(c[2] <= k[1] or c[1] >= k[2] for k in keep): keep.append(c)
        if len(keep) >= 8: break
    cands.append(sorted(keep, key=lambda c: c[1]))
# DP: in order, no overlaps, maximize similarity (later takes win near-ties)
INF = -1e9; dp = []; back = []
for i, cs in enumerate(cands):
    row = []; brow = []
    for (sm, p, q) in cs:
        sc = sm + 0.03 * p / n
        if i == 0: row.append(sc); brow.append(-1); continue
        best, bj = INF, -1
        for j, (_, pp, pq) in enumerate(cands[i - 1]):
            if pq <= p and dp[i - 1][j] > best: best, bj = dp[i - 1][j], j
        row.append(best + sc if bj >= 0 else INF); brow.append(bj)
    if not row: row, brow = [INF], [-1]
    dp.append(row); back.append(brow)
j = max(range(len(dp[-1])), key=lambda k: dp[-1][k]); pick = [None] * len(lines)
for i in range(len(lines) - 1, -1, -1):
    pick[i] = cands[i][j] if cands[i] and dp[i][j] > INF / 2 else None; j = back[i][j] if back[i][j] >= 0 else 0
out = []
for (sid, title, who, num, label, text), c in zip(lines, pick):
    if not c: print(f"!! {num:4s} {label:18s} NO MATCH   | {text}"); out.append({"num": num, "label": label, "match": None}); continue
    sm, p, q = c; k0, k1 = W[p][1], W[q - 1][1]
    head_in = p > 0 and W[p - 1][1] == k0; tail_in = q < n and W[q][1] == k1
    others = [f"{o[0]:.2f}@{isl[W[o[1]][1]]['a']:.0f}s" for o in cands[lines.index((sid, title, who, num, label, text))] if o != c]
    flag = ("  <-starts inside a phrase" if head_in else "") + ("  ends inside a phrase->" if tail_in else "")
    print(f"{'  ' if sm >= 0.9 else '? '}{num:4s} {label:18s} {sm:.2f} [{isl[k0]['a']:7.2f}-{isl[k1]['b']:7.2f}] islands {k0}-{k1}{flag}  other takes: {' '.join(others) or '-'}")
    print(f"        said:   {' '.join(toks[p:q])}\n        script: {' '.join(norm(text))}")
    out.append({"num": num, "label": label, "sim": round(sm, 3), "a": isl[k0]["a"], "b": isl[k1]["b"], "k0": k0, "k1": k1, "head_in": head_in, "tail_in": tail_in, "said": " ".join(toks[p:q])})
json.dump(out, open(f"voice2/match_{R}.json", "w"), indent=1)
