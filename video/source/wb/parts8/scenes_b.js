// 5. The four types on one page.
SCENES[5] = (B) => {
	S.title(B(0), "2 big kinds of diffusion");
	S.d(B(1), box(45, 168, 300, 522, BLUEP), 0.6, { quiet: true });
	W(B(1) + 0.3, 195, 212, "RELOCATION", { size: 32, anchor: "middle", color: BLUEP, font: "Marker" });
	P(B(1) + 0.6, "plane", 70, 236, 230, 165, { rot: -1.2 });
	W(B(1) + 1.4, 195, 478, "people MOVE", { size: 30, anchor: "middle", bold: 0.7 }); W(B(1) + 2.0, 195, 516, "and bring their", { size: 28, anchor: "middle" }); W(B(1) + 2.4, 195, 552, "culture with them", { size: 28, anchor: "middle" });
	S.d(B(2), box(375, 168, 860, 522, INK), 0.6, { quiet: true });
	W(B(2) + 0.3, 805, 212, "EXPANSION", { size: 32, anchor: "middle", font: "Marker" });
	W(B(2) + 1.4, 805, 248, "spreads to more people and stays strong at home", { size: 26, anchor: "middle", color: GRAY });
	const cols = [[400, B(3), "contagious", "phones", "person to person,", "like a virus"], [682, B(4), "hierarchical", "company", "top down: stars,", "companies, big cities"], [964, B(5), "stimulus", "katseye", "the idea changes", "to fit a new culture"]];
	cols.forEach(([x, t, kind, key, l1, l2], i) => {
		P(t + 0.1, key, x, 276, 226, 150, { rot: [-1, 1, -1][i], tape: false });
		W(t + 0.6, x + 123, 492, kind.toUpperCase(), { size: 29, anchor: "middle", color: TYPE[kind], font: "Marker" });
		W(t + 1.1, x + 123, 530, l1, { size: 25, anchor: "middle" }); W(t + 1.5, x + 123, 562, l2, { size: 25, anchor: "middle" });
	});
	S.p(B(6) + 0.1, tag(560, 610, 490, 52, "Let's find each one in K-pop", OR, 30, INK), 0.4);
};
// 6. Relocation.
SCENES[6] = (B) => {
	S.title(B(0), "1. RELOCATION: people move");
	P(B(0) + 0.4, "airport", 50, 136, 330, 212, { rot: -1.5, caption: "Incheon Airport, near Seoul", capSize: 21 });
	P(B(1) + 0.2, "koreatown", 440, 136, 360, 232, { rot: 1, caption: "Koreatown, Los Angeles", capSize: 22 });
	P(B(1) + 3.6, "noraebang", 870, 150, 320, 205, { rot: -1, caption: "noraebang: Korean karaoke", capSize: 21 });
	stat(B(2) + 0.2, 60, 470, "~7 MILLION", "Koreans live outside Korea", { size: 50, anchor: "start", hl: BLUEP, small: 27 });
	W(B(2) + 2.6, 60, 548, "about 2.5 million of them in the U.S.", { size: 25, color: GRAY });
	// both directions between Seoul and Los Angeles
	W(B(3) + 0.2, 500, 488, "SEOUL", { size: 34, font: "Marker" }); W(B(3) + 0.2, 1200, 488, "LOS ANGELES", { size: 34, font: "Marker", anchor: "end" });
	S.d(B(3) + 0.5, arrow(620, 468, 960, 468, { color: BLUEP, w: 3.4 }), 0.5, { quiet: true }); W(B(3) + 0.8, 790, 456, "Korean immigrants", { size: 23, anchor: "middle", color: BLUEP });
	S.d(B(3) + 2.4, arrow(960, 500, 620, 500, { color: ORT, w: 3.4 }), 0.5, { quiet: true }); W(B(3) + 2.8, 790, 530, "Solid brings R&B + hip-hop (1990s)", { size: 23, anchor: "middle", color: ORT });
	W(B(3) + 1.2, 790, 570, "it works both ways", { size: 28, anchor: "middle", bold: 0.6 });
	spot(B(4) + 0.2, 330, 596, 620, 104, "relocation", "How to spot it:", "look for people MOVING to a new place");
};
// 7. Contagious.
SCENES[7] = (B) => {
	S.title(B(0), "2. CONTAGIOUS: it goes viral");
	const first = group(() => {
		P(B(1) + 0.1, "phones", 50, 136, 330, 212, { rot: -1.5, caption: "one share at a time", capSize: 22 });
		W(B(1) + 1.2, 215, 436, "1 → 2 → 4 → 8 → ...", { size: 38, anchor: "middle", font: "Marker", color: REDP });
		P(B(2) + 0.2, "psy_dance", 440, 136, 360, 232, { rot: 1, caption: "PSY and the horse dance (2012)", capSize: 21 });
		stat(B(2) + 2.8, 630, 478, "1 BILLION views", "in 159 days", { size: 44, hl: REDP, small: 28 });
		P(B(3) + 0.3, "fifty", 870, 172, 320, 205, { rot: -1, caption: "FIFTY FIFTY (2023)", capSize: 21 });
		W(B(3) + 2.2, 1040, 458, "a sped-up \"Cupid\" clip on TikTok", { size: 24, anchor: "middle" });
		stat(B(3) + 5.0, 1040, 528, "#17", "on the Billboard Hot 100", { size: 50, hl: REDP, small: 26 });
		W(B(3) + 7.6, 1040, 606, "and the group was brand new", { size: 24, anchor: "middle", color: GRAY });
	});
	clearAt(B(4) - 0.4, first);
	P(B(4) + 0.1, "dance", 50, 136, 560, 340, { rot: -1, caption: "K-pop random play dance in Helsinki, Finland (2025)", capSize: 21 });
	W(B(4) + 0.3, 690, 212, "Fans helped too:", { size: 34, bold: 0.7 });
	["shared clips", "translated lyrics", "taught each other the dances"].forEach((s2, i) => { const t = B(4) + 1.6 + i * 1.1, y = 268 + i * 52; S.check(t, 696, y - 8, 0.8, REDP); W(t + 0.2, 746, y, s2, { size: 32 }); });
	S.p(B(5) + 0.2, G(callout(680, 440, 540, 150, REDP), txt(950, 492, "Helsinki is about 4,400 miles from Seoul", { size: 27, anchor: "middle" }), txt(950, 532, "Online, a trend can come from", { size: 28, anchor: "middle", bold: 0.6 }), txt(950, 568, "thousands of miles away", { size: 28, anchor: "middle", bold: 0.6 })), 0.4);
};
// 8. Hierarchical.
SCENES[8] = (B) => {
	S.title(B(0), "3. HIERARCHICAL: from the top down");
	// the pyramid: who gets it first
	S.d(B(0) + 0.9, rpoly([[215, 150], [40, 470], [390, 470]], { stroke: VIOP, strokeWidth: 3.2, fill: A(VIOP, 0.45), fillStyle: "hachure", hachureGap: 11, fillWeight: 0.8 }), 0.9, { quiet: true });
	S.d(B(0) + 1.6, line(157, 256, 273, 256, { stroke: VIOP }), 0.3, { quiet: true }); S.d(B(0) + 1.8, line(99, 362, 331, 362, { stroke: VIOP }), 0.3, { quiet: true });
	W(B(0) + 1.9, 215, 232, "stars", { size: 22, anchor: "middle", bold: 0.5 }); W(B(0) + 2.1, 215, 318, "big companies", { size: 23, anchor: "middle", bold: 0.5 }); W(B(0) + 2.3, 215, 424, "big cities, then everyone", { size: 23, anchor: "middle", bold: 0.5 });
	S.d(B(0) + 2.4, arrow(420, 180, 420, 450, { color: VIOP, w: 3.2 }), 0.5, { quiet: true });
	P(B(1) + 0.2, "company", 470, 136, 320, 205, { rot: 1, caption: "the big companies are in Seoul", capSize: 21 });
	W(B(1) + 2.4, 640, 424, "SM • YG • JYP • HYBE", { size: 32, anchor: "middle", color: VIOP, font: "Marker" });
	W(B(1) + 4.2, 640, 460, "decide where groups launch", { size: 24, anchor: "middle" });
	P(B(2) + 0.2, "katy", 880, 172, 300, 205, { rot: -1, caption: "Katy Perry (2012)", capSize: 21, align: "xMidYMin" });
	W(B(2) + 2.6, 1040, 458, "stars tweeted about it...", { size: 24, anchor: "middle" }); W(B(2) + 5.4, 1040, 490, "then Bieber's manager signed PSY", { size: 24, anchor: "middle", bold: 0.5 });
	P(B(3) + 0.2, "kcon", 50, 500, 250, 150, { rot: -1.2, caption: "KCON in Los Angeles (2015)", capSize: 19 });
	W(B(3) + 1.0, 340, 548, "Big cities first:", { size: 28, bold: 0.6 }); W(B(3) + 2.6, 340, 586, "the 1st KCON was near", { size: 25 }); W(B(3) + 3.4, 340, 618, "Los Angeles (2012)", { size: 25, color: VIOP, bold: 0.5 });
	W(B(4) + 0.2, 930, 556, "\"Gangnam Style\" was both:", { size: 27, anchor: "middle" });
	S.p(B(4) + 1.8, typeTag(690, 574, 236, 46, 2, "contagious", 21), 0.35, { quiet: true }); S.p(B(4) + 2.8, typeTag(940, 574, 250, 46, 3, "hierarchical", 21), 0.35, { quiet: true });
	S.p(B(5) + 0.2, tag(700, 636, 480, 52, "1 trend, more than 1 way", OR, 30, INK), 0.4);
};
// 9. Stimulus.
SCENES[9] = (B) => {
	S.title(B(0), "4. STIMULUS: the idea changes");
	W(B(0) + 2.5, 62, 132, "the idea spreads, but it changes to fit", { size: 30, color: GRAY });
	P(B(1) + 0.2, "hiphop", 50, 172, 290, 190, { rot: -1.5, caption: "American hip-hop", capSize: 22 });
	S.d(B(1) + 2.8, arrow(372, 280, 420, 280, { color: ORT, w: 4, head: 14 }), 0.3, { quiet: true });
	P(B(1) + 2.9, "seo_taiji", 440, 172, 290, 190, { rot: 1, caption: "Seo Taiji", capSize: 22, align: "xMidYMin" });
	W(B(1) + 4.6, 395, 446, "Seo Taiji and Boys added Korean lyrics (1992)", { size: 25, anchor: "middle" });
	P(B(2) + 0.2, "katseye", 830, 172, 370, 232, { rot: -1, caption: "KATSEYE: based in the U.S.", capSize: 22, align: "xMidYMin" });
	W(B(2) + 3.2, 1025, 486, "trained the K-pop way", { size: 27, anchor: "middle" }); W(B(2) + 4.8, 1025, 522, "but they sing in ENGLISH", { size: 27, anchor: "middle", bold: 0.6, color: ORT });
	P(B(3) + 0.2, "bts_wh2", 50, 482, 250, 150, { rot: -1.2, caption: "BTS at the White House", capSize: 20 });
	W(B(3) + 0.9, 340, 540, "\"Dynamite\" (2020):", { size: 27, bold: 0.6 }); W(B(3) + 2.1, 340, 576, "all in English", { size: 27 }); W(B(3) + 2.8, 340, 610, "to reach the world", { size: 27 });
	spot(B(4) + 0.2, 600, 580, 640, 104, "stimulus", "How to spot it:", "an idea that CHANGED to fit a new place");
};
