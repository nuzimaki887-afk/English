# MLA "Images and Video Cited" list for the photo version of the video, built from the photos it uses
# (wb/photos.json) plus the class-only Real Korea segment.
#   python3 media8.py            prints the list
import json, os, re, time, urllib.parse
SP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WB = os.path.join(SP, "wb")

# author as credited on the file page -> (MLA name, publisher shown before "via Wikimedia Commons" or None)
MLA_AUTHOR = {
    "Korea.net / Korean Culture and Information Service (Jeon Han)": ("Jeon, Han", "Korea.net / Korean Culture and Information Service"),
    "Matthäus Gehägeberg": ("Gehägeberg, Matthäus", None),
    "Billie Grace Ward": ("Ward, Billie Grace", None),
    "Solen Feyissa": ("Feyissa, Solen", None),
    "Horacio Cambeiro": ("Cambeiro, Horacio", None),
    "Dan (mrpolyonymous on Flickr)": ("Dan (mrpolyonymous)", "Flickr"),
    "Liam Mendes": ("Mendes, Liam", None),
    "Charlie Nguyen": ("Nguyen, Charlie", None),
    "Peter Ashlock": ("Ashlock, Peter", None),
    "mduangdara": ("mduangdara", "Flickr"),
}
# photos that only the class version's Real Korea segment uses
EXTRA = [
    ("Hively, Ken", "Olympic Blvd. in Koreatown, Los Angeles", "*Los Angeles Times*, via Wikimedia Commons", "commons.wikimedia.org/wiki/File:Olympic_Blvd._in_Koreatown,_Los_Angeles.jpg", "CC BY 4.0", "30 Nov. 2026"),
    ("Johnson, M.", "Koreatown, Los Angeles", "Wikimedia Commons", "commons.wikimedia.org/wiki/File:Koreatown,_Los_Angeles_(440759406).jpg", "Public domain", "30 Nov. 2026"),
]
MIXKIT = ("Mixkit. Stock video footage of Seoul, South Korea (city skyline, street screens, Heunginjimun Gate, Cheonggyecheon stream). *Mixkit*, "
          "mixkit.co/free-stock-video/seoul/. Mixkit Restricted License (personal and non-commercial use; class version only). Accessed 30 Nov. 2026.")


def _title(file_title):
    t = re.sub(r"^File:", "", file_title); t = re.sub(r"\.(jpe?g|png|JPG|JPEG|PNG)$", "", t)
    return t.strip()


def _sort_key(name):
    return re.sub(r"^(the|a|an)\s+", "", name.lower())


def media_list(photos_path=None):
    photos = json.load(open(photos_path or os.path.join(WB, "photos.json")))
    rows = []
    for p in photos.values():
        full = p.get("author_full", p["author"])
        name, pub = MLA_AUTHOR.get(full, (full, None))
        container = (pub + ", via Wikimedia Commons") if pub else "Wikimedia Commons"
        url = urllib.parse.unquote(p["page"]).replace("https://", "")
        day = time.gmtime(os.path.getmtime(os.path.join(WB, p["src"])))
        acc = f"{day.tm_mday} {['Jan.', 'Feb.', 'Mar.', 'Apr.', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][day.tm_mon - 1]} {day.tm_year}"
        rows.append((name, _title(p["title"]), container, url, p["license"], acc))
    rows += EXTRA
    seen = set(); uniq = []
    for r in rows:
        if r[3] in seen: continue
        seen.add(r[3]); uniq.append(r)
    uniq.sort(key=lambda r: (_sort_key(r[0]), r[1].lower()))
    out, prev = [], None
    for name, title, container, url, lic, acc in uniq:
        who = "---" if name == prev else name.rstrip(".")
        prev = name
        end = "" if title.endswith((".", "!", "?")) else "."
        lic_txt = "Public domain." if lic.lower().startswith("public domain") or lic.upper() in ("CC0", "PD") else f"Licensed under {lic}."
        out.append(f"{who}. *{title}{end}* {container}, {url}. {lic_txt} Accessed {acc}.")
    # Mixkit goes in its alphabetical place
    k = next((i for i, r in enumerate(uniq) if _sort_key(r[0]) > "mixkit"), len(out))
    out.insert(k, MIXKIT)
    return out


if __name__ == "__main__":
    for line in media_list(): print(line)
