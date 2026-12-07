# Script documents for the voiced video.
#   python script_doc4.py full  timing.json photos.json out.docx out_description.txt   (both hosts, every line)
#   python script_doc4.py allen timing_class.json timing.json out.docx                 (Allen's lines to record)
# timing.json comes from export6.js (or build_class6.py for the class version).
import json, sys, os, docx
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

PINK, BLUE, GRAY, GREEN, ORANGE = RGBColor(0xE0, 0x1E, 0x78), RGBColor(0x2F, 0x7D, 0xE1), RGBColor(0x77, 0x74, 0x88), RGBColor(0x2E, 0x8B, 0x57), RGBColor(0xD9, 0x6C, 0x00)
fmt = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"
TITLE = "From Seoul to the World: How K-pop Spread Across the Globe"
SAY = "Pronunciation: Seoul = \"sole\" · Hallyu = \"HAHL-yoo\" · noraebang = \"NOH-reh-bahng\" · Seo Taiji = \"SUH TIE-jee\" · PSY = \"sigh\" · daebak = \"deh-BAHK\" · Cheonggyecheon = \"CHUNG-gyeh-chun\" · KATSEYE = \"cat's eye\""

def new_doc():
    d = docx.Document(); st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(12)
    for s in d.sections: s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)
    return d

def run(p, text, bold=False, italic=False, color=None, size=None):
    r = p.add_run(text); r.bold = bold; r.italic = italic
    if color is not None: r.font.color.rgb = color
    if size: r.font.size = Pt(size)
    return r

def full(timing_path, photos_path, out, desc_out):
    data = json.load(open(timing_path)); photos = json.load(open(photos_path))
    video = os.environ.get("VIDEO_NAME", "K-pop_Diffusion_Video_SAI_VOICE.mp4")
    d = new_doc(); d.add_heading(TITLE, 0)
    d.add_paragraph("Voiceover script. Sai and Allen, AP Human Geography, Quarter 2 mini-lesson (Topics 3.4 and 3.6).")
    p = d.add_paragraph(); run(p, "Where the voices stand: ", bold=True)
    run(p, "Sai's lines are recorded and already in the video ", color=PINK); run(p, "(marked ✓). ", color=GREEN, bold=True)
    run(p, "Allen's lines are next ", color=BLUE); run(p, "(marked ●, with how many seconds there are to say each one). ", color=BLUE)
    run(p, "Allen can record with Allen_Script.docx and Allen_Recording_Guide.mp4.")
    p = d.add_paragraph(); run(p, f"Times are where each line starts in {video}. Words in (gray parentheses) tell you how to say the line.", color=GRAY, size=11)
    d.add_paragraph(SAY)
    n_sai = n_allen = 0
    for sc in data:
        clip = sc.get("clip") or f"scene{sc['id']:02d}.mp4"
        if not sc["beats"]:
            d.add_heading(f"{sc['title']}   ({fmt(sc['start'])}, clip {clip})", 2)
            p = d.add_paragraph(); run(p, "No talking here. " + ("Cold open: on a Seoul rooftop, Allen flicks a ring, it lands, and the ripple spreads across the world map into the title. Just sound effects." if sc["id"] == 0 else "The photo credits roll at the end."), italic=True, color=GRAY)
            continue
        d.add_heading(f"{sc.get('label') or 'Chapter ' + str(sc['id'])}: {sc['title']}   ({fmt(sc['start'])}, clip {clip})", 2)
        if sc.get("note"):
            p = d.add_paragraph(); run(p, sc["note"], italic=True, color=GRAY)
        for b in sc["beats"]:
            p = d.add_paragraph(); p.paragraph_format.space_after = Pt(6)
            run(p, f"[{fmt(b['at'])}]  ", color=GRAY, size=10)
            sai = b["who"] == "SAI"
            run(p, b["who"] + ":  ", bold=True, color=PINK if sai else BLUE)
            p.add_run(b["text"])
            if sai and b.get("recorded"): run(p, "  ✓", bold=True, color=GREEN); n_sai += 1
            elif not sai: run(p, f"  ● about {round(b['until'] - b['at'])} s", color=BLUE, size=10); n_allen += 1
            if b.get("tone"): run(p, f"  ({b['tone']})", italic=True, color=GRAY, size=10)
    d.add_page_break(); d.add_heading("How the voices get into the video", 1)
    steps = [
        ("Sai (done)", f"Sai's recording was cut into {n_sai} clean lines: the best take of each line, with stutters, restarts and off-script talk removed. The video is timed to those lines, and Sai's cartoon mouth moves with the real voice."),
        ("Allen (next)", "Play Allen_Recording_Guide.mp4 with headphones on and record on a phone the whole way through. Each of Allen's lines pops up on screen right when it's Allen's turn. Mistakes are fine: say the line again and keep going. The best takes get picked the same way as Sai's, and the video gets re-timed to Allen's real voice."),
        ("Questions removed", "There's no quiz, no hands-up question, no exit ticket and no 'Your turn' chapter anymore. The lesson goals and the wrap-up were rewritten to match."),
        ("Doing it yourselves instead", f"If you'd rather add Allen's voice in an editor like CapCut: import {video}, then record each of Allen's lines at the time shown in this script. Allen's spots are already quiet."),
        ("Upload", "On YouTube, choose Create > Upload video and set it to Unlisted if it's just for class. Copy the title and description from the last page (chapter times and photo credits are included), and use thumbnail.jpg as the thumbnail. Only upload the YouTube version, never the class version (the class version has licensed footage)."),
    ]
    for i, (t, body) in enumerate(steps, 1):
        p = d.add_paragraph(); run(p, f"{i}. {t}: ", bold=True); p.add_run(body)
    lines = [TITLE, "",
             "An AP Human Geography mini-lesson by Sai and Allen on Topic 3.4 (types of diffusion) and Topic 3.6 (contemporary causes of diffusion). We look at how K-pop spread from Seoul to the world through relocation, contagious, hierarchical, and stimulus diffusion, and how the internet sped it all up.", "",
             "Chapters:"]
    for sc in data:
        if sc["id"] == 1 or (not sc["beats"] and sc["id"] != 0): continue  # chapter 1 joins the intro; YouTube chapters need 10+ seconds
        lines.append(f"{fmt(sc['start'])} {'Intro' if sc['id'] == 0 else sc['title']}")
    lines += ["", "Photo credits (all free to reuse, from Wikimedia Commons):"]
    for ph in photos.values():
        lines.append(f"- {ph['label']}: {ph.get('author_full', ph['author'])}, {ph['license']}, {ph['page']}")
    lines += ["", "World map data: Natural Earth (public domain). Sound effects and drawings made for this video."]
    if desc_out: open(desc_out, "w").write("\n".join(lines) + "\n")
    d.add_page_break(); d.add_heading("YouTube title and description (copy and paste)", 1)
    for ln in lines: d.add_paragraph(ln)
    d.save(out); print("saved", out, "| Sai lines", n_sai, "| Allen lines", n_allen)

import re
def sentences(t):
    """One sentence per line makes a line easier to read out loud."""
    return re.split(r'(?:(?<=[.!?])|(?<=[.!?]["”]))\s+(?=["“A-Z])', t)

SAY_IT = [("Seo Taiji", "SUH TIE-jee"), ("Gangnam", "GAHNG-nahm"), ("PSY", "sigh"), ("Seoul", "sole")]

def allen(class_path, yt_path, out):
    """Allen's lines, easy version: big text, one sentence per line, the cue from Sai right above, and how long there is."""
    cls = json.load(open(class_path))
    d = new_doc(); d.add_heading("Allen's Lines", 0)
    p = d.add_paragraph(); run(p, TITLE, italic=True, color=GRAY)
    p = d.add_paragraph(); run(p, "Sai's half is already in the video. These are your lines. They're short, and every one has more time than it needs.", size=13)
    d.add_heading("How to record", 1)
    for i, step in enumerate([
        "Go somewhere quiet. Open your phone's voice recorder and hold the phone a hand's length from your mouth.",
        "Put headphones on and play Allen_Recording_Guide.mp4. Start recording.",
        "When an orange YOUR LINE card pops up, read it. Take your time.",
        "Messed up? Just say it again and keep going. Don't stop the recording.",
        "When the video ends, stop recording and send the file to Sai.",
    ], 1):
        p = d.add_paragraph(); p.paragraph_format.space_after = Pt(3); run(p, f"{i}.  ", bold=True, color=BLUE); run(p, step, size=12.5)
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(6); run(p, "Tip: ", bold=True); run(p, "talk a little slower than normal, and smile. You'll sound great.")
    p = d.add_paragraph(); run(p, "Say it like this: ", bold=True); run(p, " · ".join(f"{w} = \"{h}\"" for w, h in SAY_IT), color=GRAY)
    n_total = sum(1 for sc in cls for b in sc["beats"] if b["who"] == "ALLEN")
    d.add_heading(f"Your {n_total} lines", 1)
    n = 0; prev_sai = None; hinted = set()
    for sc in cls:
        heading_done = False
        for b in sc["beats"]:
            if b["who"] == "SAI": prev_sai = b["text"]; continue
            if not heading_done:
                h = d.add_heading(f"{sc.get('label') or 'Part ' + str(sc['id'])}: {sc['title']}", 2); heading_done = True
            n += 1
            p = d.add_paragraph(); p.paragraph_format.space_after = Pt(1); p.paragraph_format.keep_with_next = True
            if prev_sai:
                words = prev_sai.split(); cue = prev_sai if len(words) <= 10 else "…" + " ".join(words[-9:])
                run(p, f"After Sai says “{cue}”", italic=True, color=GRAY, size=10)
            else:
                run(p, "Right after your line above", italic=True, color=GRAY, size=10)
            p = d.add_paragraph(); p.paragraph_format.space_after = Pt(2); p.paragraph_format.keep_with_next = True
            p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9)
            run(p, f"{n}\t", bold=True, color=BLUE, size=15)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(0.9))
            for k, sent in enumerate(sentences(b["text"])):
                if k: p.add_run().add_break()
                run(p, sent, size=16)
            p = d.add_paragraph(); p.paragraph_format.space_after = Pt(12); p.paragraph_format.left_indent = Cm(0.9)
            run(p, f"about {round(b['until'] - b['at'])} seconds", color=GRAY, size=10)
            if b.get("tone"): run(p, f"  ·  {b['tone']}", italic=True, color=ORANGE, size=10)
            for w, hnt in SAY_IT:
                if w in b["text"] and w not in hinted:
                    hinted.add(w); run(p, f"  ·  {w} = \"{hnt}\"", color=GRAY, size=10)
            if sc["id"] == 6.5: run(p, "  ·  class version only", color=GRAY, size=10)
            run(p, f"  ·  guide {fmt(b['at'])}", color=GRAY, size=9)
            prev_sai = None
    d.save(out); print("saved", out, "| Allen lines", n)

if __name__ == "__main__":
    if sys.argv[1] == "full": full(*sys.argv[2:6])
    else: allen(*sys.argv[2:5])
