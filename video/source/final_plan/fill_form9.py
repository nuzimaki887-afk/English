# Short version of the Quarter 2 "Final Lesson Plan" form for Sai and Allen's K-pop lesson.
# Every prompt in the teacher's template stays as it is; the answers go right under each prompt, in the template's font.
#   python3 fill_form9.py unpacked_dir
import json, os, re, sys
from xml.sax.saxutils import escape
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)

# video times come from the rendered class version, so the outline always matches the video
CLASS = json.load(open(os.path.join(SP, "wb", "timing8_class.json")))
def mmss(t): t = int(round(t)); return f"{t // 60}:{t % 60:02d}"
def start(i): return next(c["start"] for c in CLASS if c["id"] == i)
CLEN = CLASS[-1]["start"] + CLASS[-1]["dur"]
def T(a, b=None): return f"[{mmss(start(a))}–{mmss(start(b) if b is not None else CLEN)}]"
OPEN, CLOSE = 15, 20
h = round((OPEN + CLEN + CLOSE) / 30); TOTAL = f"{h // 2}{'½' if h % 2 else ''}"

U = sys.argv[1]
DOC = f"{U}/word/document.xml"; NUM = f"{U}/word/numbering.xml"
x = open(DOC, encoding="utf-8").read()

def runs(text):
    """**bold** and *italic* markup -> runs"""
    out = []; bold = ital = False
    for tok in re.split(r"(\*\*|\*)", text):
        if tok == "**": bold = not bold; continue
        if tok == "*": ital = not ital; continue
        if not tok: continue
        rpr = ('<w:b w:val="1"/><w:bCs w:val="1"/>' if bold else "") + ('<w:i w:val="1"/><w:iCs w:val="1"/>' if ital else "")
        out.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(tok)}</w:t></w:r>')
    return "".join(out)

def p(text, after=120, before=0, ind=None):
    i = f'<w:ind w:left="{ind[0]}" w:hanging="{ind[1]}"/>' if ind else ""
    return f'<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:before="{before}" w:after="{after}"/>{i}</w:pPr>{runs(text)}</w:p>'

def li(text, num, after=60):
    return (f'<w:p><w:pPr><w:pStyle w:val="Normal"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num}"/></w:numPr>'
            f'<w:spacing w:before="0" w:after="{after}"/></w:pPr>{runs(text)}</w:p>')

BUL, STEP = 2, 3  # numbering ids added at the end
def listing(items, num, gap=60, last=160): return "".join(li(t, num, after=(last if k == len(items) - 1 else gap)) for k, t in enumerate(items))

def insert_after(marker, xml):
    global x
    i = x.index(marker); j = x.index("</w:p>", i) + len("</w:p>")
    x = x[:j] + xml + x[j:]

# ---------- answers ----------
NAMES = p("Hser Sai Htoo and Allen Fayson", after=160)
TITLE_RUN = '<w:r><w:rPr><w:b w:val="0"/><w:bCs w:val="0"/></w:rPr><w:t>From Seoul to the World: How K-pop Spread Across the Globe</w:t></w:r>'

STANDARDS = listing([
    "**Topic 3.4, Types of Diffusion (IMP-3.A.1):** Relocation and expansion—including contagious, hierarchical, and stimulus expansion—are types of diffusion.",
    "**Topic 3.6, Contemporary Causes of Diffusion (SPS-3.A.4):** Communication technologies, such as the internet and the time-space convergence, are reshaping and accelerating interactions among people; changing cultural practices, as in the increasing use of English and the loss of indigenous languages; and creating cultural convergence and divergence.",
], BUL)

OBJECTIVE = p(
    "Students will be able to identify the four types of diffusion (relocation, contagious, hierarchical, and stimulus) in K-pop’s spread "
    "from Seoul to the world, explain how the internet made it spread faster and farther (time-space convergence), and describe how it is "
    "changing cultures (cultural convergence and divergence).", after=160)

MATERIALS = listing([
    f"Our video, “From Seoul to the World” ({mmss(CLEN)}), made from real photos and footage with key words and numbers on screen",
    "Projector and speakers",
    "Guided notes handout for every student, and our answer key",
], BUL)

SUMMARY = p(
    "Diffusion is the spread of a cultural trait from its hearth, the place where it starts. K-pop’s hearth is Seoul, South Korea, and at "
    "first it spread mostly to nearby countries, which shows distance decay. K-pop shows every type of diffusion. In relocation diffusion, "
    "people move and bring their culture with them, like the Korean immigrants who built Koreatown in Los Angeles, or the Korean American "
    "group Solid, who moved from L.A. to Seoul in the 1990s and brought R&B with them. In expansion diffusion, a trait spreads to more "
    "people while staying strong at home. Contagious diffusion spreads from person to person: PSY’s “Gangnam Style” went viral and in 2012 "
    "became the first YouTube video to reach one billion views. Hierarchical diffusion spreads from the top down: a few big companies in "
    "Seoul decide where their groups launch, and in the U.S., Justin Bieber’s manager signed PSY. Stimulus diffusion is when an idea "
    "changes to fit a new place, like KATSEYE, a U.S. group that trained the K-pop way but sings in English. Today the internet causes "
    "time-space convergence, so ideas travel faster and faraway places feel closer. BTS’s “Dynamite” got over 100 million YouTube views "
    "in its first day in 2020, and by 2023 there were about 225 million Korean Wave fans around the world. This changes cultures in two "
    "ways: cultural convergence, like the Oxford English Dictionary adding 26 Korean words in 2021, and cultural divergence, like North "
    "Korea’s 2020 law against South Korean shows and music.", after=160)

OUTLINE = p(f"Our lesson is our video with a short live opening and closing, about {TOTAL} minutes in all. Video times are in brackets.", after=80) + listing([
    f"**Live opening (Sai, {OPEN} seconds).** We say hi, introduce ourselves and the topic, and tell students to fill in their guided notes while they watch. Students get their notes ready.",
    f"**Video: intro and hook {T(0, 4)}.** We name our topics (3.4 and 3.6) and goals and show how big K-pop is: “Gangnam Style” hit one billion views, and there are about 225 million Korean Wave fans. Students listen.",
    f"**Video: hearth and the four types {T(4, 6)}.** We show that K-pop’s hearth is Seoul, that it first spread to nearby countries (distance decay), and what relocation and expansion (contagious, hierarchical, stimulus) mean. Students fill in Part 1.",
    f"**Video: relocation {T(6, 7)}.** We show Koreatown in Los Angeles, the group Solid moving from L.A. to Seoul, and real footage of Seoul and Koreatown. Students fill in the relocation row.",
    f"**Video: contagious and hierarchical {T(7, 9)}.** We show “Gangnam Style” going viral, then big companies and famous people spreading K-pop from the top down. Students fill in those two rows.",
    f"**Video: stimulus {T(9, 10)}.** We show KATSEYE, a U.S. group that trained the K-pop way but sings in English. Students fill in the stimulus row.",
    f"**Video: the internet {T(10, 12)}.** We compare music before and after the internet and explain time-space convergence: K-pop now spreads faster and farther. Students fill in Part 3.",
    f"**Video: effects on culture {T(12, 13)}.** We show cultural convergence (26 Korean words added to the Oxford English Dictionary), changes in language, and cultural divergence (North Korea’s 2020 law). Students fill in Part 4.",
    f"**Conclusion: video wrap-up {T(13)} and live close (Allen, {CLOSE} seconds).** We go over all four types with their key words (move, viral, top down, changes) and the main idea: the internet made K-pop spread faster and farther, and it is changing cultures both ways. Students check their notes and hand them in, and we check them with our answer key.",
], STEP, gap=80, last=160)

WORKS = [
    "*AP Human Geography Course and Exam Description.* College Board, 2020, apcentral.collegeboard.org/media/pdf/ap-human-geography-course-and-exam-description.pdf. Accessed 6 Dec. 2026.",
    "“BTS’ ‘Dynamite’ Music Video Sets 3 Guinness World Records.” *The Korea Times*, 3 Sept. 2020, www.koreatimes.co.kr/entertainment/k-pop/20200903/bts-dynamite-music-video-sets-3-guinness-world-records. Accessed 30 Nov. 2026.",
    "Chappell, Carmin. “Get to Know KATSEYE: The Global Girl Group Styled After K-Pop Superstars.” *GRAMMY.com*, Recording Academy, 13 Aug. 2024, www.grammy.com/news/everything-to-know-about-katseye-global-girl-group-k-pop. Accessed 30 Nov. 2026.",
    "“First Video to Receive One Billion Views on YouTube.” *Guinness World Records*, www.guinnessworldrecords.com/world-records/107048-first-video-to-receive-one-billion-views. Accessed 30 Nov. 2026.",
    "Kim, Heeyun. “Over 200 Million Hallyu Fans Worldwide... 24 Times Increase in 12 Years.” *The Asia Business Daily*, 13 Mar. 2024, www.asiae.co.kr/en/article/2024031222251006310. Accessed 30 Nov. 2026.",
    "Martins, Chris. “‘Gangnam Style’ PSY Signs with Bieber’s Dream Team.” *SPIN*, 4 Sept. 2012, www.spin.com/2012/09/gangnam-style-psy-signs-with-biebers-dream-team/. Accessed 30 Nov. 2026.",
    "“North Korea’s Law on Rejecting Reactionary Ideology and Culture: A Comprehensive Backgrounder.” *Daily NK*, 12 July 2026, www.dailynk.com/english/reactionary-culture-law-explained/. Accessed 1 Dec. 2026.",
    "“Oxford English Dictionary Adds 26 Korean Words to ‘Enrich the English Language.’” *As It Happens*, CBC Radio, 6 Oct. 2021, www.cbc.ca/radio/asithappens/as-it-happens-the-wednesday-edition-1.6201947/oxford-english-dictionary-adds-26-korean-words-to-enrich-the-english-language-1.6202011. Accessed 1 Dec. 2026.",
    "Park, Minju. “How 3 LA Kids Embraced R&B, Went to South Korea and Revolutionized K-Pop.” *LAist*, Southern California Public Radio, 16 Mar. 2023, laist.com/news/arts-and-entertainment/how-3-la-kids-embraced-r-b-went-to-korea-and-revolutionized-k-pop. Accessed 30 Nov. 2026.",
]
BIB = "".join(p(t, after=100, ind=(720, 720)) for t in WORKS) + p("Photo and video credits are listed at the end of our video.", before=60, after=0)

# ---------- put the answers in ----------
insert_after("need to submit a copy of this form)", NAMES)
x = x.replace('<w:t xml:space="preserve">Lesson Title: </w:t></w:r>', '<w:t xml:space="preserve">Lesson Title: </w:t></w:r>' + TITLE_RUN, 1)
insert_after("(You may copy and paste relevant standards here)", STANDARDS)
insert_after("(Describe what the student will understand or be able to do as a result of this lesson)", OBJECTIVE)
insert_after("NO KAHOOT", MATERIALS)
insert_after("(SUMMARIZE the background information", SUMMARY)
insert_after("Make sure you have some sort of conclusion", OUTLINE)
insert_after("(aim for at least 3 good academic sources)", BIB)
# keep each prompt on the same page as its answer
for pid in ("3907D15B", "30129F44", "34A5FE1A", "3A01682B", "2B664EEE", "05ACCF65", "556FE909", "1C552F73"):
    i = x.index(f'paraId="{pid}"'); a = x.index("<w:pPr>", i) + len("<w:pPr>")
    if x.startswith('<w:pStyle w:val="Normal"/>', a): a += len('<w:pStyle w:val="Normal"/>')
    x = x[:a] + '<w:keepNext w:val="1"/>' + x[a:]
open(DOC, "w", encoding="utf-8").write(x)

# ---------- list styles: bullets (id 2) and numbered steps (id 3) ----------
n = open(NUM, encoding="utf-8").read()
def lvl(i, fmt, text, left, hang_):
    return (f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:lvlText w:val="{text}"/><w:lvlJc w:val="left"/>'
            f'<w:pPr><w:ind w:left="{left}" w:hanging="{hang_}"/></w:pPr></w:lvl>')
ABS = ('<w:abstractNum w:abstractNumId="2"><w:nsid w:val="5B1E0C21"/><w:multiLevelType w:val="hybridMultilevel"/>'
       + lvl(0, "bullet", "•", 360, 360) + '</w:abstractNum>'
       + '<w:abstractNum w:abstractNumId="3"><w:nsid w:val="5B1E0C22"/><w:multiLevelType w:val="hybridMultilevel"/>'
       + lvl(0, "decimal", "%1.", 360, 360) + '</w:abstractNum>')
i = n.index('<w:num w:numId="1">')
n = n[:i] + ABS + n[i:]
n = n.replace("</w:numbering>", '<w:num w:numId="2"><w:abstractNumId w:val="2"/></w:num><w:num w:numId="3"><w:abstractNumId w:val="3"/></w:num></w:numbering>')
open(NUM, "w", encoding="utf-8").write(n)
words = len(re.sub(r"<[^>]+>", " ", NAMES + STANDARDS + OBJECTIVE + MATERIALS + SUMMARY + OUTLINE + BIB).split())
print("filled:", len(WORKS), "sources,", words, "words of answers; summary", len(re.sub(r"<[^>]+>", " ", SUMMARY).split()), "words")
