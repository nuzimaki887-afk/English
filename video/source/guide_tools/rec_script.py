# Recording script for the re-record: Sai reads every line, Sai's own lines first (normal voice),
# then Allen's (a lower voice), then the whole script in order for context.
#   python3 rec_script.py out.docx
import os, re, sys, docx
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wb"))
from rerecord_script import BOLD, SAY_IT, numbered

PINK, BLUE, GRAY = RGBColor(0xE0, 0x1E, 0x78), RGBColor(0x2F, 0x7D, 0xE1), RGBColor(0x77, 0x74, 0x88)
TITLE = "From Seoul to the World: How K-pop Spread Across the Globe"
ROWS = numbered()


def run(p, text, bold=False, italic=False, color=None, size=None):
    r = p.add_run(text); r.bold = bold; r.italic = italic
    if color is not None: r.font.color.rgb = color
    if size: r.font.size = Pt(size)
    return r


def smart(t):
    """Curly quotes and apostrophes for print."""
    out, opening = [], True
    for ch in t:
        if ch == '"': out.append("\u201c" if opening else "\u201d"); opening = not opening
        elif ch == "'": out.append("\u2019")
        else: out.append(ch)
    return "".join(out)


def words(p, text, label, size):
    """The line's words, with its vocab term(s) in bold."""
    keys = BOLD.get(label, []); text = smart(text)
    parts = re.split("(" + "|".join(map(re.escape, keys)) + ")", text) if keys else [text]
    for part in parts:
        if part: run(p, part, bold=part in keys, size=size)


def page_footer(section):
    p = section.footer.paragraphs[0]
    run(p, "Recording script  ·  page ", color=GRAY, size=9)
    fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr"); sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "18"); rpr.append(sz)
    t = OxmlElement("w:t"); t.text = "1"; r.append(rpr); r.append(t); fld.append(r); p._p.append(fld)


def line(d, who, num, label, text, size, checkbox=True, name=False):
    p = d.add_paragraph(); f = p.paragraph_format
    indent = Cm(3.4 if name else 1.9)
    f.left_indent, f.first_line_indent = indent, -indent; f.tab_stops.add_tab_stop(indent)
    f.space_after = Pt(9 if checkbox else 5); f.keep_together = True
    color = PINK if who == "SAI" else BLUE
    if checkbox: run(p, "☐ ", color=GRAY, size=size)
    run(p, num, bold=True, color=color, size=size - 1)
    if name: run(p, "  " + ("SAI" if who == "SAI" else "ALLEN"), bold=True, color=color, size=size - 1)
    run(p, "\t", size=size)
    words(p, text, label, size)


def part(d, who, heading, note):
    d.add_heading(heading, 1)
    p = d.add_paragraph(); run(p, note, italic=True, color=GRAY, size=11)
    last = None
    for sid, title, w, num, label, text in ROWS:
        if w != who: continue
        if title != last:
            h = d.add_heading(title, 3); last = title
        line(d, w, num, label, text, 13)


def build(out):
    d = docx.Document(); st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(12)
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2); page_footer(s)
    d.add_heading("Recording Script: Both Voices", 0)
    p = d.add_paragraph(); run(p, TITLE, bold=True); run(p, "\nAP Human Geography, Topics 3.4 and 3.6. You (Sai) read every line: your own lines in your normal voice, then Allen's lines in a lower voice.")
    n_sai = sum(r[2] == "SAI" for r in ROWS); n_allen = len(ROWS) - n_sai

    d.add_heading("How to record", 1)
    tips = [
        "Find a quiet room with no fan or TV on. Hold the phone about a hand's width from your mouth, and stay in the same spot the whole time.",
        f"Record Part 1 first: your {n_sai} lines in your normal voice. Then record Part 2: Allen's {n_allen} lines in a lower voice. One long recording or two separate ones are both fine.",
        "Read a line, wait about 2 seconds, then read the next one.",
        "If you mess up, pause and say the whole line again from the start. Don't stop the recording. The best take of every line gets picked out later.",
        "For Allen, go lower than your normal voice, but keep it comfortable so you don't stumble. The pitch can be lowered more in editing, so Allen will still sound clearly different from you.",
        "Read clearly and not too fast, like you're explaining it to a friend. Lean on the words in bold: they're the vocab terms.",
        "Tick the box next to each line once you've said it.",
    ]
    for t in tips:
        p = d.add_paragraph(style="List Number"); run(p, t); p.paragraph_format.space_after = Pt(4)
    d.add_heading("Say it like this", 2)
    p = d.add_paragraph()
    for i, (w, s) in enumerate(SAY_IT):
        if i: run(p, "   ·   ", color=GRAY)
        run(p, w, bold=True); run(p, f" = “{s}”")
    p = d.add_paragraph()
    run(p, "Lines marked “class version only” go with the real Seoul and Koreatown footage in the class version. Record them too.", italic=True, color=GRAY, size=11)

    d.add_page_break()
    part(d, "SAI", f"Part 1: Your lines (normal voice), {n_sai} lines", "Record these first, in order, in your own voice.")
    d.add_page_break()
    part(d, "ALLEN", f"Part 2: Allen's lines (lower voice), {n_allen} lines", "Record these second, in order, in Allen's lower voice.")

    d.add_page_break()
    d.add_heading("Part 3: The whole script in order", 1)
    p = d.add_paragraph(); run(p, "This is how the lines fit together in the video. It's here so you can follow the flow; record from Parts 1 and 2.", italic=True, color=GRAY, size=11)
    last = None
    for sid, title, w, num, label, text in ROWS:
        if title != last:
            d.add_heading(title, 3); last = title
        line(d, w, num, label, text, 11, checkbox=False, name=True)
    z = d.settings.element.find(qn("w:zoom"))  # the stock template leaves out the required zoom percent
    if z is not None and z.get(qn("w:percent")) is None: z.set(qn("w:percent"), "100")
    d.core_properties.title = "Recording Script: Both Voices"; d.core_properties.author = "Sai Htoo and Allen Fayson"
    d.save(out)
    print("wrote", out, "-", n_sai, "Sai lines,", n_allen, "Allen lines")


if __name__ == "__main__":
    build(sys.argv[1])
