# Contact sheets of a scene: one still just before each new line starts, plus the end.
#   python3 review8.py 3 4 ...      -> prev8/rev_<id>.jpg
import json, subprocess, sys
from PIL import Image
T = json.load(open("timing8.json"))
for sid in sys.argv[1:]:
    sc = next(c for c in T if str(c["id"]) == sid)
    n = len(sc["beats"])
    specs = [f"{sid}:b{k}-0.25" for k in range(1, n)] + [f"{sid}:end"] if n else [f"{sid}:{sc['dur'] * 0.5:.1f}", f"{sid}:{sc['dur'] - 0.9:.1f}"]
    out = subprocess.run(["node", "preview8.js"] + specs, capture_output=True, text=True).stdout
    err = [l for l in out.splitlines() if l.startswith("errors")]
    ims = [Image.open(f"prev8/p_{s.replace(':', '_')}.jpg").resize((640, 360), Image.LANCZOS) for s in specs]
    cols = 2; rows = (len(ims) + 1) // 2
    sheet = Image.new("RGB", (cols * 640 + 6, rows * 366), "#222")
    for i, im in enumerate(ims): sheet.paste(im, ((i % 2) * 646, (i // 2) * 366))
    sheet.save(f"prev8/rev_{sid}.jpg", quality=88)
    print(sid, len(ims), "stills", err)
