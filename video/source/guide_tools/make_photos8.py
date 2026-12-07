# Writes wb/photos.js from the chosen photos: key -> [folder, slot, index, label]. Credits come from each slot's meta.json.
#   python3 guide_tools/make_photos8.py picks8.json
import json, os, re, sys
SP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WB = os.path.join(SP, "wb")
picks = json.load(open(sys.argv[1])); res = {}; missing = []
AUTHOR = {  # tidy names where the file page gives a long or odd one: raw -> (short name for the screen, full name for the docs)
    "Korea.net / Korean Culture and Information Service (Jeon Han)": ("Korea.net (Jeon Han)", None),
    "K-POPIT 케이팝잇TV10": ("K-POPIT / TV10", "K-POPIT / TV10"),
    "K-POPIT 케이팝잇": ("K-POPIT", "K-POPIT"),
    "K-POPIT 케이팝잇 (now K-POPit 티비텐; channel handle is @K-POPit)": ("K-POPIT", "K-POPIT"),
    "Liam Mendes Uploaded by MyCanon": ("Liam Mendes", "Liam Mendes"),
    "Billie Grace Ward from New York, USA": ("Billie Grace Ward", "Billie Grace Ward"),
    "Charlie Nguyen from Berkeley, CA, United States of America": ("Charlie Nguyen", "Charlie Nguyen"),
    "Japanexperterna.se from Japan": ("Japanexperterna.se", "Japanexperterna.se"),
    "Dan (mrpolyonymous on Flickr)": ("Dan (mrpolyonymous)", None),
    "Museuvalenciaetnologia": ("Museu Valencià d'Etnologia", "Museu Valencià d'Etnologia"),
    "https://www.flickr.com/people/mduangdara/": ("mduangdara", "mduangdara"),
    "Peter Ashlock from Oakland, Ca": ("Peter Ashlock", "Peter Ashlock"),
}
PREFIX = [  # raw names that start like this get the tidy name
    ("NASA's Scientific Visualization Studio", ("NASA Scientific Visualization Studio", "NASA's Scientific Visualization Studio")),
    ("hyolee2", ("hyolee2", "hyolee2")),
    ("KOREA.NET", ("Korea.net", "Korea.net / Korean Culture and Information Service")),
]
for key, (root, slot, idx, label) in picks.items():
    d = os.path.join(SP, root, slot); mp = os.path.join(d, "meta.json")
    meta = json.load(open(mp)) if os.path.exists(mp) else []
    m = next((x for x in meta if os.path.basename(x["file"]) == f"{idx:02d}.jpg"), None)
    f = os.path.join(d, f"{idx:02d}.jpg")
    if not m or not os.path.exists(f): missing.append(key); continue
    full = re.sub(r"\s+", " ", m["author"]).strip() or "Unknown"
    short, clean = AUTHOR.get(full) or next((v for k, v in PREFIX if full.startswith(k)), (full, None))
    author, full = short, clean or full
    if len(author) > 40: author = author[:38].rstrip() + "…"
    res[key] = {"key": key, "src": os.path.relpath(f, WB), "label": label, "author": author, "author_full": full, "license": m["license"], "title": m["title"], "page": m["page"]}
open(os.path.join(WB, "photos.js"), "w").write("window.PHOTOS = " + json.dumps(res, indent=1, ensure_ascii=False) + ";\n")
for k, v in res.items(): print(f"{k:13s} {v['license']:16s} {v['author'][:34]:34s} {v['title'][:64]}")
print(len(res), "photos;", "MISSING:", missing if missing else "none")
