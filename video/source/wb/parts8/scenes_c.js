// 10. Before and after the internet.
SCENES[10] = (B) => {
	S.title(B(0), "Why it spread so fast (Topic 3.6)");
	S.d(B(0) + 1.0, line(640, 150, 640, 540, { strokeWidth: 2.4, strokeLineDash: [10, 10] }), 0.5, { quiet: true });
	W(B(0) + 1.6, 330, 176, "BEFORE the internet", { size: 32, anchor: "middle", font: "Marker", color: GRAY });
	W(B(0) + 2.7, 905, 176, "WITH the internet", { size: 32, anchor: "middle", font: "Marker", color: ORT });
	[["radio", "radio", 0.9], ["tv", "TV", 1.8], ["cds", "CDs", 2.5]].forEach(([key, cap2, dt], i) => P(B(1) + dt, key, 44 + i * 196, 200, 166, 118, { rot: [-1.5, 1, -1][i], caption: cap2, capSize: 22, tape: false }));
	W(B(1) + 3.4, 330, 426, "one country at a time", { size: 30, anchor: "middle", bold: 0.6 });
	W(B(1) + 5.0, 330, 468, "record labels decided", { size: 27, anchor: "middle" }); W(B(1) + 5.8, 330, 502, "what people got to hear", { size: 27, anchor: "middle" });
	P(B(2) + 0.3, "tiktok", 668, 200, 250, 168, { rot: -1, caption: "YouTube and TikTok", capSize: 21 });
	P(B(2) + 5.0, "family_phone", 952, 200, 250, 168, { rot: 1, caption: "fans share it", capSize: 21 });
	W(B(2) + 1.7, 940, 452, "everywhere at the same time", { size: 30, anchor: "middle", bold: 0.6 });
	W(B(2) + 5.4, 940, 494, "fans do the spreading themselves", { size: 27, anchor: "middle" });
	S.p(B(3) + 0.1, callout(300, 566, 680, 122, ORT), 0.4);
	stat(B(3) + 0.4, 640, 622, "101.1 MILLION views", null, { size: 46 });
	W(B(3) + 1.6, 640, 664, "in 24 hours: \"Dynamite\" on YouTube (2020)", { size: 27, anchor: "middle" });
};
// 11. Time-space convergence.
SCENES[11] = (B) => {
	S.title(B(0), "TIME-SPACE CONVERGENCE");
	P(B(0) + 0.5, "earth_night", 50, 134, 400, 232, { rot: -1, caption: "Earth from space (NASA)", capSize: 21 });
	W(B(0) + 2.9, 520, 196, "better technology", { size: 34 });
	W(B(0) + 3.9, 520, 246, "= ideas travel FASTER", { size: 34, bold: 0.7 });
	W(B(0) + 5.5, 520, 296, "= faraway places feel CLOSER", { size: 34, bold: 0.7, color: ORT });
	W(B(1) + 0.1, 60, 466, "FASTER", { size: 40, font: "Marker", color: ORT });
	P(B(1) + 0.9, "psy_stage", 60, 484, 120, 76, { rot: -1.5, tape: false }); W(B(1) + 1.6, 220, 520, "159 days", { size: 36, font: "Marker" }); W(B(1) + 2.6, 220, 552, "to 1 billion views (2012)", { size: 24 });
	P(B(1) + 3.8, "bts_stage", 60, 592, 120, 76, { rot: 1.5, tape: false }); W(B(1) + 4.4, 220, 628, "1 day", { size: 36, font: "Marker", color: ORT }); W(B(1) + 5.2, 220, 660, "to 100+ million views (2020)", { size: 24 });
	W(B(2) + 0.1, 660, 466, "FARTHER", { size: 40, font: "Marker", color: ORT });
	S.d(B(2) + 2.9, donut(752, 580, 84, 0.89, OR), 0.8, { quiet: true });
	W(B(2) + 3.6, 752, 594, "89%", { size: 40, anchor: "middle", font: "Marker" });
	W(B(2) + 4.4, 866, 546, "of K-pop's YouTube views", { size: 27 }); W(B(2) + 6.6, 866, 582, "came from OUTSIDE", { size: 27, bold: 0.6 }); W(B(2) + 7.2, 866, 618, "South Korea (2019)", { size: 27, bold: 0.6 });
	for (let k = 0; k < 10; k++) S.p(B(3) + 0.2 + k * 0.05, circ(880 + k * 30, 652, 22, { fill: k === 0 ? OR : "#CFC9BC", fillStyle: "solid", stroke: INK, strokeWidth: 1.6 }), 0.25, { quiet: true });
	W(B(3) + 0.9, 866, 694, "about 1 in 10 from the hearth", { size: 24, color: ORT, bold: 0.5 });
};
// 12. Three effects on culture.
SCENES[12] = (B) => {
	S.title(B(0), "One playlist, 3 effects");
	const panel = (x, t, c, head, sub, key, cap2, align) => {
		S.d(t, box(x, 168, 370, 522, c, WHITE), 0.6, { quiet: true });
		W(t + 0.3, x + 185, 212, head, { size: 30, anchor: "middle", color: c, font: "Marker" });
		W(t + 1.3, x + 185, 246, sub, { size: 24, anchor: "middle", color: GRAY });
		P(t + 2.0, key, x + 25, 264, 300, 190, { rot: 0, caption: cap2, capSize: 20, tape: false, align: align || "xMidYMid" });
	};
	panel(40, B(1), BLUEP, "1. CONVERGENCE", "cultures get more alike", "oed", "Oxford English Dictionary");
	stat(B(1) + 5.3, 225, 568, "+26", "Korean words added (2021)", { size: 50, hl: BLUEP, small: 25 });
	W(B(1) + 7.9, 225, 650, "hallyu • K-drama • mukbang", { size: 24, anchor: "middle", color: BLUEP, bold: 0.4 });
	panel(455, B(2), GREENP, "2. LANGUAGE", "English AND Korean spread", "hangul_class", "a Korean class in London", "xMidYMin");
	stat(B(2) + 5.4, 640, 568, "+38%", "Korean classes at", { size: 50, hl: GREENP, small: 25 });
	W(B(2) + 7.0, 640, 638, "U.S. colleges (2016-2021)", { size: 25, anchor: "middle" });
	panel(870, B(3), REDP, "3. DIVERGENCE", "places push back", "pyongyang", "Pyongyang, North Korea");
	W(B(3) + 5.2, 1055, 556, "North Korea: a tough law", { size: 25, anchor: "middle", bold: 0.5 }); W(B(3) + 6.2, 1055, 588, "against South Korean media (2020)", { size: 22, anchor: "middle" });
	W(B(3) + 10.4, 1055, 636, "China: quiet limits", { size: 25, anchor: "middle", bold: 0.5 }); W(B(3) + 11.3, 1055, 668, "on K-pop since 2016", { size: 22, anchor: "middle" });
};
// 13. Wrap-up, with both hosts back on the page.
const KINDS = ["relocation", "contagious", "hierarchical", "stimulus"];
SCENES[13] = (B) => {
	S.title(B(0), "Wrap-up: all 4 types");
	const KEY = { relocation: ["koreatown", "people MOVE"], contagious: ["psy_dance", "it goes VIRAL"], hierarchical: ["katy", "from the TOP down"], stimulus: ["katseye", "the idea CHANGES"] };
	KINDS.forEach((k, i) => {
		const x = 50 + i * 272, t = B(0) + 0.5 + i * 0.5;
		P(t, KEY[k][0], x, 168, 226, 132, { rot: [-1.2, 1, -1, 1.2][i], tape: false, quiet: i > 0, align: k === "stimulus" || k === "hierarchical" ? "xMidYMin" : "xMidYMid" });
		S.p(t + 0.3, typeTag(x + 4, 326, 240, 42, i + 1, k, 20), 0.3, { quiet: true });
		W(t + 0.5, x + 124, 400, KEY[k][1], { size: 25, anchor: "middle" });
	});
	W(B(0) + 3.9, 640, 462, "...and the internet sped them all up", { size: 32, anchor: "middle", bold: 0.6, color: ORT });
	S.p(B(1) + 2.3, tag(330, 492, 300, 46, "brings people together", BLUEP, 24), 0.35); S.p(B(1) + 4.3, tag(650, 492, 300, 46, "some places push back", REDP, 24), 0.35);
	const sa = SAI(140, 706, 0.6, { pose: "pockets", look: 0.4 }); S.enter(B(2) - 0.6, sa, "fade", { dur: 0.5 });
	const al = ALLEN(1140, 706, 0.6, { pose: "rest", look: -0.4 }); S.enter(B(2) - 0.6, al, "fade", { dur: 0.5 });
	act(al, B(2) + 0.1, { pose: "wave", mood: "beam" }); act(al, B(3), { pose: "rest", look: -0.6, mood: "happy" }); act(al, B(4), { pose: "wave", mood: "beam" });
	act(sa, B(3), { pose: "wave", mood: "happy" }); act(sa, B(4) + 0.6, { pose: "pockets", mood: "proud", look: 0.5 });
	S.big(B(2) + 0.2, 640, 610, "Thanks for watching!", { size: 56 });
	W(B(4) + 0.1, 640, 672, "See you next time!", { size: 36, anchor: "middle", font: "Marker", color: ORT });
};
// 14. Photo credits, in two columns.
SCENES[14] = () => {
	S.w(0.3, 640, 70, "Photo credits", { size: 42, anchor: "middle", font: "Marker", quiet: true });
	S.w(0.7, 640, 104, "All photos are free to reuse (public domain or Creative Commons), via Wikimedia Commons. Thank you!", { size: 20, anchor: "middle", color: GRAY, quiet: true });
	const list = Object.values(PHOTOS).filter((p) => p.used !== false).map((p) => `${p.label}: ${p.author} (${p.license})`);
	list.push("World map: Natural Earth (public domain)");
	const half = Math.ceil(list.length / 2), pitch = Math.min(30, 500 / half);
	list.forEach((s2, i) => { const col = i < half ? 0 : 1, row = col ? i - half : i; S.f(1.0 + i * 0.04, txt(52 + col * 600, 146 + row * pitch, s2, { size: 15.5 }), 0.4, { quiet: true }); });
	S.w(1.6, 640, 694, "Made by Sai & Allen for AP Human Geography", { size: 26, anchor: "middle", color: ORT, bold: 0.6, quiet: true });
};
