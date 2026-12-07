// The voiceover script. Each scene is a list of beats: [speaker, line, fixed seconds, recorded clip].
// Sai's lines are timed to Sai's real recording (voice.js / voice.json). Allen's lines get a slot sized for
// a relaxed pace until Allen's recording comes in. Visuals are timed to these beats.
const VOICE_DATA = (typeof VOICE !== "undefined") ? VOICE : (typeof require !== "undefined" ? (() => { try { return require("./voice.json"); } catch (e) { return {}; } })() : {});
const SCRIPT = [
	{ id: 0, title: "Intro", beats: [], fixed: 9 },
	{ id: 1, title: "Intro", beats: [
		["SAI", "Hey everyone! I'm Sai...", 0, "intro_hey"],
		["ALLEN", "...and I'm Allen. Welcome to our AP Human Geography lesson!", 4.45],
		["SAI", "Today's question: how did K-pop go from one city, Seoul, to the whole world?", 0, "question"],
		["ALLEN", "Our topics are 3.4, types of diffusion, and 3.6, causes of diffusion today.", 7.25],
	] },
	{ id: 2, title: "What you'll learn", beats: [
		["SAI", "By the end, you'll be able to do three things.", 0, "by_end"],
		["SAI", "Identify the four types of diffusion in K-pop's spread.", 0, "identify"],
		["ALLEN", "Explain how the internet made it spread faster and farther.", 4.45],
		["ALLEN", "And describe how K-pop is changing cultures around the world.", 4.45],
	] },
	{ id: 3, title: "The hook", beats: [
		["ALLEN", "K-pop is everywhere right now. It's on TikTok, on the radio, and in our playlists.", 6.05],
		["SAI", "Lots of people our age listen to K-pop. But how did songs in Korean go global?", 0, "age"],
		["ALLEN", "In 2012, \"Gangnam Style\" by PSY became the first YouTube video to hit one billion views.", 7.45],
		["SAI", "In 2020, BTS's \"Dynamite\" debuted at number one on the Billboard Hot 100.", 0, "dynamite_hot100"],
		["ALLEN", "And by 2023, there were about 225 million Korean Wave fans around the world.", 7.85],
		["SAI", "Geographers call this kind of spread diffusion.", 0, "geographers"],
	] },
	{ id: 4, title: "The timeline", beats: [
		["SAI", "Every cultural trait starts at a hearth. K-pop's hearth is in Seoul, South Korea.", 0, "hearth"],
		["ALLEN", "In 1992, a group called Seo Taiji and Boys mixed American hip-hop with Korean pop. Lots of people say that's when modern K-pop started.", 11.05],
		["SAI", "By 1999, Chinese newspapers were calling it the Korean Wave, or Hallyu. In 2002, BoA hit number one in Japan.", 0, "hallyu"],
		["ALLEN", "Then came the internet: \"Gangnam Style,\" then \"Dynamite.\" And in 2025, KPop Demon Hunters became Netflix's most-watched movie ever.", 11.05],
		["SAI", "At first, K-pop reached nearby countries. That's distance decay. Once it went online, distance stopped mattering.", 0, "distance"],
	] },
	{ id: 5, title: "The four types", beats: [
		["ALLEN", "There are two big kinds of diffusion.", 3.25],
		["SAI", "Relocation: people move and bring their culture with them.", 0, "relocation_def"],
		["ALLEN", "Expansion: a trait spreads to more people and stays strong at home. There are three kinds.", 6.85],
		["ALLEN", "Contagious: person to person, like a virus.", 3.25],
		["SAI", "Hierarchical: from the top down, starting with stars, big companies, or big cities.", 0, "hierarchical_def"],
		["ALLEN", "And stimulus: the idea spreads, but it changes to fit a new culture.", 5.65],
		["SAI", "Let's find each one in K-pop.", 0, "find_each"],
	] },
	{ id: 6, title: "Relocation", beats: [
		["SAI", "Type one: relocation. The key word is move.", 0, "type1"],
		["SAI", "Korean immigrants built neighborhoods like Koreatown in Los Angeles, with Korean shops and karaoke rooms called noraebang.", 0, "koreatown"],
		["ALLEN", "About seven million Koreans live outside Korea. Lots of them live in the U.S. And they kept sharing music from home.", 8.65],
		["SAI", "It works both ways: in the 1990s, the Korean American group Solid moved from L.A. to Seoul and brought R&B and hip-hop with them.", 0, "both_ways"],
		["ALLEN", "To spot relocation, ask: did people move?", 3.65],
	] },
	{ id: 7, title: "Contagious", beats: [
		["ALLEN", "Type two: contagious. Think going viral.", 2.85],
		["SAI", "The internet kind of viral. Not the sick kind.", 0, "viral"],
		["ALLEN", "People sent \"Gangnam Style\" to their friends and copied the horse dance. It hit a billion views in about 159 days.", 9.05],
		["SAI", "In 2023, a sped-up clip of FIFTY FIFTY's \"Cupid\" spread on TikTok and reached number 17 on the Hot 100, even though the group was brand new.", 0, "cupid"],
		["ALLEN", "Fans helped too. They shared clips, translated lyrics, and taught each other the dances.", 6.45],
		["SAI", "And online, you can catch a trend from someone thousands of miles away.", 0, "online"],
	] },
	{ id: 8, title: "Hierarchical", beats: [
		["SAI", "Type three: hierarchical. Think of a pyramid.", 0, "type3"],
		["SAI", "A few big companies in Seoul, like SM, YG, JYP, and HYBE, decide where their groups launch.", 0, "companies"],
		["ALLEN", "\"Gangnam Style\" blew up in the U.S. after stars like Katy Perry tweeted about it. Then Justin Bieber's manager signed PSY.", 9.25],
		["SAI", "Big cities come first, too. The first KCON fan convention was near Los Angeles in 2012.", 0, "kcon"],
		["ALLEN", "Wait, so \"Gangnam Style\" was contagious and hierarchical?", 3.65],
		["SAI", "Yep. One trend can spread in more than one way.", 0, "yep"],
	] },
	{ id: 9, title: "Stimulus", beats: [
		["ALLEN", "Type four: stimulus. The idea spreads, but it changes.", 4.05],
		["ALLEN", "K-pop started this way. Seo Taiji and Boys took American hip-hop and added Korean lyrics.", 7.85],
		["SAI", "Now the K-pop system is spreading: KATSEYE, a U.S.-based group from HYBE and Geffen Records, trained the K-pop way but sings in English.", 0, "katseye"],
		["ALLEN", "And BTS recorded \"Dynamite\" all in English to reach the world.", 4.85],
		["SAI", "To spot stimulus, ask: did the idea change to fit the new place?", 0, "spot_stimulus"],
	] },
	{ id: 10, title: "Before vs. after the internet", beats: [
		["ALLEN", "Topic 3.6 explains why K-pop spread so fast.", 4.25],
		["SAI", "Before the internet, music traveled by radio, TV, and CDs, one country at a time, and record labels decided what you got to hear.", 0, "before_internet"],
		["ALLEN", "Now a song from Seoul plays everywhere at the same time, on YouTube and TikTok. And fans do the spreading themselves.", 8.85],
		["SAI", "\"Dynamite\" got 100 million YouTube views in its first 24 hours.", 0, "dynamite_24h"],
	] },
	{ id: 11, title: "Time-space convergence", beats: [
		["ALLEN", "That's called time-space convergence. Better technology makes ideas travel faster, so faraway places feel closer.", 7.65],
		["SAI", "Faster: \"Gangnam Style\" took 159 days to reach a billion views. \"Dynamite\" got 100 million in one day.", 0, "faster"],
		["ALLEN", "Farther: in 2019, about 89 percent of K-pop's YouTube views came from outside South Korea.", 7.65],
		["SAI", "Only about one in ten came from the hearth!", 0, "one_in_ten"],
	] },
	{ id: 12, title: "Effects on culture", beats: [
		["SAI", "So what happens when the whole world shares one playlist? Three things.", 0, "playlist"],
		["ALLEN", "One: cultural convergence. That's when cultures get more alike. In 2021, the Oxford English Dictionary added 26 Korean words, like K-drama.", 10.85],
		["SAI", "Two: language changes. K-pop spreads English, but Korean is spreading too: Korean classes at U.S. colleges grew about 38 percent from 2016 to 2021.", 0, "language"],
		["ALLEN", "Three: cultural divergence. That's when places push back. North Korea passed a tough law in 2020 against watching South Korean shows and music. And China has quietly limited K-pop since 2016.", 14.85],
	] },
	{ id: 13, title: "Wrap-up", beats: [
		["ALLEN", "To sum up: K-pop used every type of diffusion, and the internet sped it all up.", 6.85],
		["ALLEN", "So culture is changing both ways. It brings people together, but it also makes some places push back.", 6.85],
		["ALLEN", "Thanks for watching! I'm Allen...", 2.45],
		["SAI", "...I'm Sai.", 0, "signoff_sai"],
		["ALLEN", "See you next time!", 2.05],
	] },
	{ id: 14, title: "Photo credits", beats: [], fixed: 7 },
];

// The class version adds real footage after chapter 6. Times are seconds from the start of that segment;
// they line up with the footage (Seoul, the gate, the stream, Koreatown photos).
const REAL_SEGMENT = [
	["SAI", "Let's see this for real. This is Seoul, K-pop's hearth.", 0.3, "real_seoul"],
	["ALLEN", "Giant screens, bright signs, and lots of people. That's Seoul's cultural landscape.", 5.9],
	["SAI", "That's Heunginjimun Gate, built in 1398, right next to modern traffic. Old and new culture in one landscape.", 12.0, "real_gate"],
	["ALLEN", "And this stream runs right through the city. People hang out here every day.", 19.0],
	["SAI", "Now we're in Koreatown, Los Angeles, about six thousand miles away.", 26.8, "real_la"],
	["ALLEN", "Look at all the Korean signs in an American city.", 31.0],
	["SAI", "This bakery sign uses three languages: Korean, English, and Spanish.", 35.6, "real_bakery"],
	["ALLEN", "That's relocation diffusion. Same culture, new place.", 40.2],
];

// How to say some lines (shown in the voiceover scripts). Keys: scene id, then beat index.
const TONES = {
	1: { 0: "big energy, wave", 1: "friendly", 2: "curious" },
	2: { 3: "confident" },
	3: { 0: "excited", 1: "like it's a mystery", 2: "impressed", 5: "teacher voice" },
	4: { 3: "build up the excitement", 4: "slow down on distance decay" },
	5: { 6: "excited" },
	6: { 4: "clear and slow" },
	7: { 1: "joking", 4: "upbeat" },
	8: { 4: "confused", 5: "like it's obvious" },
	9: { 2: "say KATSEYE like \"cat's eye\"" },
	10: { 3: "wow voice" },
	11: { 3: "shocked" },
	12: { 3: "serious" },
	13: { 2: "wave", 3: "wave", 4: "big smile" },
};
// Spoken length of a line: numbers take longer to say than one word.
function spokenWords(line) {
	return line.split(/\s+/).filter((w) => /[A-Za-z0-9]/.test(w)).reduce((n, w) => n + (/\d/.test(w) ? 2.5 : 1), 0);
}
// A recorded line lasts as long as its clip; an unrecorded one gets a slot at a relaxed presenting pace.
// Either way a short breath follows before the next line.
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
