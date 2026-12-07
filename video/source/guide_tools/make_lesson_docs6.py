# Builds the lesson plan, guided notes (+ answer key), presenter cue cards and Q&A prep sheet.
#   python make_lesson_docs.py <out_dir>
import os, sys, re
import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Inches, Cm

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
PINK, BLUE, GRAY, INK, RED = RGBColor(0xE0, 0x1E, 0x78), RGBColor(0x2F, 0x7D, 0xE1), RGBColor(0x66, 0x63, 0x77), RGBColor(0x1E, 0x1B, 0x2E), RGBColor(0xC6, 0x28, 0x28)
TYPE_HEX = {"Relocation": "17A2B8", "Contagious": "E91E78", "Hierarchical": "7B3FE4", "Stimulus": "F26B1D"}
TITLE = "From Seoul to the World: How K-pop Spread Across the Globe"
NAMES = "Sai Htoo and Allen Fayson"
import json
WB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "wb")
TC = json.load(open(os.path.join(WB, "timing6_class.json"))); TY = json.load(open(os.path.join(WB, "timing6.json")))
def mmss(s): s = int(round(s)); return f"{s // 60}:{s % 60:02d}"
def ch(i, data=TC): return next(x for x in data if x["id"] == i)["start"]
CLEN = TC[-1]["start"] + TC[-1]["dur"]; YLEN = TY[-1]["start"] + TY[-1]["dur"]
OPEN, CLOSE = 15, 20  # live opening and closing, in seconds
def L(t): return mmss(OPEN + t)  # lesson clock (the video starts after the live opening)


def new_doc(margins=0.9):
    d = docx.Document()
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st.paragraph_format.space_after = Pt(4)
    for s in d.sections:
        s.left_margin = s.right_margin = Inches(margins); s.top_margin = s.bottom_margin = Inches(0.75)
    return d


def shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_); tcPr.append(sh)


def borders(table, sz=6, color="9A97AA"):
    tblPr = table._tbl.tblPr; b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{e}"); el.set(qn("w:val"), "single"); el.set(qn("w:sz"), str(sz)); el.set(qn("w:color"), color); b.append(el)
    tblPr.append(b)


def set_widths(t, widths):
    """Fixed column widths that Word and LibreOffice both respect."""
    t.autofit = False
    tblPr = t._tbl.tblPr; lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    for j, w in enumerate(widths):
        t.columns[j].width = w
        for c in t.columns[j].cells: c.width = w


def header_row(row):  # repeat on each page and stay with the next row
    trPr = row._tr.get_or_add_trPr(); el = OxmlElement("w:tblHeader"); el.set(qn("w:val"), "true"); trPr.append(el)
    for c in row.cells:
        for p in c.paragraphs: p.paragraph_format.keep_with_next = True


def keep_row(row):  # don't split a table row across pages
    trPr = row._tr.get_or_add_trPr(); el = OxmlElement("w:cantSplit"); el.set(qn("w:val"), "true"); trPr.append(el)


def rich(p, text, size=None, color=None):
    """**bold** and *italic* markup inside a paragraph."""
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part: continue
        if part.startswith("**"): r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("*"): r = p.add_run(part[1:-1]); r.italic = True
        else: r = p.add_run(part)
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = color
    return p


def para(d, text, size=None, color=None, after=None, style=None, align=None):
    p = d.add_paragraph(style=style); rich(p, text, size, color)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if align: p.alignment = align
    return p


def bullets(d, items, size=None, style="List Bullet"):
    for it in items:
        p = d.add_paragraph(style=style); rich(p, it, size); p.paragraph_format.space_after = Pt(2)


def cell_text(cell, text, bold=False, size=10.5, color=None, align=None):
    cell.text = ""; p = cell.paragraphs[0]
    for i, line in enumerate(text.split("\n")):
        if i: p = cell.add_paragraph()
        rich(p, f"**{line}**" if bold and line else line, size, color)
        p.paragraph_format.space_after = Pt(1)
        if align: p.alignment = align


def table(d, rows, widths, header_fill="2B2840", size=10.5, fills=None):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.alignment = WD_TABLE_ALIGNMENT.CENTER; borders(t)
    for i, row in enumerate(rows):
        keep_row(t.rows[i])
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = widths[j]
            if i == 0:
                cell_text(c, val, bold=True, size=size, color=RGBColor(0xFF, 0xFF, 0xFF)); shade(c, header_fill)
            else:
                cell_text(c, val, size=size)
                if fills and fills.get((i, j)): shade(c, fills[(i, j)])
    set_widths(t, widths); header_row(t.rows[0])
    return t


# ------------------------------------------------------------------------------------------------
# Sources (MLA 9th edition). Dates of access are when we checked each page.
WORKS = [
    ("AP Human Geography Course and Exam Description.", "*AP Human Geography Course and Exam Description.* College Board, apcentral.collegeboard.org/courses/ap-human-geography. Accessed 30 Nov. 2026."),
    ("BTS", "\"BTS' 'Dynamite' Music Video Sets 3 Guinness World Records.\" *The Korea Times*, 3 Sept. 2020, www.koreatimes.co.kr/entertainment/k-pop/20200903/bts-dynamite-music-video-sets-3-guinness-world-records. Accessed 30 Nov. 2026."),
    ("Cha1", "Cha, E. \"FIFTY FIFTY Ties Record for Longest-Charting K-Pop Girl Group Song on Billboard's Hot 100 as 'Cupid' Rises to New Peak.\" *Soompi*, 16 May 2023, www.soompi.com/article/1587698wpp/fifty-fifty-ties-record-for-longest-charting-k-pop-girl-group-song-on-billboards-hot-100-as-cupid-rises-to-new-peak. Accessed 1 Dec. 2026."),
    ("Cha2", "---. \"HUNTR/X's 'Golden' Overtakes TLC's 'Waterfalls' to Become Girl Group Song with 2nd Longest No. 1 Run on Billboard Hot 100.\" *Soompi*, 7 Oct. 2025, www.soompi.com/article/1789134wpp/huntr-xs-golden-overtakes-tlcs-waterfalls-to-become-girl-group-song-with-2nd-longest-no-1-run-on-billboard-hot-100. Accessed 1 Dec. 2026."),
    ("Chappell", "Chappell, Carmin. \"Get to Know KATSEYE: The Global Girl Group Styled After K-Pop Superstars.\" *GRAMMY.com*, Recording Academy, 13 Aug. 2024, www.grammy.com/news/everything-to-know-about-katseye-global-girl-group-k-pop. Accessed 30 Nov. 2026."),
    ("First", "\"First Video to Receive One Billion Views on YouTube.\" *Guinness World Records*, www.guinnessworldrecords.com/world-records/107048-first-video-to-receive-one-billion-views. Accessed 30 Nov. 2026."),
    ("Jung", "Jung, Joo-ri, and Jihae Lee. \"Map Showing K-pop's Popularity by Global Region Released.\" *Korea.net*, Korean Culture and Information Service, 27 Aug. 2019, www.korea.net/NewsFocus/Culture/view?articleId=174587. Accessed 1 Dec. 2026."),
    ("Kang", "Kang, Hankil. \"United States Is Home to 2.56 Million Koreans—More Than Any Other Country.\" *Korea Daily*, 2 Jan. 2026, en.koreadaily.com/?p=56599. Accessed 1 Dec. 2026."),
    ("K-pop Industry", "\"K-pop Industry Closely Observes Hallyu Ban Developments... Park Jinyoung Hopes 'Popular Culture Brings Nations Closer.'\" *The Asia Business Daily*, 2 Nov. 2025, www.asiae.co.kr/en/article/2025110220271927638. Accessed 1 Dec. 2026."),
    ("Kim", "Kim, Heeyun. \"Over 200 Million Hallyu Fans Worldwide... 24 Times Increase in 12 Years.\" *The Asia Business Daily*, 13 Mar. 2024, www.asiae.co.kr/en/article/2024031222251006310. Accessed 30 Nov. 2026."),
    ("Korean Wave", "\"Korean Wave.\" *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Korean_Wave. Accessed 30 Nov. 2026."),
    ("Lang", "Lang, Brent. \"'KPop Demon Hunters' Is Netflix's Most-Watched Movie Ever.\" *Variety*, 26 Aug. 2025, au.variety.com/2025/film/news/kpop-demon-hunters-netflix-most-watched-movie-history-26899/. Accessed 1 Dec. 2026."),
    ("Lee", "Lee, Jonggil. \"'Dynamite' Fireworks... BTS Becomes First Korean Artist to Top Billboard Singles Chart.\" *The Asia Business Daily*, 1 Sept. 2020, www.asiae.co.kr/en/article/2020090108122589503. Accessed 1 Dec. 2026."),
    ("Listen", "\"Listen to My Heart (BoA Album).\" *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Listen_to_My_Heart_(BoA_album). Accessed 30 Nov. 2026."),
    ("Martins", "Martins, Chris. \"'Gangnam Style' PSY Signs with Bieber's Dream Team.\" *SPIN*, 4 Sept. 2012, www.spin.com/2012/09/gangnam-style-psy-signs-with-biebers-dream-team/. Accessed 30 Nov. 2026."),
    ("NiziU", "\"NiziU.\" *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/NiziU. Accessed 30 Nov. 2026."),
    ("North Korea", "\"North Korea's Law on Rejecting Reactionary Ideology and Culture: A Comprehensive Backgrounder.\" *Daily NK*, 12 July 2026, www.dailynk.com/english/reactionary-culture-law-explained/. Accessed 1 Dec. 2026."),
    ("Oxford", "\"Oxford English Dictionary Adds 26 Korean Words to 'Enrich the English Language.'\" *As It Happens*, CBC Radio, 6 Oct. 2021, www.cbc.ca/radio/asithappens/as-it-happens-the-wednesday-edition-1.6201947/oxford-english-dictionary-adds-26-korean-words-to-enrich-the-english-language-1.6202011. Accessed 1 Dec. 2026."),
    ("Park1", "Park, Minju. \"How a K-Pop Festival Celebrating All Things Korean Started in SoCal.\" *LAist*, Southern California Public Radio, 30 Mar. 2023, laist.com/news/arts-and-entertainment/how-a-k-pop-festival-celebrating-all-things-korean-started-in-socal. Accessed 1 Dec. 2026."),
    ("Park2", "---. \"How 3 LA Kids Embraced R&B, Went to South Korea and Revolutionized K-Pop.\" *LAist*, Southern California Public Radio, 16 Mar. 2023, laist.com/news/arts-and-entertainment/how-3-la-kids-embraced-r-b-went-to-korea-and-revolutionized-k-pop. Accessed 30 Nov. 2026."),
    ("Quinn", "Quinn, Ryan. \"Foreign Language Enrollment Sees Steepest Decline on Record.\" *Inside Higher Ed*, 16 Nov. 2023, www.insidehighered.com/news/faculty/curriculum/2023/11/16/foreign-language-enrollment-sees-steepest-decline-record. Accessed 1 Dec. 2026."),
    ("SB19", "\"SB19.\" *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/SB19. Accessed 30 Nov. 2026."),
]
MEDIA = [
    "Downtowngal. *Trilingual Sign, 8th Street, Los Angeles.* Wikimedia Commons, commons.wikimedia.org/wiki/File:Trilingual_sign_8th_Street_Los_Angeles.jpg. Licensed under CC BY-SA 4.0. Accessed 30 Nov. 2026.",
    "Gehägeberg, Matthäus. *K-Pop Random Play Dance in Helsinki 2025.* Wikimedia Commons, commons.wikimedia.org/wiki/File:K-Pop_Random_Play_Dance_in_Helsinki_2025.jpg. Licensed under CC BY 4.0. Accessed 30 Nov. 2026.",
    "Hively, Ken. *Olympic Blvd. in Koreatown, Los Angeles.* *Los Angeles Times*, via Wikimedia Commons, commons.wikimedia.org/wiki/File:Olympic_Blvd._in_Koreatown,_Los_Angeles.jpg. Licensed under CC BY 4.0. Accessed 30 Nov. 2026.",
    "Jeon, Han. *BTS Performing.* Korea.net / Korean Culture and Information Service, via Wikimedia Commons, commons.wikimedia.org/wiki/File:KOCIS_Korea_Mnet_BTS_01_(12986916653).jpg. Licensed under CC BY-SA 2.0. Accessed 30 Nov. 2026.",
    "---. *PSY Performing \"Gangnam Style.\"* Korea.net / Korean Culture and Information Service, via Wikimedia Commons, commons.wikimedia.org/wiki/File:Gangnam_Style_PSY_05logo_(8037754861).jpg. Licensed under CC BY-SA 2.0. Accessed 30 Nov. 2026.",
    "---. *PSY Concert Crowd, Seoul.* Korea.net / Korean Culture and Information Service, via Wikimedia Commons, commons.wikimedia.org/wiki/File:PSY_Gangnam_Style_Seoul_05_logo.jpg. Licensed under CC BY-SA 2.0. Accessed 30 Nov. 2026.",
    "Johnson, M. *Koreatown, Los Angeles.* Wikimedia Commons, commons.wikimedia.org/wiki/File:Koreatown,_Los_Angeles_(440759406).jpg. Public domain. Accessed 30 Nov. 2026.",
    "kallerna. *N Seoul Tower View.* Wikimedia Commons, commons.wikimedia.org/wiki/File:N_Seoul_Tower_view_2.jpg. Licensed under CC BY-SA 4.0. Accessed 30 Nov. 2026.",
    "Mixkit. Stock video footage of Seoul, South Korea (city skyline, street screens, Heunginjimun Gate, Cheonggyecheon stream). *Mixkit*, mixkit.co/free-stock-video/seoul/. Mixkit Restricted License (personal and non-commercial use; class version only). Accessed 30 Nov. 2026.",
    "NASA's Scientific Visualization Studio. *Day-Night Cycle with Blue Marble and Black Marble Nightlights.* Wikimedia Commons, commons.wikimedia.org/wiki/File:SOS_-_Day-Night_cycle_with_Blue_Marble_and_Black_Marble_Nightlights_(SVS5477_-_day-night_KSC_SOS_stills_00297).png. Public domain. Accessed 30 Nov. 2026.",
    "Takipoint123. *Seoul Night Skyline 2018.* Wikimedia Commons, commons.wikimedia.org/wiki/File:Seoul_night_skyline_2018.jpg. Licensed under CC BY-SA 4.0. Accessed 30 Nov. 2026.",
    "The White House. *BTS at the White House on May 31, 2022.* Wikimedia Commons, commons.wikimedia.org/wiki/File:BTS_at_the_White_House_on_May_31,_2022_03.jpg. Public domain. Accessed 30 Nov. 2026.",
]


def works_cited(d, items, heading):
    h = d.add_paragraph(); h.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = h.add_run(heading); r.bold = True; r.font.size = Pt(13)
    for it in items:
        p = d.add_paragraph(); rich(p, it, 11)
        pf = p.paragraph_format; pf.left_indent = Inches(0.5); pf.first_line_indent = Inches(-0.5); pf.line_spacing = 1.5; pf.space_after = Pt(0)


# ================================================================================================
# 1) LESSON PLAN
d = new_doc()
d.add_heading(TITLE, 0)
para(d, "**Quarter 2 Mini-Lesson Plan · AP Human Geography**", 13, PINK, after=2)
_half = round((OPEN + CLEN + CLOSE) / 30) / 2; _len = f"{int(_half)}½" if _half % 1 else f"{int(_half)}"
para(d, f"**Presenters:** {NAMES}     **Length:** about {_len} minutes (inside the 5–10 minute limit)", after=10)

d.add_heading("1. Relevant APHG standards", 1)
para(d, "**Topic 3.4, Types of Diffusion**", after=1)
bullets(d, [
    "**Enduring Understanding IMP-3:** The interaction of people contributes to the spread of cultural practices.",
    "**Learning Objective IMP-3.A:** Define the types of diffusion.",
    "**Essential Knowledge IMP-3.A.1:** Relocation and expansion—including contagious, hierarchical, and stimulus expansion—are types of diffusion.",
])
para(d, "**Topic 3.6, Contemporary Causes of Diffusion**", after=1)
bullets(d, [
    "**Enduring Understanding SPS-3:** Cultural ideas, practices, and innovations change or disappear over time.",
    "**Learning Objective SPS-3.A:** Explain how historical processes impact current cultural patterns.",
    "**Essential Knowledge SPS-3.A.4:** Communication technologies, such as the internet and the time-space convergence, are reshaping and accelerating interactions among people; changing cultural practices, as in the increasing use of English and the loss of indigenous languages; and creating cultural convergence and divergence.",
])

d.add_heading("2. Topic and objective", 1)
para(d, "**Topic:** How K-pop spread from one city, Seoul, to the whole world. We use K-pop as one specific case study that shows all four types of diffusion and how the internet changed the speed and reach of diffusion.")
para(d, "**Objective:** Students will be able to identify the types of diffusion (relocation, contagious, hierarchical, and stimulus) in the spread of K-pop from South Korea to the rest of the world and explain how the internet and social media made it spread faster and farther than music trends could in the past. Students will show this by completing guided notes that connect each type of diffusion to a real example from K-pop's spread.")
para(d, "**Success criteria (how we'll know it worked):**", after=1)
bullets(d, [
    "Students can define all four types of diffusion and give one K-pop example of each (guided notes).",
    "Students can name the key word for each type (move, viral, top down, changes), which the video's recap card reviews at the end.",
    "Students can explain time-space convergence using a fact from the lesson (\"Gangnam Style\" took 159 days to reach a billion views; \"Dynamite\" got over 100 million in one day).",
])

d.add_heading("3. Key vocabulary", 1)
table(d, [
    ["Term", "Meaning (in our words)", "K-pop example"],
    ["Hearth", "The place where a cultural trait starts", "Seoul, South Korea"],
    ["Distance decay", "A trait gets weaker the farther it gets from the hearth", "K-pop reached China, Taiwan, and Japan first"],
    ["Relocation diffusion", "People move and bring their culture with them", "Koreatown, Los Angeles; the group Solid"],
    ["Contagious diffusion", "Spreads person to person, like a virus or going viral", "\"Gangnam Style\" shares and dance copies"],
    ["Hierarchical diffusion", "Spreads from the top down: powerful people, companies, or big cities first", "Celebrity tweets; big agencies; KCON in the L.A. area first"],
    ["Stimulus diffusion", "The idea spreads, but changes to fit the new culture", "KATSEYE, NiziU, SB19 (P-pop)"],
    ["Time-space convergence", "Technology shrinks the time it takes ideas to travel", "\"Dynamite\": 101.1 million views in 24 hours"],
    ["Cultural convergence / divergence", "Cultures becoming more alike / places resisting outside culture", "26 Korean words added to the OED / North Korea's 2020 law"],
    ["Hallyu", "\"Korean Wave\": the global spread of Korean pop culture", "About 225 million fans in 119 countries (2023)"],
], [Inches(1.6), Inches(2.75), Inches(2.45)], size=10)

d.add_heading("4. Content summary", 1)
SUMMARY = [
    ("Hearth and early spread.", "K-pop's hearth is Seoul, South Korea's capital and media center, where the big entertainment companies and TV networks are. In 1992, Seo Taiji and Boys mixed American rap and hip-hop with Korean pop on national TV, which many people see as the start of modern K-pop. At first the music spread mostly to nearby countries (China and Taiwan in the late 1990s, then Japan), which fits **distance decay**. Chinese media started calling the trend *Hallyu*, the Korean Wave, around 1999, and in 2002 BoA's album *Listen to My Heart* became the first album by a Korean singer to reach No. 1 on Japan's Oricon chart."),
    ("Relocation diffusion.", "About 7 million Koreans live outside Korea, and the U.S. has the most, about 2.56 million (Kang). Korean immigrants built neighborhoods like Koreatown in Los Angeles, with Korean shops, restaurants, and karaoke rooms (*noraebang*), and kept sharing music from home. Koreatown's **cultural landscape** shows this: one bakery sign on 8th Street is written in Korean, English, and Spanish. Relocation also went the other way: in the 1990s, the Korean American group Solid moved from Los Angeles County to Seoul and brought R&B and hip-hop with them (Park, \"How 3 LA Kids\")."),
    ("Contagious diffusion.", "PSY's \"Gangnam Style\" (July 2012) spread from person to person as people shared it and copied the horse dance. It became the first YouTube video ever to reach one billion views, about 159 days after its release (\"First Video\"). In 2023, a sped-up version of FIFTY FIFTY's \"Cupid\" went viral on TikTok, and the song climbed to No. 17 on the Billboard Hot 100 even though the group was new and from a small company (Cha, \"FIFTY FIFTY\"). Fans also spread K-pop themselves by translating lyrics, posting clips, and holding dance events like K-pop random play dances around the world."),
    ("Hierarchical diffusion.", "K-pop also spreads from the top down. A few large companies in Seoul (SM, YG, JYP, and HYBE) decide where their groups debut and tour. \"Gangnam Style\" exploded in the U.S. after celebrities like Katy Perry tweeted about it, and in September 2012 Justin Bieber's manager, Scooter Braun, signed PSY (Martins). Big cities usually come first: the first KCON fan convention was held in Irvine, in the Los Angeles area, on October 13, 2012, with about 10,000 fans; by 2022 it drew 90,000 (Park, \"How a K-Pop Festival\")."),
    ("Stimulus diffusion.", "K-pop itself started through stimulus diffusion: American hip-hop reached Korea and was remade with Korean lyrics and style. Now the K-pop *system* (auditions, years of training, synchronized dance) is spreading and changing to fit new places. KATSEYE is a U.S.-based girl group created by HYBE and Geffen Records that trained the K-pop way but sings in English (Chappell). Other examples are NiziU in Japan and SB19, a Filipino \"P-pop\" group trained by a Korean company. BTS also recorded \"Dynamite\" entirely in English to reach a global audience."),
    ("Contemporary causes: the internet (Topic 3.6).", "Before the internet, music traveled by radio, TV, and CDs, one country at a time, and record labels decided what people heard. Today a song from Seoul plays everywhere at the same moment on YouTube, TikTok, and streaming apps, and fans do much of the spreading. This is **time-space convergence**: \"Gangnam Style\" needed 159 days for a billion views in 2012, but \"Dynamite\" got 101.1 million views in its first 24 hours in 2020 (\"BTS' 'Dynamite'\") and debuted at No. 1 on the Billboard Hot 100, a first for an all-South Korean act (Lee). Distance matters much less now: from mid-2018 to mid-2019, 89.1% of the YouTube views of 76 K-pop acts came from outside South Korea (Jung and Lee). By 2023 there were about 225 million Hallyu fans in 119 countries (Kim), and in 2025 the animated film *KPop Demon Hunters* became Netflix's most-watched movie ever (Lang), with its song \"Golden\" reaching No. 1 on the Hot 100 (Cha, \"HUNTR/X's\")."),
    ("Effects on culture: convergence, language, and divergence.", "K-pop's spread shows **cultural convergence**: in 2021, the Oxford English Dictionary added 26 Korean words, such as *hallyu*, *K-drama*, and *daebak* (\"Oxford English Dictionary\"). It also changes language use in two directions: K-pop uses a lot of English, but Korean is spreading too, since college enrollment in Korean classes in the U.S. grew 38.3% from 2016 to 2021 while most other languages dropped (Quinn). It also causes **cultural divergence**, when places push back: North Korea's 2020 Reactionary Ideology and Culture Rejection Act harshly punishes people for watching or sharing South Korean shows and music (\"North Korea's Law\"), and China has unofficially limited Korean entertainment since 2016 (\"K-pop Industry\")."),
]
for head, body in SUMMARY:
    p = d.add_paragraph(); rich(p, f"**{head}** {body}"); p.paragraph_format.space_after = Pt(6)

d.add_heading("5. Lesson outline (minute by minute)", 1)
para(d, f"We play the class version of our video ({mmss(CLEN)}) from start to finish, with a short live opening and closing. Video times are shown in brackets.", after=4)
OUTLINE = [
    ["Time", "What happens", "Who", "Students do"],
    [f"0:00–{mmss(OPEN)}", "**Live opening.** Quick hello in our own words; guided notes are already on desks: \"Fill in the blanks while you watch.\"", "Sai", "Get guided notes and a pencil ready"],
    [f"{mmss(OPEN)}–{L(ch(4))}", f"**Video: Intro, goals, and the hook** [0:00–{mmss(ch(4))}]. K-pop is everywhere; big numbers: 1 billion views, No. 1 on Billboard, 225 million fans.", "Video (our voices)", "Fill in Part 1"],
    [f"{L(ch(4))}–{L(ch(6))}", f"**Video: Timeline and the four types** [{mmss(ch(4))}–{mmss(ch(6))}]. Hearth = Seoul; 1992 to 2025 timeline; distance decay; relocation vs. expansion.", "Video", "Fill in Part 1 and the \"key word\" column"],
    [f"{L(ch(6))}–{L(ch(7))}", f"**Video: Relocation + Real Korea footage** [{mmss(ch(6))}–{mmss(ch(7))}]. Koreatown L.A., Solid; real video of Seoul's cultural landscape and real Koreatown photos.", "Video", "Fill in the relocation row"],
    [f"{L(ch(7))}–{L(ch(10))}", f"**Video: Contagious, hierarchical, stimulus** [{mmss(ch(7))}–{mmss(ch(10))}]. \"Gangnam Style,\" \"Cupid\" on TikTok; big agencies, celebrity tweets, KCON; Seo Taiji, KATSEYE, \"Dynamite.\"", "Video", "Fill in the other three rows"],
    [f"{L(ch(10))}–{L(ch(13))}", f"**Video: The internet and effects on culture** [{mmss(ch(10))}–{mmss(ch(13))}]. Before vs. after the internet; time-space convergence; convergence, language, divergence.", "Video", "Fill in Parts 3 and 4"],
    [f"{L(ch(13))}–{L(CLEN)}", f"**Video: Wrap-up** [{mmss(ch(13))}–{mmss(CLEN)}]. Recap card with all four types and their key words; the internet sped it all up; culture changes both ways; photo credits.", "Video", "Check that every blank is filled"],
    [f"{L(CLEN)}–{L(CLEN + CLOSE)}", "**Live close.** We thank the class and point back to the four key words: move, viral, top down, changes. Students hand in their guided notes.", "Allen", "Hand in guided notes"],
]
table(d, OUTLINE, [Inches(0.95), Inches(3.55), Inches(1.0), Inches(1.4)], size=9.5)
para(d, f"*Timing backup:* if we are running long, we play the YouTube version of the video instead ({mmss(YLEN)}, no Real Korea segment). That brings the whole lesson to about {mmss(OPEN + YLEN + CLOSE)}. If the teacher asks questions afterward, we use our Q&A prep sheet.", 10, GRAY)

d.add_heading("6. Materials and visual aids", 1)
bullets(d, [
    "**Our video** (class version, " + mmss(CLEN) + "): a hand-drawn, pencil-style cartoon starring the two of us as animated characters, a timeline, maps, charts, and real photos of PSY, BTS, Seoul, and Koreatown, plus real video footage of Seoul. All visuals have on-screen credits.",
    "Projector and speakers.",
    "**Guided notes handout**, one per student (answer key for us and the teacher).",
    "**Presenter cue cards** (keywords only) and our **Q&A prep sheet**.",
])

d.add_heading("7. Keeping the class engaged", 1)
bullets(d, [
    "**Guided notes:** students fill in blanks the whole time, so they stay focused on the video.",
    "**Real voices and characters:** the video is narrated by the two of us, and our cartoon characters (or our faces in a small circle) show who is talking.",
    "**Real photos and footage:** PSY, BTS, Seoul, and Koreatown, plus real video of Seoul in the class version, connect the ideas to real places.",
    "**Short chapters with titles** and big animated numbers keep the pace up; the video is about " + mmss(CLEN) + " long.",
    "**Recap card:** the wrap-up shows all four types with their key words, so students can check their notes.",
])

d.add_heading("8. Assessment (checking for understanding)", 1)
bullets(d, [
    "**Guided notes (formative):** the completed notes show whether students caught each type of diffusion, its key word, and a K-pop example. We collect them and check them with the answer key.",
    "**Recap check:** if many notes are missing a type, we review it with its key word and \"spot it\" question: *Did people move? Did it go person to person? Did it start at the top? Did the idea change to fit the new place?*",
])

d.add_heading("9. How we'll present (not reading slides)", 1)
bullets(d, [
    "We recorded our voiceover in our own words from **keyword cue cards**, instead of reading slides. The video uses our best takes.",
    "The live opening and closing are done without notes.",
    "We studied the research behind every fact (see Works Cited) and practiced explaining each part.",
])

d.add_page_break()
works_cited(d, [w for _, w in WORKS], "Works Cited")
d.add_paragraph()
works_cited(d, MEDIA, "Images and Video Cited")
p = d.add_paragraph(); p.paragraph_format.space_before = Pt(8)
rich(p, "*Animations, drawings, charts, and sound effects were made for this video. The real Seoul footage (Mixkit) appears only in the class version and is not uploaded online.*", 10, GRAY)
d.save(f"{OUT}/Lesson_Plan_K-pop_Diffusion.docx")


# ================================================================================================
# 2) GUIDED NOTES (student copy + answer key share one builder)
def guided(key):
    d = new_doc(0.7)
    st = d.styles["Normal"]; st.font.size = Pt(11)
    p = d.add_paragraph(); rich(p, "Name: ______________________________     Period: ______     Date: ____________", 10.5)
    if key:
        p = d.add_paragraph(); r = p.add_run("ANSWER KEY"); r.bold = True; r.font.color.rgb = RED; r.font.size = Pt(14)
    h = d.add_paragraph(); r = h.add_run("Guided Notes: " + TITLE); r.bold = True; r.font.size = Pt(15); r.font.color.rgb = PINK
    para(d, "AP Human Geography · Topic 3.4 (Types of Diffusion) and Topic 3.6 (Contemporary Causes of Diffusion) · Fill in the blanks as you watch.", 10, GRAY, after=6)

    def line(text):  # text with [[answer]] placeholders resolved per version
        p = d.add_paragraph(); p.paragraph_format.space_after = Pt(5)
        for part in re.split(r"(\{[^}]+\})", text):
            if part.startswith("{"):
                ans = part[1:-1]
                if key:
                    r = p.add_run(" " + ans + " "); r.bold = True; r.underline = True; r.font.color.rgb = RED
                else:
                    p.add_run("_" * max(10, int(len(ans) * 1.6)))
            else:
                rich(p, part)
        return p

    def sec(t):
        p = d.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(3)
        r = p.add_run(t); r.bold = True; r.font.size = Pt(12.5); r.font.color.rgb = INK

    sec("Part 1: Where it started")
    line("1. A {hearth} is the place where a cultural trait starts. K-pop's is {Seoul}, South Korea.")
    line("2. In {1992}, Seo Taiji and Boys mixed American {hip-hop} (rap) with Korean pop.")
    line("3. At first K-pop spread to nearby countries. A trait getting weaker farther from its hearth is called {distance decay}.")
    line("4. The two big kinds of diffusion: {relocation} (people move) and {expansion} (spreads to more people while staying strong at home).")

    sec("Part 2: The four types in K-pop")
    rows = [["Type", "Key word / question", "K-pop example"],
            ["Relocation", "People {move}. Did people physically move?", "Koreatown in {Los Angeles}; the group {Solid} brought R&B from L.A. to Seoul"],
            ["Contagious", "Person to person, like going {viral}", "\"Gangnam Style\" hit 1 billion views in about {159} days; \"Cupid\" spread on {TikTok}"],
            ["Hierarchical", "From the {top} down (stars, big companies, big cities)", "Stars like {Katy Perry} tweeted \"Gangnam Style\"; the first KCON was near L.A. in {2012}"],
            ["Stimulus", "The idea spreads but {changes} to fit a new culture", "{KATSEYE}, a U.S. group trained the K-pop way, sings in {English}"]]
    t = d.add_table(rows=len(rows), cols=3); borders(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        keep_row(t.rows[i])
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = [Inches(1.2), Inches(2.6), Inches(3.3)][j]; c.text = ""; p = c.paragraphs[0]
            if i == 0:
                r = p.add_run(val); r.bold = True; r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); shade(c, "2B2840"); continue
            if j == 0:
                r = p.add_run(val); r.bold = True; r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); shade(c, TYPE_HEX[val]); continue
            for part in re.split(r"(\{[^}]+\})", val):
                if part.startswith("{"):
                    ans = part[1:-1]
                    if key: r = p.add_run(ans); r.bold = True; r.underline = True; r.font.color.rgb = RED
                    else: p.add_run("_" * max(9, int(len(ans) * 1.5)))
                else: p.add_run(part)
            p.paragraph_format.space_after = Pt(2)
        t.rows[i].height = Cm(1.25) if i else Cm(0.7)
    set_widths(t, [Inches(1.15), Inches(2.6), Inches(3.35)])

    sec("Part 3: The internet (Topic 3.6)")
    line("5. Before the internet, music spread by radio, TV, and CDs, one {country} at a time.")
    line("6. {Time-space convergence}: better technology shrinks the time it takes ideas to travel.")
    line("7. \"Dynamite\" got over {100} million YouTube views in its first 24 hours.")
    line("8. In 2019, about {89}% of K-pop's YouTube views came from {outside} South Korea.")

    sec("Part 4: Effects on culture")
    line("9. Cultural {convergence}: cultures become more alike. In 2021 the Oxford English Dictionary added {26} Korean words.")
    line("10. Language: K-pop spreads English, but {Korean} classes at U.S. colleges grew about 38% (2016–2021).")
    line("11. Cultural {divergence}: places push back. Example: {North Korea} passed a law in 2020 punishing people for watching South Korean shows.")

    return d


guided(False).save(f"{OUT}/Guided_Notes_Student_Handout.docx")
guided(True).save(f"{OUT}/Guided_Notes_ANSWER_KEY.docx")


# ================================================================================================
# 3) PRESENTER CUE CARDS (keywords only, so we explain in our own words)
CARDS = [
    ("LIVE", "Opening (live)", "0:00, before the video", ["Hi, names", "Guided notes on your desk", "Fill in the blanks while you watch"], ""),
    ("SAI/ALLEN", "1–2. Intro + goals", f"video {mmss(ch(1))}", ["Seoul → whole world", "Topics 3.4 + 3.6", "3 goals: identify the 4 types · explain the internet · describe how cultures change"], ""),
    ("ALLEN/SAI", "3. Hook", f"video {mmss(ch(3))}", ["K-pop is everywhere", "Korean songs went global: how?", "big numbers → diffusion"], "1 billion views (2012) · No. 1 Hot 100 (2020) · 225 million fans, 119 countries (2023)"),
    ("SAI/ALLEN", "4. Timeline", f"video {mmss(ch(4))}", ["hearth = Seoul", "Seo Taiji and Boys: rap + K-pop", "Hallyu = Korean Wave", "neighbors first = distance decay", "online → distance stops mattering"], "1992 · 1999 Hallyu · 2002 BoA No. 1 in Japan · 2012 Gangnam · 2020 Dynamite · 2025 KPop Demon Hunters"),
    ("ALLEN/SAI", "5. The four types", f"video {mmss(ch(5))}", ["relocation = people MOVE", "expansion = spreads, stays strong at home", "contagious = virus", "hierarchical = top down", "stimulus = idea CHANGES"], ""),
    ("SAI/ALLEN", "6. Relocation", f"video {mmss(ch(6))}", ["Koreatown L.A., noraebang", "immigrants share music from home", "reverse: Solid, L.A. → Seoul, R&B", "Spot it: did people MOVE?"], "≈7 million Koreans abroad · ≈2.5 million in the U.S."),
    ("SAI/ALLEN", "6½. Real Korea (class version)", f"video {mmss(ch(6.5))}", ["this is Seoul, the hearth", "giant screens = cultural landscape", "Heunginjimun Gate, 1398: old + new", "Cheonggyecheon stream", "Koreatown, ~6,000 miles away", "sign in 3 languages", "= relocation"], ""),
    ("ALLEN/SAI", "7. Contagious", f"video {mmss(ch(7))}", ["going viral", "Gangnam: share + horse dance", "\"Cupid\": sped-up on TikTok", "fans translate, post, teach dances", "catch it from far away"], "1 billion in ~159 days · \"Cupid\" No. 17 Hot 100 (2023)"),
    ("SAI/ALLEN", "8. Hierarchical", f"video {mmss(ch(8))}", ["pyramid", "SM, YG, JYP, HYBE choose where", "Katy Perry tweet → Bieber's manager signs PSY", "big cities first: KCON", "Gangnam = contagious AND hierarchical"], "KCON: 2012, Irvine (L.A. area)"),
    ("ALLEN/SAI", "9. Stimulus", f"video {mmss(ch(9))}", ["idea spreads but CHANGES", "K-pop began this way: hip-hop + Korean", "KATSEYE: HYBE + Geffen, English", "\"Dynamite\" in English", "Spot it: did the idea CHANGE?"], ""),
    ("ALLEN/SAI", "10. Before vs. after the internet", f"video {mmss(ch(10))}", ["before: radio, TV, CDs, one country at a time", "labels decided", "now: YouTube/TikTok, everywhere at once", "fans spread it"], "\"Dynamite\": over 100 million views in 24 hrs (101.1 million)"),
    ("ALLEN/SAI", "11. Time-space convergence", f"video {mmss(ch(11))}", ["tech shrinks travel time of ideas", "FASTER: 159 days vs. 1 day", "FARTHER: 89% outside Korea", "1 in 10 from the hearth"], ""),
    ("SAI/ALLEN", "12. Effects on culture", f"video {mmss(ch(12))}", ["convergence: more alike → OED 26 words", "language: English AND Korean spreading", "divergence: push back → North Korea law, China limits"], "hallyu, K-drama, daebak · Korean classes +38% (2016–21) · N. Korea law 2020 · China since 2016"),
    ("ALLEN/SAI", "13. Wrap-up", f"video {mmss(ch(13))}", ["all 4 types · internet sped it up", "culture changes both ways", "recap: move · viral · top down · changes", "thanks!"], ""),
    ("LIVE", "Closing (live)", "after the video", ["thank you!", "key words: move · viral · top down · changes", "hand in guided notes"], "Teacher asks something? Q&A prep sheet: \"Good question. Based on what we found...\""),
]


def cue_cards():
    d = new_doc(0.5)
    h = d.add_paragraph(); r = h.add_run("Presenter Cue Cards"); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = PINK
    para(d, "Keywords only, so we explain in our own words instead of reading. Print, cut along the lines, and use them to practice and during the live opening and closing. Pink = Sai talks first, blue = Allen talks first, purple = live in class.", 9.5, GRAY, after=6)
    t = d.add_table(rows=(len(CARDS) + 1) // 2, cols=2); borders(t, 12, "6E6A80"); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for k, (who, title, when, keys, nums) in enumerate(CARDS):
        c = t.cell(k // 2, k % 2); c.width = Inches(3.7); c.text = ""
        color = {"LIVE": RGBColor(0x7B, 0x3F, 0xE4)}.get(who, PINK if who.startswith("SAI") else BLUE)
        p = c.paragraphs[0]; r = p.add_run(title); r.bold = True; r.font.size = Pt(13); r.font.color.rgb = color
        p = c.add_paragraph(); r = p.add_run(f"{when}   ·   {who}"); r.font.size = Pt(9); r.font.color.rgb = GRAY
        for kw in keys:
            p = c.add_paragraph(); r = p.add_run("•  " + kw); r.font.size = Pt(11.5); p.paragraph_format.space_after = Pt(1)
        if nums:
            p = c.add_paragraph(); p.paragraph_format.space_before = Pt(3); r = p.add_run("Numbers: " if who != "LIVE" else ""); r.bold = True; r.font.size = Pt(10)
            r = p.add_run(nums); r.font.size = Pt(10); r.font.color.rgb = INK
        keep_row(t.rows[k // 2]); t.rows[k // 2].height = Cm(6.3)
    set_widths(t, [Inches(3.7), Inches(3.7)])
    d.save(f"{OUT}/Presenter_Cue_Cards.docx")


cue_cards()


# ================================================================================================
# 4) Q&A PREP SHEET
QA = [
    ("The diffusion types", [
        ("What's the difference between relocation and expansion diffusion?", "In relocation, people physically move and take the trait with them, like Korean immigrants bringing K-pop to Koreatown. In expansion, the trait spreads to more people while it stays strong where it started; K-pop got *bigger* in Korea while it spread, it didn't leave."),
        ("Isn't \"Gangnam Style\" both contagious and hierarchical?", "Yes, and that's our point. Regular people shared it friend to friend (contagious), and celebrities like Katy Perry helped it jump to millions more (hierarchical). Real diffusion is usually a mix of types."),
        ("Why is BTS singing \"Dynamite\" in English stimulus diffusion?", "The K-pop product changed to fit a new audience: same K-pop style, new language. You could also call it an example of English spreading as a global language, which is part of Topic 3.6. Both readings work."),
        ("Is KATSEYE really K-pop?", "People argue about it, and that's why it's a good stimulus example. The K-pop *idea* (training, auditions, dance) spread to the U.S. but changed: American members and English songs."),
        ("Why is Seoul the hearth?", "It's South Korea's capital and media center. The TV networks and the biggest entertainment companies (SM, YG, JYP, HYBE) are there, and about half of South Korea's people live in the Seoul metro area."),
        ("Does distance decay still apply to K-pop?", "It did at first: K-pop reached China, Taiwan, and Japan before faraway places. Online, distance matters much less. About 89% of K-pop's YouTube views came from outside Korea in 2018–19."),
        ("What's another example of relocation going the other way?", "The group Solid: three Korean American friends from L.A. County moved to Seoul in the 1990s and brought R&B and hip-hop with them."),
    ]),
    ("The internet and Topic 3.6", [
        ("What is time-space convergence? Give a non-K-pop example.", "Better technology makes faraway places feel closer because ideas travel faster. Long ago a letter across the ocean took weeks by ship; now a text arrives in a second. For K-pop: 159 days for a billion views in 2012, 101 million views in one day in 2020."),
        ("What's the difference between cultural convergence and divergence?", "Convergence means cultures become more alike (the OED adding Korean words like *daebak*). Divergence means a place pushes back against outside culture to stay different (North Korea's 2020 law; China's limits since 2016)."),
        ("Why does North Korea ban K-pop?", "Its government sees South Korean culture as a threat to its control. Its 2020 law punishes people harshly, including years in labor camps, for watching or sharing South Korean shows and music."),
        ("Why did China limit K-pop?", "In 2016, after South Korea agreed to host a U.S. missile-defense system (THAAD), China unofficially stopped many Korean concerts and shows. It was never an official law, and there has been talk of easing it."),
        ("Does K-pop spread English or Korean?", "Both. K-pop songs mix in a lot of English, and some are all English. But fans also learn Korean: Korean classes at U.S. colleges grew 38.3% from 2016 to 2021 while most languages dropped."),
        ("What is KPop Demon Hunters, and why mention it?", "It's an animated Netflix movie (2025) about a fictional K-pop group. It became Netflix's most-watched movie ever, and its song \"Golden\" hit No. 1 on the Billboard Hot 100. It shows the K-pop idea now being used in movies made outside Korea."),
    ]),
    ("Our research", [
        ("Where did your numbers come from? How do you know they're right?", "Official record keepers and real news organizations: Guinness World Records (view records), the Korea Foundation's survey reported by The Asia Business Daily (225 million fans), the Modern Language Association's census reported by Inside Higher Ed (Korean classes), Korea.net (89% of views), LAist public radio (Koreatown, Solid, KCON), and GRAMMY.com (KATSEYE). All are in our Works Cited."),
        ("How do they count 225 million fans?", "South Korea's Korea Foundation counted members of Hallyu fan clubs through 172 embassies and consulates. People who like K-pop but aren't in a club aren't counted, so the real number is probably higher."),
        ("What is Hallyu?", "It means \"Korean Wave\": the worldwide spread of Korean pop culture like music, dramas, movies, food, and language. Chinese media started using the term around 1999."),
        ("Where does the cultural landscape come in?", "You can see diffusion in the landscape: Koreatown's signs in Korean, English, and Spanish, Korean bakeries and noraebang, and Seoul's giant screens showing K-pop."),
    ]),
]


def qa_sheet():
    d = new_doc(0.8)
    d.add_heading("Q&A Prep Sheet", 0)
    para(d, f"{TITLE} · {NAMES}", 11, GRAY, after=4)
    para(d, "**How to use this:** quiz each other until you can answer in your own words without looking. Keep answers short: answer, give one example, and stop.", after=6)
    for sec, qs in QA:
        d.add_heading(sec, 1)
        for q, a in qs:
            p = d.add_paragraph(); p.paragraph_format.space_after = Pt(1); p.paragraph_format.keep_with_next = True
            r = p.add_run("Q: " + q); r.bold = True; r.font.color.rgb = INK
            p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.25); p.paragraph_format.space_after = Pt(7); rich(p, a)
    d.add_heading("If we don't know the answer", 1)
    bullets(d, [
        "Say so honestly: \"Good question. We didn't find that in our research, but based on what we learned, we'd guess...\"",
        "Connect it back to a diffusion type in the answer: say which type it sounds like and why (people moved, person to person, from the top, or the idea changed).",
        "Offer to look it up and tell the class next time.",
    ])
    d.save(f"{OUT}/QA_Prep_Sheet.docx")


qa_sheet()
print("saved to", OUT)
