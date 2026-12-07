# (Photo version of the video.) Fill in the Quarter 2 "Final Lesson Plan" form (the teacher's template) for Sai and Allen's K-pop lesson.
# Keeps every prompt in the template and adds the answers below each one, in the template's own font.
#   python3 fill_form.py unpacked_dir
import json, os, re, sys
from xml.sax.saxutils import escape
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SP, "guide_tools"))
from media8 import media_list

# video times come from the rendered timing, so the plan always matches the video
CLASS = json.load(open(os.path.join(SP, "wb", "timing8_class.json"))); YT = json.load(open(os.path.join(SP, "wb", "timing8.json")))
def mmss(t): t = int(round(t)); return f"{t // 60}:{t % 60:02d}"
def start(i): return next(c["start"] for c in CLASS if c["id"] == i)
CLEN = CLASS[-1]["start"] + CLASS[-1]["dur"]; YLEN = YT[-1]["start"] + YT[-1]["dur"]
def T(a, b=None): return f"[{mmss(start(a))}–{mmss(start(b) if b is not None else CLEN)}]"
OPEN, CLOSE = 15, 20
def about(sec):
    """'about 7 minutes' / 'about 7½ minutes' to the nearest half minute"""
    h = round(sec / 30); return f"{h // 2}{'½' if h % 2 else ''}"

U = sys.argv[1]
DOC = f"{U}/word/document.xml"; NUM = f"{U}/word/numbering.xml"
x = open(DOC, encoding="utf-8").read()

# ---------- paragraph builders ----------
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

def p(text, after=120, before=0, keep=False, ind=None):
    extra = '<w:keepNext w:val="1"/>' if keep else ""
    i = f'<w:ind w:left="{ind[0]}" w:hanging="{ind[1]}"/>' if ind else ""
    return f'<w:p><w:pPr><w:pStyle w:val="Normal"/>{extra}<w:spacing w:before="{before}" w:after="{after}"/>{i}</w:pPr>{runs(text)}</w:p>'

def li(text, num, lvl=0, after=60, keep=False):
    extra = '<w:keepNext w:val="1"/>' if keep else ""
    return (f'<w:p><w:pPr><w:pStyle w:val="Normal"/>{extra}<w:numPr><w:ilvl w:val="{lvl}"/><w:numId w:val="{num}"/></w:numPr>'
            f'<w:spacing w:before="0" w:after="{after}"/></w:pPr>{runs(text)}</w:p>')

BUL, STEP = 2, 3  # numbering ids added below
def bullets(items, last_after=160): return "".join(li(t, BUL, after=(last_after if k == len(items) - 1 else 60)) for k, t in enumerate(items))
def hang(text): return p(text, after=100, ind=(720, 720))

def insert_after(marker, xml):
    global x
    i = x.index(marker); j = x.index("</w:p>", i) + len("</w:p>")
    x = x[:j] + xml + x[j:]

# ---------- answers ----------
NAMES = p("Sai Htoo, Allen Fayson", after=160)

TITLE_RUN = '<w:r><w:rPr><w:b w:val="0"/><w:bCs w:val="0"/></w:rPr><w:t>From Seoul to the World: How K-pop Spread Across the Globe</w:t></w:r>'

STANDARDS = (
    p("**Topic 3.4: Types of Diffusion** (Unit 3, Cultural Patterns and Processes)", after=60, keep=True)
    + bullets([
        "**Enduring Understanding IMP-3:** The interaction of people contributes to the spread of cultural practices.",
        "**Learning Objective IMP-3.A:** Define the types of diffusion.",
        "**Essential Knowledge IMP-3.A.1:** Relocation and expansion—including contagious, hierarchical, and stimulus expansion—are types of diffusion.",
    ], last_after=120)
    + p("**Topic 3.6: Contemporary Causes of Diffusion** (Unit 3, Cultural Patterns and Processes)", after=60, keep=True)
    + bullets([
        "**Enduring Understanding SPS-3:** Cultural ideas, practices, and innovations change or disappear over time.",
        "**Learning Objective SPS-3.A:** Explain how historical processes impact current cultural patterns.",
        "**Essential Knowledge SPS-3.A.3:** Cultural ideas and practices are socially constructed and change through both small-scale and large-scale processes such as urbanization and globalization. These processes come to bear on culture through media, technological change, politics, economics, and social relationships.",
        "**Essential Knowledge SPS-3.A.4:** Communication technologies, such as the internet and the time-space convergence, are reshaping and accelerating interactions among people; changing cultural practices, as in the increasing use of English and the loss of indigenous languages; and creating cultural convergence and divergence.",
    ], last_after=60)
    + p("*From the AP Human Geography Course and Exam Description (College Board), pages 63 and 65.*", after=200)
)

OBJECTIVE = p(
    "Students will be able to (1) identify the four types of diffusion (relocation, contagious, hierarchical, and stimulus) in the spread "
    "of K-pop from Seoul, South Korea, to the rest of the world; (2) explain how the internet and social media made K-pop spread faster "
    "and farther than music could before, using the idea of time-space convergence; and (3) describe how K-pop’s spread is changing "
    "cultures around the world through cultural convergence, changes in language, and cultural divergence. Students will show this by "
    "filling in guided notes that connect each type of diffusion to a real example from K-pop’s spread.", after=200)

MATERIALS = bullets([
    "**Our video, “From Seoul to the World” (class version, " + mmss(CLEN) + "):** we made it mostly out of real photos (Seoul, PSY, "
    "BTS, Koreatown in Los Angeles, KCON, fans dancing in Finland, and more) with key words and big highlighted numbers written next to "
    "them. It also has a K-pop timeline, a small map, a chart, and real video footage of Seoul. We wrote the narration in our own words, "
    "and it switches between Sai’s part and Allen’s part. Every photo is credited at the end of the video, and the Seoul footage is credited on screen.",
    "**Backup:** a shorter version of the same video (" + mmss(YLEN) + ") without the Seoul footage, in case we need to save time.",
    "**Projector and speakers** to play the video.",
    "**Guided notes handout** (one per student). Students fill in the blanks while they watch. It has four parts: where K-pop started, "
    "the four types of diffusion in K-pop, the internet, and effects on culture. We also have an answer key.",
    "**Presenter cue cards** with keywords only, so we talk in our own words during the live opening and closing instead of reading.",
    "No Kahoot or other quiz games.",
], last_after=200)

SUMMARY = "".join(p(t, after=140) for t in [
    "**Diffusion and K-pop’s hearth.** Diffusion is the spread of a cultural trait from its hearth, the place where it starts, to other "
    "places. K-pop (Korean pop music) is a good case study because its spread shows every type of diffusion. K-pop’s hearth is Seoul, "
    "South Korea’s capital, where the big entertainment companies and TV networks are. In 1992, the group Seo Taiji and Boys mixed "
    "American rap and hip-hop with Korean pop on TV, which many people see as the start of modern K-pop. At first, K-pop mostly spread "
    "to nearby countries like China, Taiwan, and Japan. This fits distance decay: a trait gets weaker the farther it gets from its "
    "hearth. By 1999, Chinese newspapers were calling the trend Hallyu, the “Korean Wave,” and in 2002 BoA became the first Korean "
    "singer to top Japan’s Oricon chart with her album *Listen to My Heart*.",

    "**Relocation diffusion.** Geographers split diffusion into two main kinds. In relocation diffusion, people move and bring their "
    "culture with them. About 7 million Koreans live outside Korea, including about 2.5 million in the United States. Korean immigrants "
    "built neighborhoods like Koreatown in Los Angeles, with Korean shops, restaurants, and karaoke rooms called noraebang, and they kept "
    "sharing music from home. Koreatown’s cultural landscape shows this, like a bakery sign written in Korean, English, and Spanish. "
    "Relocation diffusion also went the other way: in the 1990s, the Korean American group Solid moved from Los Angeles to Seoul and "
    "brought R&B and hip-hop with them.",

    "**Expansion diffusion: contagious and hierarchical.** In expansion diffusion, a trait spreads to more and more people while staying "
    "strong at its hearth. There are three kinds. Contagious diffusion spreads from person to person, like going viral. People shared "
    "PSY’s “Gangnam Style” with friends and copied the horse dance, and in 2012 it became the first YouTube video ever to reach one "
    "billion views, in about 159 days. In 2023, a sped-up clip of FIFTY FIFTY’s “Cupid” spread on TikTok, and the song reached No. 17 on "
    "the Billboard Hot 100 even though the group was brand new. Hierarchical diffusion spreads from the top down, starting with famous "
    "people, big companies, or big cities. A few large companies in Seoul (SM, YG, JYP, and HYBE) decide where their groups launch. "
    "“Gangnam Style” took off in the U.S. after stars like Katy Perry tweeted about it and Justin Bieber’s manager signed PSY, and the "
    "first KCON fan convention was held near Los Angeles in 2012. “Gangnam Style” shows that one trend can spread in more than one way.",

    "**Expansion diffusion: stimulus.** Stimulus diffusion happens when an idea spreads but changes to fit a new culture. K-pop itself "
    "started this way, when Seo Taiji and Boys remade American hip-hop with Korean lyrics. Now the K-pop system of auditions and years of "
    "training is spreading too. KATSEYE is a U.S.-based girl group from HYBE and Geffen Records that trained the K-pop way but sings in "
    "English, and BTS recorded “Dynamite” completely in English to reach listeners around the world.",

    "**Contemporary causes: the internet (Topic 3.6).** Before the internet, music traveled by radio, TV, and CDs, one country at a time, "
    "and record labels decided what people got to hear. Now a song from Seoul can play everywhere at the same moment on YouTube, TikTok, "
    "and streaming apps, and fans spread it themselves by sharing clips, translating lyrics, and teaching each other the dances. This is "
    "time-space convergence: better communication technology shrinks the time it takes ideas to travel, so faraway places feel closer. "
    "K-pop now spreads faster: “Gangnam Style” needed about 159 days to reach one billion views in 2012, but BTS’s “Dynamite” got over "
    "100 million YouTube views in its first 24 hours in 2020 and debuted at No. 1 on the Billboard Hot 100. It also spreads farther: in "
    "2019, about 89 percent of K-pop’s YouTube views came from outside South Korea, and by 2023 about 225 million Korean Wave fans were "
    "counted in 119 countries. In 2025, the animated movie *KPop Demon Hunters* became Netflix’s most-watched movie ever. Once K-pop went "
    "online, distance mattered much less.",

    "**Effects on culture.** When the whole world shares the same music, culture changes in three main ways. The first is cultural "
    "convergence, when cultures become more alike: in 2021, the *Oxford English Dictionary* added 26 Korean words, such as hallyu, "
    "K-drama, and daebak. The second is changes in language, which go both ways. K-pop spreads English, because many songs mix in English, "
    "but Korean is spreading too: enrollment in Korean classes at U.S. colleges grew about 38 percent from 2016 to 2021, while most other "
    "languages dropped. The third is cultural divergence, when places push back against outside culture. North Korea passed a law in "
    "2020 that harshly punishes people for watching or sharing South Korean shows and music, and China has unofficially limited K-pop "
    "since 2016. K-pop shows that diffusion today can bring people together while also making some places resist.",
])

def step(head, say, students, extra=None):
    s = li(head, STEP, 0, after=40, keep=True) + li("**We say/show:** " + say, STEP, 1, after=40)
    s += li("**Students:** " + students, STEP, 1, after=(40 if extra else 140))
    if extra: s += li(extra, STEP, 1, after=140)
    return s

OUTLINE = (
    p("Our lesson is a video we made, narrated in our own words, with a short live opening and closing. The whole lesson takes about "
      + about(OPEN + CLEN + CLOSE) + " minutes: a 15-second live opening, the " + mmss(CLEN) + " class version of our video, and a 20-second live close. "
      "Students fill in guided notes the whole time. Times in brackets are video times.", after=120)
    + step("**Live opening (about 15 seconds), Sai**",
           "“Hi, I’m Sai, and this is Allen. Today we’re showing you how K-pop went from one city, Seoul, to the whole world. You have "
           "guided notes on your desk, so fill in the blanks while you watch.” Then we start the video.",
           "get their guided notes and a pencil ready.")
    + step("**Video: Intro and goals** " + T(0, 3) + "",
           "we introduce ourselves and what the lesson is about: how K-pop went from one city, Seoul, to the whole world. We name the topics "
           "(3.4 Types of Diffusion and 3.6 Contemporary Causes of Diffusion) and the three goals: identify the four types of diffusion in "
           "K-pop’s spread, explain how the internet made it spread faster and farther, and describe how K-pop is changing cultures.",
           "listen and look over the four parts of the guided notes.")
    + step("**Video: The hook** " + T(3, 4) + "",
           "K-pop is everywhere right now: on TikTok, on the radio, and in our playlists. We show big numbers: “Gangnam Style” was the "
           "first YouTube video to hit one billion views (2012), “Dynamite” debuted at No. 1 on the Billboard Hot 100 (2020), and there were "
           "about 225 million Korean Wave fans around the world by 2023. Geographers call this kind of spread diffusion.",
           "connect the lesson to music they already know.")
    + step("**Video: The timeline** " + T(4, 5) + "",
           "every cultural trait starts at a hearth, and K-pop’s is Seoul. We go through a photo timeline: Seo Taiji and Boys mix American "
           "hip-hop with Korean pop (1992), Chinese newspapers call it Hallyu, the Korean Wave (1999), BoA hits No. 1 in Japan "
           "(2002), “Gangnam Style” (2012), “Dynamite” (2020), and *KPop Demon Hunters* becomes Netflix’s most-watched movie ever (2025). "
           "At first K-pop reached nearby countries, which is distance decay, but once it went online, distance mattered a lot less.",
           "fill in Part 1 (hearth, 1992, distance decay).")
    + step("**Video: The four types** " + T(5, 6) + "",
           "there are two big kinds of diffusion. Relocation: people move and bring their own culture with them. Expansion: a trait spreads "
           "to more people while staying strong at home. Expansion has three kinds: contagious (person to person, like a virus), "
           "hierarchical (from the top down, starting with stars, big companies, or big cities), and stimulus (the idea spreads but "
           "changes to fit a new culture).",
           "finish Part 1 (relocation vs. expansion).")
    + step("**Video: Relocation** " + T(6, 6.5) + "",
           "the key word is move. Korean immigrants built Koreatown in Los Angeles, with Korean shops and karaoke rooms called noraebang. "
           "About 7 million Koreans live outside Korea, about 2.5 million of them in the U.S., and they kept sharing music from home. It "
           "works both ways: in the 1990s, the Korean American group Solid moved from L.A. to Seoul and brought R&B and hip-hop with "
           "them. To spot relocation, look for people moving to a new place.",
           "fill in the relocation row in Part 2.")
    + step("**Video: Real Korea footage** " + T(6.5, 7) + "",
           "real video of Seoul, K-pop’s hearth: giant screens, bright signs, and crowds (Seoul’s cultural landscape), Heunginjimun Gate, "
           "built in 1398, right next to modern traffic, and Cheonggyecheon stream. Then real photos of Koreatown in Los Angeles, about "
           "6,000 miles away, including a bakery sign in Korean, English, and Spanish. Same culture, new place: relocation diffusion.",
           "see the hearth and the relocation example as real places.")
    + step("**Video: Contagious** " + T(7, 8) + "",
           "the key word is viral. One person shares it, then their friends share it, and it keeps spreading. People sent “Gangnam Style” "
           "to their friends and copied the horse dance, and it hit a billion views in 159 days. In 2023, a sped-up clip of FIFTY FIFTY’s “Cupid” spread on TikTok and reached No. 17 on "
           "the Hot 100, even though the group was brand new. Fans helped too: they shared clips, translated lyrics, and taught "
           "each other the dances. Online, you can catch a trend from someone thousands of miles away.",
           "fill in the contagious row.")
    + step("**Video: Hierarchical** " + T(8, 9) + "",
           "think of a pyramid. A few big companies in Seoul (SM, YG, JYP, and HYBE) decide where their groups launch. “Gangnam Style” "
           "blew up in the U.S. after stars like Katy Perry tweeted about it, and then Justin Bieber’s manager signed PSY. Big cities come "
           "first, too: the first KCON fan convention was near Los Angeles in 2012. “Gangnam Style” was both contagious and "
           "hierarchical, so one trend can spread in more than one way.",
           "fill in the hierarchical row.")
    + step("**Video: Stimulus** " + T(9, 10) + "",
           "the idea spreads, but it changes. K-pop itself started this way when Seo Taiji and Boys remade American hip-hop with Korean "
           "lyrics. Now the K-pop system is spreading too: KATSEYE, a group based in the U.S., trained the K-pop way but sings "
           "in English, and BTS recorded “Dynamite” all in English to reach the world. To spot stimulus, look for an idea that changed "
           "to fit a new place.",
           "fill in the stimulus row.")
    + step("**Video: Before vs. after the internet, and time-space convergence** " + T(10, 12) + "",
           "before the internet, music traveled by radio, TV, and CDs, one country at a time, and record labels decided what people "
           "heard. Now a song from Seoul plays everywhere at the same time on YouTube and TikTok, and fans do the spreading themselves. "
           "That’s time-space convergence: better technology makes ideas spread faster, so faraway places feel closer. Faster: “Gangnam "
           "Style” took about 159 days to reach a billion views, but “Dynamite” got over 100 million in one day. Farther: in 2019, about 89 percent of K-pop’s "
           "YouTube views came from outside South Korea, so only about one in ten came from the hearth.",
           "fill in Part 3.")
    + step("**Video: Effects on culture** " + T(12, 13) + "",
           "when the whole world shares one playlist, three things happen. Cultural convergence: in 2021, the *Oxford English Dictionary* "
           "added 26 Korean words, like hallyu, K-drama, and mukbang. Language changes: K-pop spreads English, but Korean is spreading "
           "too, and Korean classes at U.S. colleges grew about 38 percent from 2016 to 2021. Cultural divergence: North Korea passed a "
           "tough law in 2020 against watching South Korean shows and music, and China has quietly limited K-pop since 2016.",
           "fill in Part 4.")
    + step("**Conclusion: video wrap-up** " + T(13) + "",
           "to sum up, K-pop used every type of diffusion, and the internet sped it all up. So the culture is changing both ways: it "
           "brings people together, but it also makes some places push back. A recap screen shows a photo for each of the four types "
           "with its key words: relocation = people MOVE, contagious = it goes VIRAL, hierarchical = from the TOP down, stimulus = the "
           "idea CHANGES. Then the photo credits come up.",
           "use the recap screen to check their notes and fill in anything they missed.")
    + step("**Live close (about 20 seconds), Allen**",
           "we thank the class and repeat the main idea: K-pop spread through all four types of diffusion (move, viral, top down, "
           "changes), and the internet made it spread faster and farther, which is changing cultures in both directions.",
           "hand in their guided notes.",
           extra="**Checking what they learned:** afterward, we check every student’s guided notes with our answer key. This shows us "
                 "whether each student can match all four types of diffusion to their key words and real K-pop examples, and explain "
                 "how the internet sped up K-pop’s spread, which is our lesson objective.")
    + p("*Timing backup:* if we need to save time, we play the " + mmss(YLEN) + " version of our video, which skips the Real Korea footage. "
        "Everything else stays the same, and the whole lesson takes about " + mmss(OPEN + YLEN + CLOSE) + ".", after=200)
)

WORKS = [
    "*AP Human Geography Course and Exam Description.* College Board, 2020, apcentral.collegeboard.org/media/pdf/ap-human-geography-course-and-exam-description.pdf. Accessed 6 Dec. 2026.",
    "“BTS’ ‘Dynamite’ Music Video Sets 3 Guinness World Records.” *The Korea Times*, 3 Sept. 2020, www.koreatimes.co.kr/entertainment/k-pop/20200903/bts-dynamite-music-video-sets-3-guinness-world-records. Accessed 30 Nov. 2026.",
    "Cha, E. “FIFTY FIFTY Ties Record for Longest-Charting K-Pop Girl Group Song on Billboard’s Hot 100 as ‘Cupid’ Rises to New Peak.” *Soompi*, 16 May 2023, www.soompi.com/article/1587698wpp/fifty-fifty-ties-record-for-longest-charting-k-pop-girl-group-song-on-billboards-hot-100-as-cupid-rises-to-new-peak. Accessed 1 Dec. 2026.",
    "Chappell, Carmin. “Get to Know KATSEYE: The Global Girl Group Styled After K-Pop Superstars.” *GRAMMY.com*, Recording Academy, 13 Aug. 2024, www.grammy.com/news/everything-to-know-about-katseye-global-girl-group-k-pop. Accessed 30 Nov. 2026.",
    "Dong Sun-hwa. “BoA Celebrates 20th Anniversary of Debut with Album ‘BETTER.’” *The Korea Times*, 1 Dec. 2020, www.koreatimes.co.kr/entertainment/k-pop/20201201/boa-celebrates-20th-anniversary-of-debut-with-album-better. Accessed 6 Dec. 2026.",
    "“First Video to Receive One Billion Views on YouTube.” *Guinness World Records*, www.guinnessworldrecords.com/world-records/107048-first-video-to-receive-one-billion-views. Accessed 30 Nov. 2026.",
    "Jin, Dal Yong. “Ten Myths About the Korean Wave in the Global Cultural Sphere.” *International Journal of Communication*, vol. 15, 2021, pp. 4147–64, ijoc.org/index.php/ijoc/article/view/17454. Accessed 6 Dec. 2026.",
    "Jung, Joo-ri, and Jihae Lee. “Map Showing K-pop’s Popularity by Global Region Released.” *Korea.net*, Korean Culture and Information Service, 27 Aug. 2019, www.korea.net/NewsFocus/Culture/view?articleId=174587. Accessed 1 Dec. 2026.",
    "Kang, Hankil. “United States Is Home to 2.56 Million Koreans—More Than Any Other Country.” *Korea Daily*, 2 Jan. 2026, en.koreadaily.com/?p=56599. Accessed 1 Dec. 2026.",
    "Kim, Heeyun. “Over 200 Million Hallyu Fans Worldwide... 24 Times Increase in 12 Years.” *The Asia Business Daily*, 13 Mar. 2024, www.asiae.co.kr/en/article/2024031222251006310. Accessed 30 Nov. 2026.",
    "“K-pop Industry Closely Observes Hallyu Ban Developments... Park Jinyoung Hopes ‘Popular Culture Brings Nations Closer.’” *The Asia Business Daily*, 2 Nov. 2025, www.asiae.co.kr/en/article/2025110220271927638. Accessed 1 Dec. 2026.",
    "Lang, Brent. “‘KPop Demon Hunters’ Is Netflix’s Most-Watched Movie Ever.” *Variety*, 26 Aug. 2025, au.variety.com/2025/film/news/kpop-demon-hunters-netflix-most-watched-movie-history-26899/. Accessed 1 Dec. 2026.",
    "Lee, Jonggil. “‘Dynamite’ Fireworks... BTS Becomes First Korean Artist to Top Billboard Singles Chart.” *The Asia Business Daily*, 1 Sept. 2020, www.asiae.co.kr/en/article/2020090108122589503. Accessed 1 Dec. 2026.",
    "Martins, Chris. “‘Gangnam Style’ PSY Signs with Bieber’s Dream Team.” *SPIN*, 4 Sept. 2012, www.spin.com/2012/09/gangnam-style-psy-signs-with-biebers-dream-team/. Accessed 30 Nov. 2026.",
    "“North Korea’s Law on Rejecting Reactionary Ideology and Culture: A Comprehensive Backgrounder.” *Daily NK*, 12 July 2026, www.dailynk.com/english/reactionary-culture-law-explained/. Accessed 1 Dec. 2026.",
    "“Oxford English Dictionary Adds 26 Korean Words to ‘Enrich the English Language.’” *As It Happens*, CBC Radio, 6 Oct. 2021, www.cbc.ca/radio/asithappens/as-it-happens-the-wednesday-edition-1.6201947/oxford-english-dictionary-adds-26-korean-words-to-enrich-the-english-language-1.6202011. Accessed 1 Dec. 2026.",
    "Park, Minju. “How a K-Pop Festival Celebrating All Things Korean Started in SoCal.” *LAist*, Southern California Public Radio, 30 Mar. 2023, laist.com/news/arts-and-entertainment/how-a-k-pop-festival-celebrating-all-things-korean-started-in-socal. Accessed 1 Dec. 2026.",
    "---. “How 3 LA Kids Embraced R&B, Went to South Korea and Revolutionized K-Pop.” *LAist*, Southern California Public Radio, 16 Mar. 2023, laist.com/news/arts-and-entertainment/how-3-la-kids-embraced-r-b-went-to-korea-and-revolutionized-k-pop. Accessed 30 Nov. 2026.",
    "Quinn, Ryan. “Foreign Language Enrollment Sees Steepest Decline on Record.” *Inside Higher Ed*, 16 Nov. 2023, www.insidehighered.com/news/faculty/curriculum/2023/11/16/foreign-language-enrollment-sees-steepest-decline-record. Accessed 1 Dec. 2026.",
]
MEDIA = media_list()
BIB = (
    p("**Sources**", before=60, after=80, keep=True)
    + "".join(hang(t) for t in WORKS)
    + p("**Images and video used in our video**", before=200, after=80, keep=True)
    + "".join(hang(t) for t in MEDIA)
    + p("World map data: Natural Earth (public domain). The drawings, charts, and sound effects were made for this video.", before=80, after=0)
)

# ---------- put the answers in ----------
insert_after("need to submit a copy of this form)", NAMES)
x = x.replace('<w:t xml:space="preserve">Lesson Title: </w:t></w:r>', '<w:t xml:space="preserve">Lesson Title: </w:t></w:r>' + TITLE_RUN, 1)
insert_after("(You may copy and paste relevant standards here)", STANDARDS)
insert_after("(Describe what the student will understand or be able to do as a result of this lesson)", OBJECTIVE)
insert_after("NO KAHOOT", MATERIALS)
insert_after("(SUMMARIZE the background information", SUMMARY)
insert_after("Make sure you have some sort of conclusion", OUTLINE)
insert_after("(aim for at least 3 good academic sources)", BIB)
for pid in ("104DB646", "3907D15B", "30129F44", "34A5FE1A", "3A01682B", "2B664EEE", "05ACCF65", "556FE909", "1C552F73"):
    i = x.index(f'paraId="{pid}"'); a = x.index("<w:pPr>", i) + len("<w:pPr>")
    if x.startswith('<w:pStyle w:val="Normal"/>', a): a += len('<w:pStyle w:val="Normal"/>')
    x = x[:a] + '<w:keepNext w:val="1"/>' + x[a:]
# "Materials" starts page 2: with this much text it would otherwise sit alone at the bottom of page 1 in viewers that ignore keep-with-next
i = x.index('paraId="2B664EEE"'); a = x.index('<w:keepNext w:val="1"/>', i) + len('<w:keepNext w:val="1"/>')
x = x[:a] + '<w:pageBreakBefore w:val="1"/>' + x[a:]
open(DOC, "w", encoding="utf-8").write(x)

# ---------- list styles: bullets (id 2) and numbered steps with bullet sub-points (id 3) ----------
n = open(NUM, encoding="utf-8").read()
def lvl(i, fmt, text, left, hang_, font=None):
    rpr = f'<w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:hint="default"/></w:rPr>' if font else ""
    return (f'<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:lvlText w:val="{text}"/><w:lvlJc w:val="left"/>'
            f'<w:pPr><w:ind w:left="{left}" w:hanging="{hang_}"/></w:pPr>{rpr}</w:lvl>')
ABS = (
    '<w:abstractNum w:abstractNumId="2"><w:nsid w:val="5B1E0C21"/><w:multiLevelType w:val="hybridMultilevel"/>'
    + lvl(0, "bullet", "•", 360, 360) + lvl(1, "bullet", "–", 720, 360) + '</w:abstractNum>'
    + '<w:abstractNum w:abstractNumId="3"><w:nsid w:val="5B1E0C22"/><w:multiLevelType w:val="hybridMultilevel"/>'
    + lvl(0, "decimal", "%1.", 360, 360) + lvl(1, "bullet", "•", 720, 360) + '</w:abstractNum>'
)
i = n.index('<w:num w:numId="1">')
n = n[:i] + ABS + n[i:]
n = n.replace("</w:numbering>", '<w:num w:numId="2"><w:abstractNumId w:val="2"/></w:num><w:num w:numId="3"><w:abstractNumId w:val="3"/></w:num></w:numbering>')
open(NUM, "w", encoding="utf-8").write(n)
print("filled:", len(WORKS), "sources,", len(MEDIA), "media credits")
