# Search Wikimedia Commons for freely licensed photos and download candidates with credit info.
import json, os, re, sys, time, urllib.parse, urllib.request, urllib.error, html
OUT = sys.argv[1]
UA = {"User-Agent": "school-project-video/1.0 (educational use)"}
OK = re.compile(r"^(CC BY(-SA)?( \d\.\d)?.*|CC0.*|Public domain.*|PD.*|KOGL.*)$", re.I)
SLOTS = {
 "seoul_night": ["Seoul skyline night", "N Seoul Tower night view"],
 "earth_night": ["Black Marble earth at night NASA"],
 "psy": ["PSY singer Gangnam Style", "Psy 2012 concert"],
 "bts": ["BTS White House 2022 Biden", "BTS Korea.net"],
 "concert": ["K-pop concert crowd lightsticks", "KCON concert crowd"],
 "kcon": ["KCON Los Angeles convention"],
 "koreatown": ["Koreatown Los Angeles", "Koreatown Los Angeles street signs"],
 "noraebang": ["noraebang karaoke Korea", "Korean karaoke room"],
 "dance_cover": ["K-pop random play dance", "K-pop dance cover"],
 "boa": ["BoA Kwon singer"],
 "seo_taiji": ["Seo Taiji"],
 "company": ["HYBE Yongsan headquarters", "SM Entertainment building Seoul"],
 "katseye": ["Katseye girl group"],
 "sb19": ["SB19 Filipino group"],
 "old_media": ["vintage radio", "compact discs stack", "cassette tape"],
 "smartphone": ["smartphone hand video watching", "people looking at smartphones"],
 "dmz": ["Panmunjom Joint Security Area", "Korean Demilitarized Zone fence"],
 "dictionary": ["Oxford English Dictionary volumes"],
 "hangul": ["Hangul sign Seoul street", "Korean language class"],
 "airport": ["Incheon International Airport departures", "Korean Air Boeing 747"],
}
def get(url, tries=6):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and k < tries - 1: time.sleep(15 * (k + 1)); continue
            raise
LIMIT = int(os.environ.get('LIMIT', '8'))
def api(q, limit=None):
    limit = limit or LIMIT
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrsearch": q + " filetype:bitmap", "gsrlimit": limit, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1280})
    return json.loads(get(url))
strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()
only = sys.argv[2:] or list(SLOTS)
for slot in only:
    d = os.path.join(OUT, slot); os.makedirs(d, exist_ok=True); meta = []; seen = set()
    for q in SLOTS[slot][: int(os.environ.get('QN', '9'))]:
        try: res = api(q)
        except Exception as e: print("ERR", slot, q, e); continue
        for p in sorted(res.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
            ii = p["imageinfo"][0]; m = ii.get("extmetadata", {}); lic = strip(m.get("LicenseShortName", {}).get("value", ""))
            if p["title"] in seen or not OK.match(lic) or ii.get("mime") not in ("image/jpeg", "image/png") or ii["width"] < 700: continue
            seen.add(p["title"]); n = len(meta)
            fn = os.path.join(d, f"{n:02d}.jpg")
            try:
                data = get(ii.get("thumburl") or ii["url"])
                open(fn, "wb").write(data)
            except Exception as e: print("DLERR", p["title"], e); continue
            meta.append({"file": fn, "title": p["title"], "license": lic, "author": strip(m.get("Artist", {}).get("value", ""))[:120], "page": ii.get("descriptionurl"), "w": ii["width"], "h": ii["height"]})
            time.sleep(1.5)
    json.dump(meta, open(os.path.join(d, "meta.json"), "w"), indent=1)
    print(slot, len(meta))
