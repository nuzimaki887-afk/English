# Script document for the photo version of the video: every line, who says it, and when it starts.
#   python3 script_doc8.py timing.json photos.json out.docx [out_description.txt]
# timing.json comes from export8.js (or build_class8.py for the class version).
import json, sys, os, docx
from docx.shared import Pt, RGBColor, Cm
from docx.oxml.ns import qn

PINK, BLUE, GRAY = RGBColor(0xE0, 0x1E, 0x78), RGBColor(0x2F, 0x7D, 0xE1), RGBColor(0x77, 0x74, 0x88)
fmt = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"
fmt_len = lambda s: fmt(round(s))   # a video's length, rounded like the lesson docs
TITLE = "From Seoul to the World: How K-pop Spread Across the Globe"

def new_doc():
    d = docx.Document(); st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(12)
    for s in d.sections: s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)
    z = d.settings.element.find(qn("w:zoom"))  # the stock template leaves out the required zoom percent
    if z is not None and z.get(qn("w:percent")) is None: z.set(qn("w:percent"), "100")
    return d

def run(p, text, bold=False, italic=False, color=None, size=None):
    r = p.add_run(text); r.bold = bold; r.italic = italic
    if color is not None: r.font.color.rgb = color
    if size: r.font.size = Pt(size)
    return r

def smart(t):
    """Curly quotes and apostrophes for print."""
    out, opening = [], True
    for ch in t:
        if ch == '"': out.append("“" if opening else "”"); opening = not opening
        elif ch == "'": out.append("’")
        else: out.append(ch)
    return "".join(out)

def build(timing_path, photos_path, out, desc_out=None):
    data = json.load(open(timing_path)); photos = json.load(open(photos_path))
    video = os.environ.get("VIDEO_NAME", "K-pop_Diffusion_Video.mp4")
    is_class = any(sc["id"] == 6.5 for sc in data)
    total = data[-1]["start"] + data[-1]["dur"]
    d = new_doc(); d.add_heading(TITLE, 0)
    d.add_paragraph("Voiceover script. Sai and Allen, AP Human Geography, Quarter 2 mini-lesson (Topics 3.4 and 3.6).")
    p = d.add_paragraph(); run(p, "The voices: ", bold=True)
    run(p, "every line below is in the video. ")
    run(p, "Sai's part is pink", color=PINK, bold=True); run(p, " and ")
    run(p, "Allen's part is blue", color=BLUE, bold=True); run(p, ".")
    p = d.add_paragraph(); run(p, f"Times show where each line starts in {video} ({fmt_len(total)} long).", color=GRAY, size=11)
    n = {"SAI": 0, "ALLEN": 0}
    for sc in data:
        clip = sc.get("clip") or f"scene{sc['id']:02d}.mp4"
        if not sc["beats"]:
            d.add_heading(f"{sc['title']}   ({fmt(sc['start'])}, clip {clip})", 2)
            p = d.add_paragraph(); run(p, "No talking here. " + ("The title sits over a photo of Seoul at dusk." if sc["id"] == 0 else "The photo credits are on screen."), italic=True, color=GRAY)
            continue
        d.add_heading(f"{sc.get('label') or 'Chapter ' + str(sc['id'])}: {sc['title']}   ({fmt(sc['start'])}, clip {clip})", 2)
        if sc.get("note"):
            p = d.add_paragraph(); run(p, sc["note"], italic=True, color=GRAY)
        for b in sc["beats"]:
            p = d.add_paragraph(); p.paragraph_format.space_after = Pt(6)
            run(p, f"[{fmt(b['at'])}]  ", color=GRAY, size=10)
            sai = b["who"] == "SAI"; n[b["who"]] += 1
            run(p, b["who"] + ":  ", bold=True, color=PINK if sai else BLUE)
            p.add_run(smart(b["text"]))
    d.add_page_break(); d.add_heading("How the video was made", 1)
    steps = [
        ("The recordings", f"There are two recordings: one with Sai's lines and one with Allen's lines. This video uses {n['SAI']} of Sai's lines and {n['ALLEN']} of Allen's. The best take of every line was cut out, so the stutters, restarts and mistakes are gone."),
        ("Allen's part", "Allen's lines come from a separate recording and keep that voice as it was recorded. Only the low room hum between words was cleaned up, and both parts were evened out in volume. Nothing was generated."),
        ("The pictures", "The video is built from real photos (PSY, BTS, Seoul, Koreatown, and more) with a few key words written next to them. The hosts only appear as drawings at the start and the end; the rest of the time a small badge in the corner shows who is talking. Every photo is free to reuse, and the credits are on the last screen."),
        ("Two versions", "The YouTube version is the one to upload. The class version adds about 44 seconds of real video of Seoul and photos of Koreatown after chapter 6. That footage is licensed for personal use only, so the class version stays offline." if not is_class else
                         "This is the class version. It adds about 44 seconds of real video of Seoul and photos of Koreatown after chapter 6. That footage is licensed for personal use only, so don't upload this version: upload the YouTube version instead."),
    ]
    if not is_class:
        steps.append(("Upload", "On YouTube, choose Create > Upload video and set it to Unlisted if it's just for class. Copy the title and description from the last page (chapter times and photo credits are included), and use thumbnail.jpg as the thumbnail."))
    for i, (t, body) in enumerate(steps, 1):
        p = d.add_paragraph(); run(p, f"{i}. {t}: ", bold=True); p.add_run(body)
    if not is_class:
        lines = [TITLE, "",
                 "An AP Human Geography mini-lesson by Sai and Allen on Topic 3.4 (types of diffusion) and Topic 3.6 (contemporary causes of diffusion). We look at how K-pop spread from Seoul to the world through relocation, contagious, hierarchical, and stimulus diffusion, and how the internet sped it all up.", "",
                 "Chapters:"]
        for sc in data:
            if sc["id"] == 1 or (not sc["beats"] and sc["id"] != 0): continue  # chapter 1 joins the intro; YouTube chapters need 10+ seconds
            lines.append(f"{fmt(sc['start'])} {'Intro' if sc['id'] == 0 else sc['title']}")
        lines += ["", "Photo credits (all free to reuse, from Wikimedia Commons):"]
        # YouTube descriptions stop at 5,000 characters, so each photo gets its short Commons link (?curid = the file page's number)
        ids_path = os.path.join(os.path.dirname(os.path.abspath(photos_path)), "photo_pageids.json")
        ids = json.load(open(ids_path)) if os.path.exists(ids_path) else {}
        for ph in photos.values():
            link = f"https://commons.wikimedia.org/?curid={ids[ph['title']]}" if ph["title"] in ids else ph["page"]
            lines.append(f"- {ph['label']}: {ph['author']}, {ph['license']}, {link}")
        lines += ["", "World map data: Natural Earth (public domain). Sound effects and drawings made for this video."]
        assert len("\n".join(lines)) <= 5000, f"YouTube description is {len(chr(10).join(lines))} characters (limit 5,000)"
        if desc_out: open(desc_out, "w").write("\n".join(lines) + "\n")
        d.add_page_break(); d.add_heading("YouTube title and description (copy and paste)", 1)
        for ln in lines: d.add_paragraph(ln)
    d.core_properties.title = "Voiceover Script: " + TITLE; d.core_properties.author = "Sai Htoo and Allen Fayson"
    d.save(out); print("saved", out, "| Sai lines", n["SAI"], "| Allen lines", n["ALLEN"], "| length", fmt_len(total))

if __name__ == "__main__":
    build(*sys.argv[1:5])
