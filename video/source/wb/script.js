// The voiceover script. Each scene is a list of beats: [speaker, line, fixed seconds (0 = as long as the clip), recorded clip].
// Every line is recorded: Sai reads both parts, and Allen's lines are lowered in editing (voice.js / voice.json).
// Visuals are timed to these beats. Made by make_script8.py from rerecord_script.py.
const VOICE_DATA = (typeof VOICE !== "undefined") ? VOICE : (typeof require !== "undefined" ? (() => { try { return require("./voice.json"); } catch (e) { return {}; } })() : {});
const SCRIPT = [
	{ id: 0, title: "Title", beats: [], fixed: 6 },
	{ id: 1, title: "Intro", beats: [
		["SAI", "Hey everyone! I'm Sai...", 0, "intro_hey"],
		["ALLEN", "...and I'm Allen. Welcome to our AP Human Geography lesson!", 0, "al_welcome"],
		["SAI", "Today we'll show you how K-pop went from one city, Seoul, to the whole world.", 0, "today"],
		["ALLEN", "Our topics are 3.4, types of diffusion, and 3.6, causes of diffusion today.", 0, "al_topics"],
	] },
	{ id: 2, title: "What you'll learn", beats: [
		["SAI", "By the end, you'll be able to do three things.", 0, "by_end"],
		["SAI", "Identify the four types of diffusion in K-pop's spread.", 0, "identify"],
		["ALLEN", "Explain how the internet made it spread faster and farther.", 0, "al_explain"],
		["ALLEN", "And describe how K-pop is changing cultures around the world.", 0, "al_describe"],
	] },
	{ id: 3, title: "The hook", beats: [
		["ALLEN", "K-pop is everywhere right now. It's on TikTok, on the radio, and in our playlists.", 0, "al_everywhere"],
		["SAI", "Lots of people our age listen to K-pop, even though most of the songs are in Korean.", 0, "age2"],
		["ALLEN", "In 2012, \"Gangnam Style\" by PSY became the first YouTube video to hit one billion views.", 0, "al_gangnam"],
		["SAI", "In 2020, \"Dynamite\" by BTS debuted at number one on the Billboard Hot 100.", 0, "dynamite_hot100b"],
		["ALLEN", "By 2023, there were about 225 million Korean Wave fans around the world.", 0, "al_fans"],
		["SAI", "Geographers call this kind of spread diffusion.", 0, "geographers"],
	] },
	{ id: 4, title: "The timeline", beats: [
		["SAI", "Every cultural trait starts at a hearth. K-pop's hearth is in Seoul, South Korea.", 0, "hearth"],
		["ALLEN", "In 1992, a group called Seo Taiji and Boys mixed American hip-hop with Korean pop. Lots of people say that's when modern K-pop started.", 0, "al_1992"],
		["SAI", "By 1999, Chinese newspapers were calling it the Korean Wave, or Hallyu. In 2002, BoA hit number one in Japan.", 0, "hallyu"],
		["ALLEN", "Then came the internet: \"Gangnam Style,\" then \"Dynamite.\" And in 2025, KPop Demon Hunters became Netflix's most-watched movie ever.", 0, "al_internet"],
		["SAI", "At first, K-pop spread to nearby countries. That's distance decay. Once it went online, distance mattered a lot less.", 0, "distance2"],
	] },
	{ id: 5, title: "The four types", beats: [
		["ALLEN", "There are two big kinds of diffusion.", 0, "al_two_kinds"],
		["SAI", "Relocation: people move and bring their own culture with them.", 0, "relocation_def"],
		["ALLEN", "Expansion: a trait spreads to more people and stays strong at home. There are three kinds.", 0, "al_expansion"],
		["ALLEN", "Contagious: person to person, like a virus.", 0, "al_contagious_def"],
		["SAI", "Hierarchical: from the top down, starting with stars, big companies, or big cities.", 0, "hierarchical_def"],
		["ALLEN", "And stimulus: the idea spreads, but it changes to fit a new culture.", 0, "al_stimulus_def"],
		["SAI", "Let's find each one in K-pop.", 0, "find_each"],
	] },
	{ id: 6, title: "Relocation", beats: [
		["SAI", "Type one: relocation. The key word is move.", 0, "type1"],
		["SAI", "Korean immigrants built neighborhoods like Koreatown in Los Angeles. It has Korean shops and karaoke rooms called noraebang.", 0, "koreatown2"],
		["ALLEN", "About seven million Koreans live outside Korea. Lots of them live in the U.S. And they kept sharing music from home.", 0, "al_seven_million"],
		["SAI", "It works both ways. In the 1990s, the Korean American group Solid moved from L.A. to Seoul and brought R&B and hip-hop with them.", 0, "both_ways2"],
		["ALLEN", "To spot relocation, look for people moving to a new place.", 0, "al_spot_relocation"],
	] },
	{ id: 7, title: "Contagious", beats: [
		["ALLEN", "Type two: contagious. The key word is viral.", 0, "al_type2"],
		["SAI", "One person shares it, then their friends share it, and it keeps spreading.", 0, "share_chain"],
		["ALLEN", "People sent \"Gangnam Style\" to their friends and copied the horse dance. It hit a billion views in 159 days.", 0, "al_horse_dance"],
		["SAI", "In 2023, a sped-up clip of \"Cupid\" by FIFTY FIFTY spread on TikTok. This song reached number 17 on the Billboard Hot 100, even though the group was brand new.", 0, "cupid2"],
		["ALLEN", "Fans helped too. They shared clips, translated lyrics, and taught each other the dances.", 0, "al_fans_helped"],
		["SAI", "And online, you can catch a trend from someone thousands of miles away.", 0, "online"],
	] },
	{ id: 8, title: "Hierarchical", beats: [
		["SAI", "Type three: hierarchical. Think of a pyramid.", 0, "type3"],
		["SAI", "A few big companies in Seoul, like SM, YG, JYP, and HYBE, decide where their groups launch.", 0, "companies"],
		["ALLEN", "\"Gangnam Style\" blew up in the U.S. after stars like Katy Perry tweeted about it. Then Justin Bieber's manager signed PSY.", 0, "al_katy"],
		["SAI", "Big cities come first, too. The first KCON fan convention was near Los Angeles in 2012.", 0, "kcon"],
		["ALLEN", "So \"Gangnam Style\" was both contagious and hierarchical.", 0, "al_both"],
		["SAI", "One trend can spread in more than one way.", 0, "one_trend"],
	] },
	{ id: 9, title: "Stimulus", beats: [
		["ALLEN", "Type four: stimulus. The idea spreads, but it changes.", 0, "al_type4"],
		["ALLEN", "K-pop started this way. Seo Taiji and Boys took American hip-hop and added Korean lyrics.", 0, "al_started"],
		["SAI", "Now the K-pop system is spreading too. KATSEYE is a group based in the U.S. They trained the K-pop way, but they sing in English.", 0, "katseye2"],
		["ALLEN", "BTS recorded \"Dynamite\" all in English to reach the world.", 0, "al_english"],
		["SAI", "To spot stimulus, look for an idea that changed to fit a new place.", 0, "spot_stimulus2"],
	] },
	{ id: 10, title: "Before vs. after the internet", beats: [
		["ALLEN", "Topic 3.6 explains why K-pop spread so fast.", 0, "al_topic36"],
		["SAI", "Before the internet, music spread by radio, TV, and CDs, one country at a time. Record labels decided what people got to hear.", 0, "before_internet2"],
		["ALLEN", "Now a song from Seoul plays everywhere at the same time, on YouTube and TikTok. And fans do the spreading themselves.", 0, "al_same_time"],
		["SAI", "\"Dynamite\" got over 100 million YouTube views in its first 24 hours.", 0, "dynamite_24h2"],
	] },
	{ id: 11, title: "Time-space convergence", beats: [
		["ALLEN", "That's called time-space convergence. Better technology makes ideas spread faster, so faraway places feel closer.", 0, "al_tsc"],
		["SAI", "Faster: \"Gangnam Style\" took about 159 days to reach a billion views. \"Dynamite\" got over 100 million in one day.", 0, "faster2"],
		["ALLEN", "Farther: in 2019, about 89 percent of K-pop's YouTube views came from outside South Korea.", 0, "al_farther"],
		["SAI", "So only about one in ten views came from the hearth.", 0, "one_in_ten2"],
	] },
	{ id: 12, title: "Effects on culture", beats: [
		["SAI", "When the whole world shares one playlist, three things happen.", 0, "playlist2"],
		["ALLEN", "One: cultural convergence. That's when cultures get more alike. In 2021, the Oxford English Dictionary added 26 Korean words, like K-drama.", 0, "al_convergence"],
		["SAI", "Two: language changes. K-pop spreads English, but Korean is spreading too. Korean classes at U.S. colleges grew about 38 percent from 2016 to 2021.", 0, "language2"],
		["ALLEN", "Three: cultural divergence. That's when places push back. North Korea passed a tough law in 2020 against watching South Korean shows and music. And China has quietly limited K-pop since 2016.", 0, "al_divergence"],
	] },
	{ id: 13, title: "Wrap-up", beats: [
		["ALLEN", "To sum up: K-pop used every type of diffusion, and the internet sped it all up.", 0, "al_sum_up"],
		["ALLEN", "So the culture is changing both ways. It brings people together, but it also makes some places push back.", 0, "al_culture_both"],
		["ALLEN", "Thanks for watching! I'm Allen...", 0, "al_thanks"],
		["SAI", "...I'm Sai.", 0, "signoff_sai"],
		["ALLEN", "See you next time!", 0, "al_see_you"],
	] },
	{ id: 14, title: "Photo credits", beats: [], fixed: 9 },
];

// The class version adds real footage after chapter 6. Times are seconds from the start of that segment;
// they line up with the footage (Seoul, the gate, the stream, Koreatown photos).
const REAL_SEGMENT = [
	["SAI", "Let's see this for real. This is Seoul, K-pop's hearth.", 0.3, "real_seoul"],
	["ALLEN", "Giant screens, bright signs, and lots of people. That's Seoul's cultural landscape.", 5.9, "al_real_screens"],
	["SAI", "That's an old city gate from 1398, right next to modern traffic. Old and new culture in one landscape.", 12.0, "real_gate2"],
	["ALLEN", "And this stream runs right through the city. People hang out here every day.", 19.0, "al_real_stream"],
	["SAI", "Now we're in Koreatown, Los Angeles, about six thousand miles away.", 26.8, "real_la"],
	["ALLEN", "Look at all the Korean signs in an American city.", 31.0, "al_real_signs"],
	["SAI", "This bakery sign uses three languages: Korean, English, and Spanish.", 35.6, "real_bakery"],
	["ALLEN", "That's relocation diffusion. Same culture, new place.", 40.2, "al_real_relocation"],
];

const TONES = {};  // every line is recorded now, so there are no delivery notes
// Spoken length of a line: numbers take longer to say than one word.
function spokenWords(line) {
	return line.split(/\s+/).filter((w) => /[A-Za-z0-9]/.test(w)).reduce((n, w) => n + (/\d/.test(w) ? 2.5 : 1), 0);
}
// A recorded line lasts as long as its clip; a short breath follows before the next line.
function voiceOf(b) { return b[3] ? VOICE_DATA[b[3]] : null; }
function beatSeconds(b) {
	if (b[2]) return b[2];
	const v = voiceOf(b);
	if (v) return v.dur + 0.45;
	return Math.max(1.6, spokenWords(b[1]) / 2.5) + 0.45;
}
function sceneTiming(scene) {
	if (scene.fixed) return { starts: [], duration: scene.fixed };
	let t = 0.5; // a moment before the first line
	const starts = scene.beats.map((b) => { const s = t; t += beatSeconds(b); return s; });
	return { starts, duration: t + 1.0 };
}
if (typeof module !== "undefined") module.exports = { SCRIPT, TONES, REAL_SEGMENT, VOICE_DATA, beatSeconds, sceneTiming, voiceOf, spokenWords };
