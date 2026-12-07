# Writes photos.js from chosen candidates: key -> (slot, index, label)
import json, os, sys
root = sys.argv[1]; out = sys.argv[2]; picks = json.load(open(sys.argv[3]))
res = {}
for key, (slot, idx, label) in picks.items():
    meta = json.load(open(os.path.join(root, slot, "meta.json")))
    m = next((x for x in meta if x["file"].endswith(f"/{idx:02d}.jpg")), None)
    if not m: print("missing", key); continue
    author = m["author"].replace("\n", " ").strip() or "Unknown"
    if len(author) > 40: author = author[:38] + "…"
    res[key] = {"key": key, "src": os.path.relpath(m["file"], os.path.dirname(out)), "label": label, "author": author, "author_full": m["author"].replace("\n", " ").strip() or "Unknown", "license": m["license"], "title": m["title"], "page": m["page"]}
open(out, "w").write("window.PHOTOS = " + json.dumps(res, indent=1, ensure_ascii=False) + ";\n")
for k, v in res.items(): print(f"{k:12s} {v['license']:16s} {v['author'][:40]:40s} {v['title'][:60]}")
