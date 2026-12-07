// ---------------- scenes ----------------
// Photo-first: every scene is a page of real pictures with a few key words. The hosts stand on the page only
// in the intro and the wrap-up; the rest of the time a small corner badge shows who is talking.
const SCENES = {};
// 0. Title card over Seoul at dusk.
SCENES[0] = () => {
	S.f(0, fullPhoto("seoul_wide", { dim: 0.12, kb: { zoom: 0.14, dx: 0, dy: 0 } }), 0.01, { quiet: true });
	const sh = { anchor: "middle", outline: "rgba(0,0,0,0.5)", ow: 7, quiet: true };
	S.w(0.8, 640, 318, "FROM SEOUL TO THE WORLD", { ...sh, font: "Marker", size: 80, color: "#FFFFFF" }); sfx(0.8, "swish");
	S.w(1.9, 640, 388, "How K-pop spread across the globe", { ...sh, size: 42, color: "#FFFFFF", ow: 5 });
	S.w(3.0, 640, 642, "Sai & Allen  •  AP Human Geography  •  Topics 3.4 and 3.6", { ...sh, size: 28, color: "#FFE3C2", ow: 4 });
};
// 1. Intro: both hosts stand on the page.
SCENES[1] = (B) => {
	S.title(B(0) + 0.1, "From Seoul to the World");
	W(B(0) + 1.0, 62, 130, "How K-pop spread across the globe", { size: 30, color: GRAY });
	const sai = SAI(118, 700, 0.92, { pose: "pockets", look: 0.3 }); S.enter(0.15, sai, "fade", { dur: 0.5 });
	act(sai, B(0) + 0.1, { pose: "wave", mood: "happy" }); act(sai, B(1) + 0.3, { pose: "pockets", look: 0.6, mood: "cool" });
	S.f(B(0) + 0.7, nameTag(64, 284, "SAI"), 0.35, { quiet: true });
	const al = ALLEN(1176, 700, 0.92, { pose: "rest", look: -0.3 }); S.enter(0.15, al, "fade", { dur: 0.5 });
	act(al, B(1) + 0.1, { pose: "wave", mood: "beam" }); act(al, B(1) + 2.6, { pose: "rest", look: -0.5, mood: "happy" });
	S.f(B(1) + 0.3, nameTag(1112, 284, "ALLEN"), 0.35, { quiet: true });
	P(B(2) + 0.3, "seoul_city", 290, 186, 320, 212, { rot: -1.5, caption: "one city: Seoul" });
	S.d(B(2) + 2.3, arrow(636, 304, 664, 304, { color: ORT, w: 4, head: 14 }), 0.3, { quiet: true });
	P(B(2) + 2.5, "earth_night", 670, 186, 320, 212, { rot: 1.5, caption: "...to the whole world" });
	act(sai, B(2) + 0.3, { pose: "present", look: 0.6, mood: "happy" }); act(sai, B(3), { pose: "pockets", mood: "cool" });
	act(al, B(3) + 0.1, { pose: "presentL", look: -0.6, mood: "beam" }); act(al, B(3) + 4.6, { pose: "rest", mood: "happy" });
	S.p(B(3) + 0.7, tag(305, 500, 310, 56, "3.4  Types of diffusion", INK, 28));
	S.p(B(3) + 2.9, tag(685, 500, 310, 56, "3.6  Causes of diffusion today", ORT, 24));
};
// 2. What you'll learn: three goals, each with a photo.
SCENES[2] = (B) => {
	S.title(B(0), "By the end, you can...");
	const cols = [["IDENTIFY", "the 4 types of diffusion", "", "relocation • contagious\nhierarchical • stimulus", "bts_jump", "xMidYMid"],
		["EXPLAIN", "why the internet made it", "spread faster and farther", "", "phone_glow", "xMidYMid"],
		["DESCRIBE", "how K-pop is changing", "cultures around the world", "", "hangul_class", "xMidYMin"]];
	cols.forEach(([verb, l1, l2, sub, key, align], i) => {
		const x = 50 + i * 405, t = B(i + 1), t0 = B(0) + 0.9 + i * 0.35;
		// the three verbs show up first, then each one gets its photo and its check
		S.d(t0, rect(x + 4, 478, 46, 46, { strokeWidth: 2.6, fill: WHITE, fillStyle: "solid" }), 0.35, { quiet: true });
		W(t0 + 0.15, x + 66, 516, verb, { size: 42, font: "Marker" });
		P(t + 0.2, key, x, 176, 350, 252, { rot: [-1.2, 1, -1][i], align });
		W(t + 0.7, x + 6, 572, l1, { size: 31, bold: 0.6 });
		if (l2) W(t + 1.3, x + 6, 612, l2, { size: 31, bold: 0.6 });
		if (sub) W(t + 1.5, x + 6, 614, sub, { size: 25, color: GRAY });
		S.check(t + 2.0, x + 10, 502, 1.1);
	});
};
// 3. The hook: K-pop is everywhere, and three numbers that prove it.
SCENES[3] = (B) => {
	S.title(B(0) + 0.1, "K-pop is everywhere");
	const first = group(() => {
		P(B(0) + 0.3, "dance", 50, 132, 500, 300, { rot: -1.2, caption: "K-pop fans dancing in Helsinki, Finland" });
		[["tiktok", "TikTok", 2.0], ["radio", "the radio", 2.9], ["phone_hand", "our playlists", 3.7]].forEach(([key, cap2, dt], i) => P(B(0) + dt, key, 596 + i * 208, 186, 180, 122, { rot: [1.5, -1, 1][i], caption: cap2, capSize: 22 }));
		P(B(1) + 0.3, "hangul_sign", 680, 392, 400, 222, { rot: 1, caption: "Korean is written in Hangul" });
		W(B(1) + 2.6, 60, 560, "Most of the songs are in Korean...", { size: 32 });
		W(B(1) + 3.6, 60, 604, "and people still listen all over the world.", { size: 32, bold: 0.6 });
	});
	clearAt(B(2) - 0.4, first);
	const cols = [[60, B(2), "psy_stage", "PSY, \"Gangnam Style\" (2012)", "1 BILLION", "views: the first YouTube\nvideo ever to get there"], [475, B(3), "bts_stage", "BTS", "#1", "\"Dynamite\" debuted on the\nBillboard Hot 100 (2020)"], [890, B(4), "crowd", "a K-pop crowd in Seoul", "225 MILLION", "Korean Wave fans\naround the world (2023)"]];
	cols.forEach(([x, t, key, cap2, big, small], i) => { P(t + 0.1, key, x, 176, 310, 190, { rot: [-1.2, 1, -1][i], caption: cap2, capSize: 21 }); stat(t + 1.2, x + 165, 478, big, small, { size: 50, small: 25 }); });
	S.p(B(5) + 0.3, G(callout(250, 590, 780, 104, ORT), txt(640, 636, "DIFFUSION", { size: 46, anchor: "middle", font: "Marker", color: ORT }), txt(640, 676, "how a cultural trait spreads from place to place", { size: 28, anchor: "middle" })), 0.4);
};
// 4. The hearth, then the timeline.
SCENES[4] = (B) => {
	S.title(B(0) + 0.1, "Where it started: the hearth");
	const first = group(() => {
		P(B(0) + 0.3, "seoul_neon", 50, 132, 560, 330, { rot: -1, caption: "Seoul, South Korea" });
		stat(B(0) + 1.0, 690, 222, "HEARTH", null, { size: 62, anchor: "start" });
		W(B(0) + 1.7, 690, 270, "the place where a", { size: 32 }); W(B(0) + 2.1, 690, 310, "cultural trait begins", { size: 32 });
		S.f(B(0) + 2.4, miniMap(690, 340, 520, [["seoul", "Seoul", -18, -16]]), 0.5, { quiet: true });
	});
	clearAt(B(1) - 0.4, first);
	const cards = [[B(1), "seo_taiji", "Seo Taiji", "1992", "Seo Taiji and Boys:\nhip-hop + Korean pop"], [B(2), "newspaper", "a newsstand in Beijing", "1999", "named the\n\"Korean Wave\""], [B(2) + 4.1, "boa", "BoA", "2002", "#1 in Japan"],
		[B(3) + 1.3, "psy_dance", "PSY", "2012", "\"Gangnam Style\""], [B(3) + 2.7, "bts_wh", "BTS", "2020", "\"Dynamite\""], [B(3) + 4.3, "netflix", "the movie's directors", "2025", "KPop Demon Hunters:\nNetflix's most-watched"]];
	S.d(B(1) - 0.1, line(50, 372, 1230, 372, { strokeWidth: 3 }), 0.6, { quiet: true });
	cards.forEach(([t, key, cap2, yr, note], i) => {
		const x = 46 + i * 200, cx = x + 96;
		P(t + 0.1, key, x, 168, 172, 120, { rot: [-1.5, 1, -1, 1.5, -1, 1][i], caption: cap2, capSize: 19, tape: false, align: "xMidYMin" });
		S.p(t + 0.4, circ(cx, 372, 22, { fill: i < 3 ? INK : OR, fillStyle: "solid", stroke: INK }), 0.3, { quiet: true });
		W(t + 0.6, cx, 416, yr, { size: 32, anchor: "middle", font: "Marker" }); W(t + 1.0, cx, 448, note, { size: 21, anchor: "middle" });
	});
	W(B(3) + 0.2, 746, 150, "then came the internet", { size: 26, color: ORT, bold: 0.5, anchor: "middle" });
	S.p(B(4) + 0.3, G(callout(60, 528, 560, 150, BLUEP), txt(340, 580, "DISTANCE DECAY", { size: 40, anchor: "middle", font: "Marker", color: BLUEP }), txt(340, 620, "at first it spread to nearby countries:", { size: 26, anchor: "middle" }), txt(340, 654, "the farther away, the weaker the spread", { size: 26, anchor: "middle", bold: 0.5 })), 0.4);
	S.p(B(4) + 4.3, G(callout(660, 528, 560, 150, ORT), txt(940, 580, "THEN IT WENT ONLINE", { size: 40, anchor: "middle", font: "Marker", color: ORT }), txt(940, 620, "and distance", { size: 26, anchor: "middle" }), txt(940, 654, "mattered a lot less", { size: 26, anchor: "middle", bold: 0.5 })), 0.4);
};
