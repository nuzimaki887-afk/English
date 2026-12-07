# The re-record script: Sai reads every line, Sai's own in a normal voice and Allen's in a lower one.
# No jokes and no questions. Same beats and speakers as script.js, so every scene keeps its structure;
# only the words change. Labels name the clips that get cut from the new recording ("al_" = Allen's lines).
# A label that matches an old clip means the words did not change.

SCENES = [
    (1, "Intro", [
        ("SAI", "intro_hey", "Hey everyone! I'm Sai..."),
        ("ALLEN", "al_welcome", "...and I'm Allen. Welcome to our AP Human Geography lesson!"),
        ("SAI", "today", "Today we'll show you how K-pop went from one city, Seoul, to the whole world."),
        ("ALLEN", "al_topics", "Our topics are 3.4, types of diffusion, and 3.6, causes of diffusion today."),
    ]),
    (2, "What you'll learn", [
        ("SAI", "by_end", "By the end, you'll be able to do three things."),
        ("SAI", "identify", "Identify the four types of diffusion in K-pop's spread."),
        ("ALLEN", "al_explain", "Explain how the internet made it spread faster and farther."),
        ("ALLEN", "al_describe", "And describe how K-pop is changing cultures around the world."),
    ]),
    (3, "The hook", [
        ("ALLEN", "al_everywhere", "K-pop is everywhere right now. It's on TikTok, on the radio, and in our playlists."),
        ("SAI", "age2", "Lots of people our age listen to K-pop, even though most of the songs are in Korean."),
        ("ALLEN", "al_gangnam", "In 2012, \"Gangnam Style\" by PSY became the first YouTube video to hit one billion views."),
        ("SAI", "dynamite_hot100b", "In 2020, \"Dynamite\" by BTS debuted at number one on the Billboard Hot 100."),
        ("ALLEN", "al_fans", "And by 2023, there were about 225 million Korean Wave fans around the world."),
        ("SAI", "geographers", "Geographers call this kind of spread diffusion."),
    ]),
    (4, "The timeline", [
        ("SAI", "hearth", "Every cultural trait starts at a hearth. K-pop's hearth is in Seoul, South Korea."),
        ("ALLEN", "al_1992", "In 1992, a group called Seo Taiji and Boys mixed American hip-hop with Korean pop. Lots of people say that's when modern K-pop started."),
        ("SAI", "hallyu", "By 1999, Chinese newspapers were calling it the Korean Wave, or Hallyu. In 2002, BoA hit number one in Japan."),
        ("ALLEN", "al_internet", "Then came the internet: \"Gangnam Style,\" then \"Dynamite.\" And in 2025, KPop Demon Hunters became Netflix's most-watched movie ever."),
        ("SAI", "distance2", "At first, K-pop spread to nearby countries. That's distance decay. Once it went online, distance mattered a lot less."),
    ]),
    (5, "The four types", [
        ("ALLEN", "al_two_kinds", "There are two big kinds of diffusion."),
        ("SAI", "relocation_def", "Relocation: people move and bring their culture with them."),
        ("ALLEN", "al_expansion", "Expansion: a trait spreads to more people and stays strong at home. There are three kinds."),
        ("ALLEN", "al_contagious_def", "Contagious: person to person, like a virus."),
        ("SAI", "hierarchical_def", "Hierarchical: from the top down, starting with stars, big companies, or big cities."),
        ("ALLEN", "al_stimulus_def", "And stimulus: the idea spreads, but it changes to fit a new culture."),
        ("SAI", "find_each", "Let's find each one in K-pop."),
    ]),
    (6, "Relocation", [
        ("SAI", "type1", "Type one: relocation. The key word is move."),
        ("SAI", "koreatown2", "Korean immigrants built neighborhoods like Koreatown in Los Angeles. It has Korean shops and karaoke rooms called noraebang."),
        ("ALLEN", "al_seven_million", "About seven million Koreans live outside Korea. Lots of them live in the U.S. And they kept sharing music from home."),
        ("SAI", "both_ways2", "It works both ways. In the 1990s, the Korean American group Solid moved from L.A. to Seoul and brought R&B and hip-hop with them."),
        ("ALLEN", "al_spot_relocation", "To spot relocation, look for people moving to a new place."),
    ]),
    ("R", "Real Korea footage (class version only)", [
        ("SAI", "real_seoul", "Let's see this for real. This is Seoul, K-pop's hearth."),
        ("ALLEN", "al_real_screens", "Giant screens, bright signs, and lots of people. That's Seoul's cultural landscape."),
        ("SAI", "real_gate2", "That's an old city gate from 1398, right next to modern traffic. Old and new culture in one landscape."),
        ("ALLEN", "al_real_stream", "And this stream runs right through the city. People hang out here every day."),
        ("SAI", "real_la", "Now we're in Koreatown, Los Angeles, about six thousand miles away."),
        ("ALLEN", "al_real_signs", "Look at all the Korean signs in an American city."),
        ("SAI", "real_bakery", "This bakery sign uses three languages: Korean, English, and Spanish."),
        ("ALLEN", "al_real_relocation", "That's relocation diffusion. Same culture, new place."),
    ]),
    (7, "Contagious", [
        ("ALLEN", "al_type2", "Type two: contagious. The key word is viral."),
        ("SAI", "share_chain", "One person shares it, then their friends share it, and it keeps spreading."),
        ("ALLEN", "al_horse_dance", "People sent \"Gangnam Style\" to their friends and copied the horse dance. It hit a billion views in about 159 days."),
        ("SAI", "cupid2", "In 2023, a sped-up clip of \"Cupid\" by FIFTY FIFTY spread on TikTok. The song reached number 17 on the Billboard Hot 100, even though the group was brand new."),
        ("ALLEN", "al_fans_helped", "Fans helped too. They shared clips, translated lyrics, and taught each other the dances."),
        ("SAI", "online", "And online, you can catch a trend from someone thousands of miles away."),
    ]),
    (8, "Hierarchical", [
        ("SAI", "type3", "Type three: hierarchical. Think of a pyramid."),
        ("SAI", "companies", "A few big companies in Seoul, like SM, YG, JYP, and HYBE, decide where their groups launch."),
        ("ALLEN", "al_katy", "\"Gangnam Style\" blew up in the U.S. after stars like Katy Perry tweeted about it. Then Justin Bieber's manager signed PSY."),
        ("SAI", "kcon", "Big cities come first, too. The first KCON fan convention was near Los Angeles in 2012."),
        ("ALLEN", "al_both", "So \"Gangnam Style\" was both contagious and hierarchical."),
        ("SAI", "one_trend", "One trend can spread in more than one way."),
    ]),
    (9, "Stimulus", [
        ("ALLEN", "al_type4", "Type four: stimulus. The idea spreads, but it changes."),
        ("ALLEN", "al_started", "K-pop started this way. Seo Taiji and Boys took American hip-hop and added Korean lyrics."),
        ("SAI", "katseye2", "Now the K-pop system is spreading too. KATSEYE is a group based in the U.S. They trained the K-pop way, but they sing in English."),
        ("ALLEN", "al_english", "And BTS recorded \"Dynamite\" all in English to reach the world."),
        ("SAI", "spot_stimulus2", "To spot stimulus, look for an idea that changed to fit a new place."),
    ]),
    (10, "Before vs. after the internet", [
        ("ALLEN", "al_topic36", "Topic 3.6 explains why K-pop spread so fast."),
        ("SAI", "before_internet2", "Before the internet, music spread by radio, TV, and CDs, one country at a time. Record labels decided what people got to hear."),
        ("ALLEN", "al_same_time", "Now a song from Seoul plays everywhere at the same time, on YouTube and TikTok. And fans do the spreading themselves."),
        ("SAI", "dynamite_24h2", "\"Dynamite\" got over 100 million YouTube views in its first 24 hours."),
    ]),
    (11, "Time-space convergence", [
        ("ALLEN", "al_tsc", "That's called time-space convergence. Better technology makes ideas travel faster, so faraway places feel closer."),
        ("SAI", "faster2", "Faster: \"Gangnam Style\" took about 159 days to reach a billion views. \"Dynamite\" got over 100 million in one day."),
        ("ALLEN", "al_farther", "Farther: in 2019, about 89 percent of K-pop's YouTube views came from outside South Korea."),
        ("SAI", "one_in_ten2", "So only about one in ten views came from the hearth."),
    ]),
    (12, "Effects on culture", [
        ("SAI", "playlist2", "When the whole world shares one playlist, three things happen."),
        ("ALLEN", "al_convergence", "One: cultural convergence. That's when cultures get more alike. In 2021, the Oxford English Dictionary added 26 Korean words, like K-drama."),
        ("SAI", "language2", "Two: language changes. K-pop spreads English, but Korean is spreading too. Korean classes at U.S. colleges grew about 38 percent from 2016 to 2021."),
        ("ALLEN", "al_divergence", "Three: cultural divergence. That's when places push back. North Korea passed a tough law in 2020 against watching South Korean shows and music. And China has quietly limited K-pop since 2016."),
    ]),
    (13, "Wrap-up", [
        ("ALLEN", "al_sum_up", "To sum up: K-pop used every type of diffusion, and the internet sped it all up."),
        ("ALLEN", "al_culture_both", "So culture is changing both ways. It brings people together, but it also makes some places push back."),
        ("ALLEN", "al_thanks", "Thanks for watching! I'm Allen..."),
        ("SAI", "signoff_sai", "...I'm Sai."),
        ("ALLEN", "al_see_you", "See you next time!"),
    ]),
]

# vocab words to lean on (bold in the recording script), where each one is introduced
BOLD = {
    "geographers": ["diffusion"], "hearth": ["hearth"], "hallyu": ["Korean Wave", "Hallyu"],
    "distance2": ["distance decay"], "relocation_def": ["Relocation"], "al_expansion": ["Expansion"],
    "al_contagious_def": ["Contagious"], "hierarchical_def": ["Hierarchical"], "al_stimulus_def": ["stimulus"],
    "type1": ["relocation"], "al_type2": ["contagious"], "type3": ["hierarchical"], "al_type4": ["stimulus"],
    "al_real_screens": ["cultural landscape"], "al_real_relocation": ["relocation diffusion"],
    "al_tsc": ["time-space convergence"], "al_convergence": ["cultural convergence"], "al_divergence": ["cultural divergence"],
}

SAY_IT = [("Seoul", "sole"), ("Hallyu", "HAHL-yoo"), ("BoA", "BO-ah"), ("Seo Taiji", "SUH TIE-jee"),
          ("PSY", "sigh"), ("Gangnam", "GAHNG-nahm"), ("noraebang", "NOH-reh-bahng"),
          ("KATSEYE", "cat's eye"), ("HYBE", "rhymes with vibe"), ("KCON", "K-con")]


def numbered():
    """Every line in video order as (scene id, scene title, who, number like 'S5' or 'A12', label, text)."""
    out, n = [], {"SAI": 0, "ALLEN": 0}
    for sid, title, beats in SCENES:
        for who, label, text in beats:
            n[who] += 1
            out.append((sid, title, who, ("S" if who == "SAI" else "A") + str(n[who]), label, text))
    return out


if __name__ == "__main__":
    rows = numbered()
    assert len({r[4] for r in rows}) == len(rows), "labels must be unique"
    assert not any("?" in r[5] for r in rows), "no questions"
    for b, words in BOLD.items():
        t = next(r[5] for r in rows if r[4] == b)
        assert all(w in t for w in words), b
    print(sum(r[2] == "SAI" for r in rows), "Sai lines,", sum(r[2] == "ALLEN" for r in rows), "Allen lines")
