# Targeted Wikimedia Commons fetch: photos from named categories (with one level of subcategories) or from
# a search phrase, keeping only freely licensed ones, with credit info.
#   python3 -u commons_fetch2.py OUTDIR slot=cat:Category name|cat:Other|q:search words ...
#   python3 -u commons_fetch2.py --cats term [term ...]      (list category names that match)
import json, os, re, sys, time, urllib.parse, urllib.request, urllib.error, html
UA = {"User-Agent": "school-project-video/1.0 (educational use)"}
OK = re.compile(r"^(CC BY(-SA)?( \d\.\d)?.*|CC0.*|Public domain.*|PD.*|KOGL.*)$", re.I)
API = "https://commons.wikimedia.org/w/api.php?"
MINW = int(os.environ.get("MINW", "300")); LIMIT = int(os.environ.get("LIMIT", "10"))
def get(url, tries=7):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and k < tries - 1: time.sleep(12 * (k + 1)); continue
            raise
        except Exception:
            if k < tries - 1: time.sleep(5); continue
            raise
def api(**kw):
    time.sleep(2.0); return json.loads(get(API + urllib.parse.urlencode({"action": "query", "format": "json", **kw})))
STD = [1280, 960, 500, 330, 250]   # Commons serves these thumbnail widths freely; other sizes and originals get throttled
def thumb(ii):
    """URL of the largest standard-size thumbnail that is not wider than the original."""
    w = next((x for x in STD if x < ii["width"]), None); u = ii["url"].split("?")[0]
    if w is None or "/commons/" not in u: return u
    head, tail = u.split("/commons/", 1); name = tail.rsplit("/", 1)[1]
    return f"{head}/commons/thumb/{tail}/{w}px-{name}"
strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()
II = {"prop": "imageinfo", "iiprop": "url|extmetadata|size|mime"}

if sys.argv[1] == "--cats":
    for term in sys.argv[2:]:
        r = api(list="search", srnamespace=14, srsearch=term, srlimit=12)
        print(term, "->", " | ".join(h["title"] for h in r.get("query", {}).get("search", [])))
    sys.exit()

OUT = sys.argv[1]
def pages(src):
    kind, _, val = src.partition(":")
    if kind == "q":
        r = api(generator="search", gsrnamespace=6, gsrsearch=val + " filetype:bitmap", gsrlimit=LIMIT * 2, **II)
        return sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    out = []
    r = api(generator="categorymembers", gcmtitle="Category:" + val, gcmtype="file", gcmlimit=60, **II)
    out += list(r.get("query", {}).get("pages", {}).values())
    if len(out) < LIMIT and os.environ.get("SUB", "1") == "1":
        sub = api(list="categorymembers", cmtitle="Category:" + val, cmtype="subcat", cmlimit=8).get("query", {}).get("categorymembers", [])
        for s in sub[:6]:
            r = api(generator="categorymembers", gcmtitle=s["title"], gcmtype="file", gcmlimit=30, **II)
            out += list(r.get("query", {}).get("pages", {}).values())
    return out
for spec in sys.argv[2:]:
    slot, _, srcs = spec.partition("=")
    d = os.path.join(OUT, slot); os.makedirs(d, exist_ok=True)
    mp = os.path.join(d, "meta.json"); meta = json.load(open(mp)) if os.path.exists(mp) else []
    seen = {m["title"] for m in meta}; added = 0
    for src in srcs.split("|"):
        if added >= LIMIT: break
        try: ps = pages(src)
        except Exception as e: print("ERR", slot, src, e); continue
        for p in ps:
            if added >= LIMIT: break
            if "imageinfo" not in p: continue
            ii = p["imageinfo"][0]; m = ii.get("extmetadata", {}); lic = strip(m.get("LicenseShortName", {}).get("value", ""))
            if p["title"] in seen or not OK.match(lic) or ii.get("mime") not in ("image/jpeg", "image/png") or ii["width"] < MINW: continue
            if ii["width"] < ii["height"] * 0.6: continue    # skip very tall images
            seen.add(p["title"]); fn = os.path.join(d, f"{len(meta):02d}.jpg")
            try: open(fn, "wb").write(get(thumb(ii)))
            except Exception as e: print("DLERR", p["title"], e); continue
            meta.append({"file": fn, "title": p["title"], "license": lic, "author": strip(m.get("Artist", {}).get("value", ""))[:120], "page": ii.get("descriptionurl"), "w": ii["width"], "h": ii["height"],
                         "date": strip(m.get("DateTimeOriginal", {}).get("value", ""))[:40], "desc": strip(m.get("ImageDescription", {}).get("value", ""))[:160]})
            added += 1; time.sleep(1.5)
        json.dump(meta, open(mp, "w"), indent=1)
    print(slot, "+%d" % added, "=", len(meta), flush=True)
print("FETCH2_DONE")
