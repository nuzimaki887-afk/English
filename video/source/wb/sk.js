// sk.js: pencil-sketch characters for the video, built from Sai & Allen's blueprint.
// Gray pencil tones with hatching, one orange accent, realistic-ish proportions, baggy clothes.
// A character is a small rig (IK legs, FK arms, a face that blinks and talks). Scenes add
// keyframes with act(), walkTo(), hop(), jump(), talk(), and skTick() updates it every frame.
const SKNS = "http://www.w3.org/2000/svg";
const PEN = "#222222", PEN2 = "#4a4a4a", PEN3 = "#8a8a8a", SKOR = "#EF8B2C", SKORD = "#C9671A";
function sE(tag, attrs, parent) { const e = document.createElementNS(SKNS, tag); if (attrs) for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
const skc = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ske = (p) => (p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2);
const skb = (p) => { const c = 1.25; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };
const r1 = (n) => Math.round(n * 10) / 10;
const pt = (p) => `${r1(p[0])} ${r1(p[1])}`;
const vadd = (a, b) => [a[0] + b[0], a[1] + b[1]], vsub = (a, b) => [a[0] - b[0], a[1] - b[1]], vmul = (a, k) => [a[0] * k, a[1] * k];
const vlen = (a) => Math.hypot(a[0], a[1]), vnorm = (a) => { const l = vlen(a) || 1; return [a[0] / l, a[1] / l]; }, vperp = (a) => [-a[1], a[0]];
const vlerp = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
const vrot = (a, ang) => { const c = Math.cos(ang), s = Math.sin(ang); return [a[0] * c - a[1] * s, a[0] * s + a[1] * c]; };
const D2R = Math.PI / 180;

// ---------- paths ----------
// Smooth curve through points (Catmull-Rom as cubic Beziers).
function cr(pts, closed, cont) {
	const n = pts.length; if (n < 2) return "";
	const get = (i) => (closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))]);
	let d = `${cont ? "L" : "M"} ${pt(pts[0])}`;
	const segs = closed ? n : n - 1;
	for (let i = 0; i < segs; i++) {
		const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
		d += ` C ${pt([p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6])} ${pt([p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6])} ${pt(p2)}`;
	}
	return closed ? d + " Z" : d;
}
const skPoly = (pts, closed = true) => "M " + pts.map(pt).join(" L ") + (closed ? " Z" : "");
// Offset a polyline to one side, with mitred inside corners and rounded outside corners.
function offsetLine(pts, ws, sgn) {
	const n = pts.length, dirs = [], nors = [], out = [];
	for (let i = 0; i < n - 1; i++) { const d = vnorm(vsub(pts[i + 1], pts[i])); dirs.push(d); nors.push(vmul(vperp(d), sgn)); }
	out.push(vadd(pts[0], vmul(nors[0], ws[0])));
	for (let i = 1; i < n - 1; i++) {
		const n0 = nors[i - 1], n1 = nors[i], cross = dirs[i - 1][0] * dirs[i][1] - dirs[i - 1][1] * dirs[i][0];
		if (cross * sgn > 0.0001) {
			const m = vnorm(vadd(n0, n1)), ch = Math.max(0.5, m[0] * n0[0] + m[1] * n0[1]);
			out.push(vadd(pts[i], vmul(m, ws[i] / ch)));
		} else {
			const a0 = Math.atan2(n0[1], n0[0]); let da = Math.atan2(n1[1], n1[0]) - a0;
			while (da > Math.PI) da -= 2 * Math.PI; while (da < -Math.PI) da += 2 * Math.PI;
			const st = Math.max(1, Math.ceil(Math.abs(da) / 0.4));
			for (let k = 0; k <= st; k++) { const an = a0 + (da * k) / st; out.push(vadd(pts[i], [Math.cos(an) * ws[i], Math.sin(an) * ws[i]])); }
		}
	}
	out.push(vadd(pts[n - 1], vmul(nors[n - 2], ws[n - 1])));
	return out;
}
// A cloth tube along a bone chain. Returns the closed fill, the open outline (no start cap),
// and a shadow strip along the side that faces away from the light (screen right).
function tube(pts, ws, o = {}) {
	const A = offsetLine(pts, ws, 1), B = offsetLine(pts, ws, -1), n = pts.length;
	const e = pts[n - 1], dEnd = vnorm(vsub(e, pts[n - 2])), we = ws[n - 1];
	const cap = [];
	if (o.flat) { cap.push(vadd(e, vmul(dEnd, 2))); }
	else for (let k = 1; k < 4; k++) { const an = Math.PI * (k / 4), nA = vperp(dEnd); cap.push(vadd(e, vadd(vmul(nA, Math.cos(an) * we), vmul(dEnd, Math.sin(an) * we * 0.8)))); }
	const Br = B.slice().reverse();
	const ring = [...A, ...cap, ...Br];
	if (o.startCap) { const dS = vnorm(vsub(pts[1], pts[0])), n0 = vperp(dS), w0 = ws[0]; for (let k = 1; k < 4; k++) { const an = Math.PI * (k / 4); ring.push(vadd(pts[0], vadd(vmul(n0, -Math.cos(an) * w0), vmul(dS, -Math.sin(an) * w0 * 0.75)))); } }
	const fill = cr(ring, true);
	const line = cr(ring, !!o.startCap);
	// shadow side: the side whose normals point right
	const nA = vperp(vnorm(vsub(pts[1], pts[0])));
	const side = nA[0] > 0 ? A : B, sg = nA[0] > 0 ? 1 : -1;
	const inner = offsetLine(pts, ws.map((w) => w * (o.shadeIn ?? 0.15)), sg).reverse();
	const shade = cr([...side, ...inner], true);
	return { A, B, fill, line, shade };
}
// position on a bone chain: u along segment [a,b], v across (fraction of the half width, + = left normal)
function onBone(a, b, wa, wb, u, v) { const p = vlerp(a, b, u), d = vnorm(vsub(b, a)), n = vperp(d), w = wa + (wb - wa) * u; return vadd(p, vmul(n, v * w)); }
function boneFrame(a, b) { const d = vnorm(vsub(b, a)); return { d, n: vperp(d) }; }

// ---------- pencil fills ----------
const SKPAT = {};
let skDefs = null;
function skPat(base, o = {}) {
	const key = [base, o.gap, o.ang, o.op, o.col, o.cross].join("|");
	if (SKPAT[key]) return SKPAT[key];
	if (!skDefs) skDefs = document.querySelector("svg defs");
	const id = "skp" + Object.keys(SKPAT).length, T = o.gap || 18, col = o.col || PEN, op = o.op ?? 0.42;
	const p = sE("pattern", { id, patternUnits: "userSpaceOnUse", width: T, height: T, patternTransform: `rotate(${o.ang ?? -38})` }, skDefs);
	if (base && base !== "none") sE("rect", { width: T, height: T, fill: base }, p);
	// irregular pencil hatching: uneven spacing, weight and darkness
	const ys = [1.6, 5.9, 9.4, 13.8, 16.6].map((y) => (y * T) / 18), ws = [0.75, 0.95, 0.6, 0.9, 0.7], os = [1, 0.7, 0.85, 1, 0.6];
	ys.forEach((y, i) => sE("line", { x1: -1, y1: y, x2: T + 1, y2: y + (i % 2 ? 0.4 : -0.3), stroke: col, "stroke-width": ws[i], "stroke-opacity": op * os[i] }, p));
	if (o.cross) [3.5, 11].forEach((x, i) => sE("line", { x1: (x * T) / 18, y1: -1, x2: (x * T) / 18 + 0.5, y2: T + 1, stroke: col, "stroke-width": 0.6, "stroke-opacity": op * 0.7 }, p));
	return (SKPAT[key] = `url(#${id})`);
}
const SHADE = () => skPat("rgba(20,20,20,0.16)", { gap: 11, op: 0.55, ang: -50 });
const SHADE2 = () => skPat("rgba(20,20,20,0.26)", { gap: 9, op: 0.6, ang: -50, cross: true });

// ---------- arm poses ----------
// Angles in degrees from straight down; positive swings outward (away from the body), 180 = straight up.
// a = upper arm, b = forearm, us/fs shorten a bone that points toward the camera, h = hand shape.
const SKPOSE = {
	rest: { L: { a: 7, b: 3, h: "relax" }, R: { a: 7, b: 3, h: "relax" } },
	pockets: { L: { a: 10, b: -20, h: "pocket", fs: 0.62 }, R: { a: 10, b: -20, h: "pocket", fs: 0.62 } },
	pocketL: { L: { a: 10, b: -20, h: "pocket", fs: 0.62 }, R: { a: 7, b: 3, h: "relax" } },
	pocketR: { L: { a: 7, b: 3, h: "relax" }, R: { a: 10, b: -20, h: "pocket", fs: 0.62 } },
	hips: { L: { a: 42, b: -58, h: "fist", fs: 0.9 }, R: { a: 42, b: -58, h: "fist", fs: 0.9 } },
	wave: { L: { a: 7, b: 3, h: "relax" }, R: { a: 108, b: 168, h: "open" } },
	waveL: { L: { a: 108, b: 168, h: "open" }, R: { a: 7, b: 3, h: "relax" } },
	waveBoth: { L: { a: 108, b: 168, h: "open" }, R: { a: 108, b: 168, h: "open" } },
	point: { L: { a: 7, b: 3, h: "relax" }, R: { a: 78, b: 86, h: "point" } },
	pointL: { L: { a: 78, b: 86, h: "point" }, R: { a: 7, b: 3, h: "relax" } },
	pointUp: { L: { a: 7, b: 3, h: "relax" }, R: { a: 128, b: 160, h: "point" } },
	pointUpL: { L: { a: 128, b: 160, h: "point" }, R: { a: 7, b: 3, h: "relax" } },
	pointDown: { L: { a: 7, b: 3, h: "relax" }, R: { a: 40, b: 52, h: "point" } },
	present: { L: { a: 7, b: 3, h: "relax" }, R: { a: 38, b: 80, h: "palm" } },
	presentL: { L: { a: 38, b: 80, h: "palm" }, R: { a: 7, b: 3, h: "relax" } },
	presentBoth: { L: { a: 34, b: 78, h: "palm" }, R: { a: 34, b: 78, h: "palm" } },
	shrug: { L: { a: 26, b: 98, h: "palm" }, R: { a: 26, b: 98, h: "palm" }, shrug: 1 },
	think: { L: { a: 16, b: -60, h: "fist", fs: 0.78 }, R: { a: 5, b: 205, h: "fist", us: 0.5, fs: 1 } },
	cheer: { L: { a: 148, b: 166, h: "fist" }, R: { a: 148, b: 166, h: "fist" } },
	yay: { L: { a: 7, b: 3, h: "relax" }, R: { a: 140, b: 172, h: "fist" } },
	thumb: { L: { a: 7, b: 3, h: "relax" }, R: { a: 22, b: 140, h: "thumb" } },
	thumbBoth: { L: { a: 22, b: 140, h: "thumb" }, R: { a: 22, b: 140, h: "thumb" } },
	stop: { L: { a: 7, b: 3, h: "relax" }, R: { a: 70, b: 128, h: "open" } },
	raise: { L: { a: 7, b: 3, h: "relax" }, R: { a: 168, b: 176, h: "open" } },
	count: { L: { a: 7, b: 3, h: "relax" }, R: { a: 24, b: 150, h: "n1" } },
	hold: { L: { a: 4, b: 230, h: "fist", us: 0.65, fs: 0.45 }, R: { a: 4, b: 230, h: "fist", us: 0.65, fs: 0.45 } },
	phone: { L: { a: 7, b: 3, h: "relax" }, R: { a: 0, b: 210, h: "fist", us: 0.6, fs: 0.5 } },
	mic: { L: { a: 7, b: 3, h: "relax" }, R: { a: 4, b: 205, h: "fist", us: 0.92, fs: 0.75 } },
	carry: { L: { a: 7, b: 3, h: "relax" }, R: { a: 5, b: 2, h: "fist" } },
	flick: { L: { a: 10, b: -20, h: "pocket", fs: 0.62 }, R: { a: 20, b: 190, h: "pinch", us: 0.45, fs: 1.12 } },
	toss: { L: { a: 10, b: -20, h: "pocket", fs: 0.62 }, R: { a: 52, b: 150, h: "open" } },
	facepalm: { L: { a: 7, b: 3, h: "relax" }, R: { a: 2, b: 196, h: "open", us: 0.55, fs: 1.15 } },
	danceA: { L: { a: 130, b: 100, h: "fist" }, R: { a: 40, b: -40, h: "fist", fs: 0.8 } },
	danceB: { L: { a: 40, b: -40, h: "fist", fs: 0.8 }, R: { a: 130, b: 100, h: "fist" } },
	fly: { L: { a: 120, b: 140, h: "open" }, R: { a: 110, b: 150, h: "open" } },
	reach: { L: { a: 7, b: 3, h: "relax" }, R: { a: 82, b: 92, h: "open" } },
	crossed: { L: { a: 14, b: -100, h: "hide", fs: 0.8 }, R: { a: 14, b: -100, h: "hide", fs: 0.8 } },
	run: { L: { a: -30, b: 60, h: "fist" }, R: { a: 40, b: 120, h: "fist" } },
};
const SKMOOD = {
	neutral: { eye: "open", brow: 0, mouth: "flat" },
	happy: { eye: "open", brow: 1, mouth: "smile" },
	grin: { eye: "smile", brow: 2, mouth: "grin" },
	beam: { eye: "open", brow: 1.5, mouth: "grin" },
	cool: { eye: "half", brow: -1, mouth: "smirk", look: 0.35 },
	surprised: { eye: "wide", brow: 4, mouth: "o" },
	thinking: { eye: "open", brow: 1, asym: 3, mouth: "flat", look: -0.4 },
	confused: { eye: "open", brow: 1, asym: 4, mouth: "wavy" },
	worried: { eye: "open", brow: 2, inner: 3, mouth: "frown" },
	serious: { eye: "half", brow: -1.5, inner: -2.5, mouth: "flat" },
	excited: { eye: "wide", brow: 3, mouth: "grin" },
	proud: { eye: "smile", brow: 1, mouth: "smirk" },
	sad: { eye: "open", brow: 1, inner: 3.5, mouth: "frown" },
};

// ---------- the character ----------
let SKS = [];
// Main proportions (feet at 0,0; units are pixels at scale 1).
const SKB = { pel: -201, dp: -190, hip: 13, thigh: 100, shin: 94, ank: 10, sh: [37, -296], upper: 73, fore: 65, neck: -306 };
function sk(x, y, s = 1, o = {}) {
	const sd = o.seed !== undefined ? o.seed : Math.abs(Math.round(x * 13.7 + y * 7.3 + s * 101)) % 997;
	const C = {
		skin: o.skin || "#E9DCCB", skinLine: o.skinLine || "#5a4a40", top: o.top || "#A3A3A3", top2: o.top2 || "#8C8C8C",
		pants: o.pants || "#B6B6B6", shoe: o.shoe || "#EDEDED", shoe2: o.shoe2 || "#9a9a9a", hair: o.hairColor || "#262626", acc: o.acc || SKOR,
	};
	const lite = !!o.lite;
	const root = sE("g", {}); const mv = sE("g", {}, root);
	const shadow = sE("ellipse", { cx: 0, cy: 1, rx: 58, ry: 7.5, fill: "rgba(35,35,35,0.14)" }, mv);
	const rig = sE("g", {}, mv);
	const legsG = sE("g", {}, rig), upG = sE("g", {}, rig);
	const k = { root, mv, rig, upG, x0: x, y0: y, s, o, sd, C, lite, keys: [], walks: [], hops: [], jumps: [], talks: [], flips: [], who: o.who || null, shadow };
	// legs: shoes first, then pants
	k.legs = [-1, 1].map((side) => {
		const g = sE("g", {}, legsG);
		const shoe = sE("g", {}, g);
		const L = { side, g, shoe,
			sole: sE("path", { fill: C.shoe, stroke: PEN, "stroke-width": 2, "stroke-linejoin": "round" }, shoe),
			upper: sE("path", { fill: skPat(C.shoe2, { gap: 14, op: 0.3 }), stroke: PEN, "stroke-width": 1.85, "stroke-linejoin": "round" }, shoe),
			toe: sE("path", { fill: C.shoe, stroke: PEN, "stroke-width": 1.6, "stroke-linejoin": "round" }, shoe),
			lace: sE("path", { fill: "none", stroke: PEN2, "stroke-width": 1.2, "stroke-linecap": "round" }, shoe),
			pf: sE("path", { fill: skPat(C.pants, { gap: 16, op: 0.36 }), stroke: "none" }, g),
			ps: lite ? null : sE("path", { fill: SHADE(), stroke: "none" }, g),
			pl: sE("path", { fill: "none", stroke: PEN, "stroke-width": 1.9, "stroke-linejoin": "round", "stroke-linecap": "round" }, g),
			pd: sE("path", { fill: "none", stroke: PEN2, "stroke-width": 1.2, "stroke-linecap": "round" }, g),
			extra: sE("g", {}, g),
		};
		return L;
	});
	// pocket, rip details
	if (o.cargo) k.legs.forEach((L) => { L.cargo = sE("path", { fill: skPat(C.pants, { gap: 16, op: 0.5 }), stroke: PEN, "stroke-width": 1.6, "stroke-linejoin": "round" }, L.extra); L.flap = sE("path", { fill: skPat(C.pants, { gap: 12, op: 0.6 }), stroke: PEN, "stroke-width": 1.6, "stroke-linejoin": "round" }, L.extra); });
	if (o.rip) { const L = k.legs[0]; L.rip = sE("path", { fill: C.skin, stroke: PEN, "stroke-width": 1.3, "stroke-linejoin": "round" }, L.extra); L.threads = sE("path", { fill: "none", stroke: "#f5f5f5", "stroke-width": 1.1 }, L.extra); }
	// upper body (local coordinates; pelvis at (0,-190))
	k.headBack = sE("g", {}, upG);
	k.torsoG = sE("g", {}, upG);
	k.neckG = sE("g", {}, upG);
	k.collarG = sE("g", {}, upG);
	buildTorso(k);
	k.head = sE("g", {}, upG);
	buildHead(k);
	k.frontG = sE("g", {}, upG); // scarf tail and other things in front of the body
	if (o.scarf) { k.scarfTail = sE("path", { fill: skPat(C.acc, { gap: 12, op: 0.32, col: "#7a3a0a" }), stroke: PEN, "stroke-width": 1.9, "stroke-linejoin": "round" }, k.frontG); k.fringe = sE("path", { fill: "none", stroke: SKORD, "stroke-width": 1.4, "stroke-linecap": "round" }, k.frontG); }
	// arms last so hands can come in front of the face
	k.arms = ["L", "R"].map((side) => {
		const g = sE("g", {}, upG);
		const A = { side, sg: side === "L" ? -1 : 1, g,
			cuff: sE("path", { fill: skPat(o.cuff || C.top2, { gap: 10, op: 0.4 }), stroke: PEN, "stroke-width": 1.8 }, g),
			rib: sE("path", { fill: "none", stroke: PEN2, "stroke-width": 0.9 }, g),
			sf: sE("path", { fill: skPat(o.sleeve || C.top, { gap: 16, op: 0.4 }), stroke: "none" }, g),
			ss: lite ? null : sE("path", { fill: SHADE(), stroke: "none" }, g),
			sl: sE("path", { fill: "none", stroke: PEN, "stroke-width": 1.9, "stroke-linejoin": "round", "stroke-linecap": "round" }, g),
			sd: sE("path", { fill: "none", stroke: PEN2, "stroke-width": 1.2, "stroke-linecap": "round" }, g),
			skin: sE("path", { fill: "none", stroke: PEN, "stroke-width": 0, "stroke-linecap": "round" }, g),
			hand: sE("g", {}, g), prop: sE("g", {}, g),
		};
		if (o.outfit === "tee") { A.skin.setAttribute("fill", skPat(C.skin, { gap: 14, op: 0.2, col: C.skinLine })); A.skin.setAttribute("stroke-width", 1.8); A.skin.setAttribute("stroke", PEN); g.insertBefore(A.skin, A.sf); }
		A.palm = sE("path", { fill: skPat(C.skin, { gap: 14, op: 0.22, col: C.skinLine }), stroke: PEN, "stroke-width": 1.8, "stroke-linejoin": "round" }, A.hand);
		A.fo = sE("path", { fill: "none", stroke: PEN, "stroke-width": 7, "stroke-linecap": "round" }, A.hand);
		A.fi = sE("path", { fill: "none", stroke: C.skin, "stroke-width": 4.3, "stroke-linecap": "round" }, A.hand);
		A.fl = sE("path", { fill: "none", stroke: PEN2, "stroke-width": 1, "stroke-linecap": "round" }, A.hand);
		return A;
	});
	if (o.prop) skProp(o.prop, k.arms[1].prop, o.propOpt || {}, k);
	if (o.propL) skProp(o.propL, k.arms[0].prop, o.propOptL || {}, k);
	k.arms.forEach((A) => { if (A.prop._mic) A.g.insertBefore(A.prop, A.hand); });
	const k0 = {}; ["pose", "mood", "look", "turn", "lean", "stance"].forEach((n) => { if (o[n] !== undefined) k0[n] = o[n]; });
	k.keys.push({ t: -99, ...k0 });
	root._sk = k; root._foot = [x, y]; root._anchor = [x, y];
	SKS.push(k);
	return root;
}

// ---------- torso, collar, scarf ----------
function sym(ptsL) { return [...ptsL, ...ptsL.slice().reverse().map(([x, y]) => [-x, y])]; }
function buildTorso(k) {
	const o = k.o, C = k.C, g = k.torsoG, top = o.outfit || "tee";
	const fillTop = skPat(C.top, { gap: 16, op: 0.42 });
	k.hood = null;
	if (o.tee) { // shirt that peeks out under the top (Allen's orange tee)
		sE("path", { d: cr([[-41, -194], [-40, -181], [-20, -176], [0, -175], [20, -176], [40, -181], [41, -194]], false) + " Z", fill: skPat(o.tee, { gap: 12, op: 0.28, col: "#6a3008" }), stroke: PEN, "stroke-width": 1.9, "stroke-linejoin": "round" }, g);
	}
	let body;
	if (top === "jacket") body = sym([[-13, -308], [-30, -303], [-42, -297], [-48, -284], [-48, -258], [-46, -232], [-45, -210], [-44, -200], [-41, -193], [-20, -191]]);
	else if (top === "suit") body = sym([[-12, -308], [-28, -303], [-38, -297], [-43, -284], [-42, -256], [-39, -228], [-38, -200], [-37, -186], [-18, -183]]);
	else if (top === "tee") body = sym([[-11, -308], [-26, -303], [-37, -298], [-42, -286], [-40, -258], [-37, -228], [-37, -204], [-36, -190], [-18, -187]]);
	else body = sym([[-11, -308], [-28, -303], [-40, -297], [-45, -285], [-45, -262], [-43, -236], [-42, -212], [-40, -200], [-37, -188], [-18, -186]]);
	const bodyD = cr(body, true);
	sE("path", { d: bodyD, fill: fillTop, stroke: PEN, "stroke-width": 2, "stroke-linejoin": "round" }, g);
	if (!k.lite) {
		// shading: right side and under the chest
		sE("path", { d: cr([[47, -284], [48, -258], [46, -232], [45, -208], [42, -194], [34, -192], [33, -214], [34, -240], [36, -266], [38, -285]], true), fill: SHADE() }, g);
		sE("path", { d: cr([[-30, -300], [-16, -296], [0, -294], [16, -296], [30, -300], [16, -292], [0, -290], [-16, -292]], true), fill: SHADE(), opacity: 0.7 }, g);
	}
	const det = sE("path", { fill: "none", stroke: PEN2, "stroke-width": 1.3, "stroke-linecap": "round", "stroke-linejoin": "round" }, g);
	let d = "";
	if (top === "hoodie") {
		// zip, zipper teeth, open collar, hem band, pockets, folds
		d += cr([[0, -290], [0.8, -258], [-0.5, -226], [0.6, -186]], false);
		for (let y = -288; y < -190; y += 6) d += ` M ${r1(-1.8)} ${y} L ${r1(1.8)} ${y + 1}`;
		d += " M -40 -198 Q 0 -194 40 -198";
		for (let x = -36; x <= 36; x += 6) d += ` M ${x} ${-197.5 + Math.abs(x) * 0.02} L ${x + 0.3} -187`;
		d += " M -35 -240 Q -30 -222 -25 -202 M 35 -240 Q 30 -222 25 -202";
		d += " M -38 -266 Q -28 -256 -18 -246 M -40 -246 Q -32 -238 -24 -230 M 37 -262 Q 28 -254 20 -246 M 14 -224 Q 22 -216 30 -214";
		if (o.zipOpen) { sE("path", { d: "M -12 -306 Q -6 -294 0 -284 Q 6 -294 12 -306 Q 0 -303 -12 -306 Z", fill: skPat(o.tee || C.top2, { gap: 10, op: 0.3, col: "#6a3008" }), stroke: PEN, "stroke-width": 1.8, "stroke-linejoin": "round" }, g); }
		// hood bunched behind the neck
		sE("ellipse", { cx: 0, cy: -311, rx: 16, ry: 9, fill: skPat("#4a4a4a", { gap: 8, op: 0.5 }) }, k.headBack);
		k.hood = sE("path", { d: "M -34 -300 C -40 -316 -28 -330 -12 -330 L 12 -330 C 28 -330 40 -316 34 -300 C 24 -306 22 -312 14 -314 C 6 -318 -6 -318 -14 -314 C -22 -312 -24 -306 -34 -300 Z", fill: skPat(C.top2, { gap: 14, op: 0.45 }), stroke: PEN, "stroke-width": 1.85, "stroke-linejoin": "round" }, k.headBack);
		sE("path", { d: "M -24 -306 Q -20 -318 -10 -322 M 24 -306 Q 20 -318 10 -322", fill: "none", stroke: PEN2, "stroke-width": 1.2 }, k.headBack);
	}
	if (top === "jacket") {
		d += " M -4 -300 L -4 -197 M 4 -300 L 4 -197";
		for (let y = -290; y < -200; y += 18) d += ` M -1.2 ${y} a 1.6 1.6 0 1 0 0.1 0`;
		d += " M -37 -280 L -12 -280 L -12 -270 L -37 -270 Z M -36 -270 L -36 -250 L -13 -250 L -13 -270 M 12 -280 L 37 -280 L 37 -270 L 12 -270 Z M 13 -270 L 13 -250 L 36 -250 L 36 -270";
		d += " M -41 -240 L -35 -208 M 41 -240 L 35 -208";
		d += " M -46 -206 Q 0 -201 46 -206";
		d += " M -44 -262 Q -38 -252 -30 -246 M 44 -258 Q 38 -250 30 -246 M -20 -236 Q -14 -226 -10 -214 M 22 -232 Q 18 -222 16 -212";
	}
	if (top === "tee") {
		d += " M -13 -306 Q 0 -296 13 -306";
		d += " M -30 -250 Q -22 -240 -14 -236 M 30 -246 Q 22 -238 14 -234 M -20 -204 Q 0 -200 20 -204";
	}
	if (top === "suit") {
		sE("path", { d: "M -14 -306 L 0 -276 L 14 -306 Z", fill: "#FAFAFA", stroke: PEN, "stroke-width": 1.6, "stroke-linejoin": "round" }, g);
		sE("path", { d: "M 0 -300 L -4 -292 L 0 -246 L 4 -292 Z", fill: skPat(o.tie || C.acc, { gap: 10, op: 0.35, col: "#6a3008" }), stroke: PEN, "stroke-width": 1.4, "stroke-linejoin": "round" }, g);
		d += " M -14 -306 L -22 -272 L 0 -232 L 22 -272 L 14 -306 M 0 -232 L 0 -186 M -3 -222 a 1.6 1.6 0 1 0 0.1 0 M -3 -206 a 1.6 1.6 0 1 0 0.1 0 M -34 -232 L -18 -232";
	}
	det.setAttribute("d", d);
	// neck
	const neck = sE("path", { d: "M -9 -330 L -9 -304 Q 0 -300 9 -304 L 9 -330 Z", fill: skPat(C.skin, { gap: 14, op: 0.25, col: C.skinLine }), stroke: PEN, "stroke-width": 1.9 }, k.neckG);
	if (!k.lite) sE("path", { d: "M -9 -326 Q 0 -316 9 -326 L 9 -318 Q 0 -308 -9 -318 Z", fill: SHADE2() }, k.neckG);
	if (top === "jacket" && o.collar) {
		// tall stand-up collar, open at the front
		sE("path", { d: "M -18 -300 C -20 -312 -19 -326 -16 -334 Q 0 -338 16 -334 C 19 -326 20 -312 18 -300 Q 0 -306 -18 -300 Z", fill: skPat(C.top2, { gap: 12, op: 0.5 }), stroke: PEN, "stroke-width": 2, "stroke-linejoin": "round" }, k.collarG);
		sE("path", { d: "M -16 -334 Q -12 -322 -6 -306 L -2 -304 L -6 -320 Q -8 -330 -9 -336 Z M 16 -334 Q 12 -322 6 -306 L 2 -304 L 6 -320 Q 8 -330 9 -336 Z", fill: skPat(C.top, { gap: 14, op: 0.42 }), stroke: PEN, "stroke-width": 1.8, "stroke-linejoin": "round" }, k.collarG);
	}
	if (o.scarf) {
		// orange scarf wrapped around the collar
		const sf = skPat(C.acc, { gap: 12, op: 0.3, col: "#7a3a0a" });
		sE("path", { d: "M -27 -309 C -29 -320 -21 -327 -12 -325 Q 0 -321 12 -325 C 23 -327 30 -318 26 -305 C 21 -295 8 -294 0 -296 C -9 -294 -22 -297 -27 -309 Z", fill: sf, stroke: PEN, "stroke-width": 1.9, "stroke-linejoin": "round" }, k.collarG);
		sE("path", { d: "M -20 -312 Q -6 -305 10 -309 M -16 -302 Q 0 -298 16 -303 M 12 -322 Q 19 -312 21 -302 M -22 -318 Q -16 -314 -10 -314", fill: "none", stroke: "#8a4510", "stroke-width": 1.1, "stroke-linecap": "round" }, k.collarG);
		sE("path", { d: "M 6 -306 C 14 -303 20 -300 24 -297 C 21 -291 13 -290 6 -295 Z", fill: skPat(C.acc, { gap: 10, op: 0.42, col: "#7a3a0a" }), stroke: PEN, "stroke-width": 1.6, "stroke-linejoin": "round" }, k.collarG);
	}
}

// ---------- head and hair ----------
function buildHead(k) {
	const o = k.o, C = k.C, h = k.head;
	k.hairBack = sE("g", {}, k.headBack);
	k.earL = sE("path", { fill: skPat(C.skin, { gap: 12, op: 0.25, col: C.skinLine }), stroke: PEN, "stroke-width": 1.7 }, h);
	k.earR = sE("path", { fill: skPat(C.skin, { gap: 12, op: 0.25, col: C.skinLine }), stroke: PEN, "stroke-width": 1.7 }, h);
	k.face = sE("path", { fill: skPat(C.skin, { gap: 16, op: o.skinHatch ?? 0.2, col: C.skinLine }), stroke: PEN, "stroke-width": 1.85, "stroke-linejoin": "round" }, h);
	k.faceShade = k.lite ? null : sE("path", { fill: SHADE(), opacity: 0.85 }, h);
	k.feat = sE("g", {}, h);
	k.eyes = [-1, 1].map((side) => {
		const g = sE("g", {}, k.feat);
		return { side, g,
			white: sE("path", { fill: "#FBFBF8", stroke: "none" }, g),
			iris: sE("circle", { r: 3.5, fill: "#1c1c1c" }, g),
			glint: sE("circle", { r: 1, fill: "#FFFFFF" }, g),
			lid: sE("path", { fill: "none", stroke: PEN, "stroke-width": 2.5, "stroke-linecap": "round", "stroke-linejoin": "round" }, g),
			low: sE("path", { fill: "none", stroke: PEN2, "stroke-width": 1.1, "stroke-linecap": "round" }, g),
		};
	});
	k.eyeClip = null;
	k.nose = sE("path", { fill: "none", stroke: PEN2, "stroke-width": 1.5, "stroke-linecap": "round", "stroke-linejoin": "round" }, k.feat);
	k.mouth = sE("path", { fill: "#3a2626", stroke: PEN, "stroke-width": 1.8, "stroke-linejoin": "round", "stroke-linecap": "round" }, k.feat);
	k.teeth = sE("path", { fill: "#FAFAF6", stroke: "none" }, k.feat);
	k.lip = sE("path", { fill: "none", stroke: PEN2, "stroke-width": 1.1, "stroke-linecap": "round" }, k.feat);
	k.hairFront = sE("g", {}, h);
	const hair = o.hair || "short";
	k.hairStyle = hair;
	(SKHAIR[hair] || SKHAIR.short)(k);
	k.browTop = sE("g", {}, h); // brows sit on top of the bangs, manga style
	k.brows = [-1, 1].map(() => sE("path", { fill: PEN, stroke: PEN, "stroke-width": 1, "stroke-linejoin": "round" }, k.browTop));
	if (o.hat) (SKHAT[o.hat] || (() => {}))(k);
	if (o.glasses) { k.glasses = sE("path", { fill: "rgba(255,255,255,0.15)", stroke: PEN, "stroke-width": 1.8 }, k.feat); }
}
// hair styles: each fills k.hairBack / k.hairFront; dynamic ones set k.hairTick(t, sway)
const SKHAIR = {
	none: () => {},
	locs(k) {
		// chunky locs: springy volume on top, fringe over the forehead, sides to the jaw, back to the neck
		const mk = (g, w) => ({ o: sE("path", { fill: "none", stroke: "#141414", "stroke-width": w + 2.6, "stroke-linecap": "round", "stroke-linejoin": "round" }, g), i: sE("path", { fill: "none", stroke: "#363636", "stroke-width": w, "stroke-linecap": "round" }, g), x: sE("path", { fill: "none", stroke: "#707070", "stroke-width": 1.2, "stroke-dasharray": "1.6 3.2", "stroke-linecap": "round" }, g) });
		const back = mk(k.hairBack, 6.4);
		sE("path", { d: "M -24 -352 C -28 -380 -14 -393 0 -393 C 14 -393 28 -380 24 -352 C 20 -364 10 -369 0 -369 C -10 -369 -20 -364 -24 -352 Z", fill: "#262626", stroke: "#141414", "stroke-width": 1.8 }, k.hairFront);
		const side = mk(k.hairFront, 6);
		const fringe = mk(k.hairFront, 5.6);
		// [root x, root y, control x, control y, end x, end y]
		const BK = [[-18, -384, -42, -384, -40, -320], [-10, -389, -36, -396, -35, -310], [-2, -391, -22, -402, -25, -305], [6, -391, 22, -402, 25, -306], [12, -389, 36, -396, 36, -311], [18, -384, 42, -384, 41, -320], [-22, -374, -46, -368, -45, -334], [22, -374, 46, -368, 46, -335]];
		const SD = [[-20, -382, -36, -378, -31, -330], [-15, -387, -33, -390, -28, -338], [20, -382, 36, -378, 32, -330], [15, -387, 33, -390, 29, -338], [-6, -391, -22, -410, -33, -394], [6, -391, 22, -410, 33, -395], [0, -393, -4, -414, -14, -404]];
		const FR = [[-12, -389, -22, -384, -19, -359], [-4, -391, -9, -388, -9, -356], [5, -391, 7, -388, 4, -357], [13, -389, 22, -384, 17, -359]];
		k.hairTick = (t, sw, vx) => {
			const draw = (L, set, kk) => { let d = ""; L.forEach(([rx, ry, cx, cy, ex, ey], i) => { const ph = i * 1.7 + k.sd; const s2 = sw * kk * Math.sin(2 * Math.PI * 0.5 * t + ph) - vx * 4 * kk; d += ` M ${r1(rx)} ${r1(ry)} Q ${r1(cx + s2 * 0.3)} ${r1(cy)} ${r1(ex + s2)} ${r1(ey)}`; }); set.o.setAttribute("d", d); set.i.setAttribute("d", d); set.x.setAttribute("d", d); };
			draw(BK, back, 1.4); draw(SD, side, 1); draw(FR, fringe, 0.6);
		};
	},
	shag(k) {
		// short, textured, messy cut with short choppy bangs
		const col = k.C.hair;
		sE("path", { d: "M -25 -360 C -28 -346 -27 -337 -24 -331 L -19 -335 L -13 -330 L 13 -330 L 19 -335 L 24 -331 C 27 -337 28 -346 25 -360 Z", fill: col, stroke: "#141414", "stroke-width": 1.8, "stroke-linejoin": "round" }, k.hairBack);
		const d = "M -22.5 -352 Q -27 -352 -28 -346 Q -27 -356 -25 -360 Q -31 -364 -31 -371 Q -26 -371 -25 -374 Q -29 -384 -23 -391 Q -18 -387 -15 -389 Q -13 -398 -5 -400 Q -2 -393 1 -394 Q 6 -401 13 -399 Q 13 -392 16 -390 Q 24 -393 27 -387 Q 24 -381 26 -378 Q 32 -374 31 -366 Q 27 -364 26 -360 Q 29 -354 28 -347 Q 25 -350 22.5 -352 L 21 -360 Q 19 -358 17 -355 Q 15 -361 12 -364 Q 10 -359 7 -356 Q 5 -362 2 -365 Q 0 -360 -3 -357 Q -5 -363 -8 -365 Q -10 -360 -13 -356 Q -15 -362 -17 -363 Q -19 -359 -21 -357 Z";
		sE("path", { d, fill: col, stroke: "#141414", "stroke-width": 1.8, "stroke-linejoin": "round" }, k.hairFront);
		sE("path", { d: "M -18 -384 Q -14 -374 -15 -364 M -7 -392 Q -4 -380 -6 -366 M 4 -393 Q 6 -380 3 -366 M 14 -390 Q 15 -378 12 -366 M 22 -382 Q 22 -372 20 -362 M -25 -370 Q -22 -364 -21 -358 M 26 -370 Q 24 -364 23 -360", fill: "none", stroke: "#5c5c5c", "stroke-width": 1.15, "stroke-linecap": "round" }, k.hairFront);
		sE("path", { d: "M -9 -388 Q -6 -382 -6 -376 M 6 -389 Q 8 -383 7 -377", fill: "none", stroke: "#8a8a8a", "stroke-width": 1, "stroke-linecap": "round" }, k.hairFront);
	},
	short(k) {
		sE("path", { d: "M -23 -350 C -26 -380 -12 -390 2 -389 C 18 -388 27 -376 23 -350 C 20 -360 14 -366 4 -366 C -8 -367 -18 -362 -23 -350 Z", fill: k.C.hair, stroke: "#141414", "stroke-width": 2, "stroke-linejoin": "round" }, k.hairFront);
		sE("path", { d: "M -12 -382 Q -8 -374 -10 -366 M 6 -386 Q 10 -376 8 -367", fill: "none", stroke: "#6a6a6a", "stroke-width": 1.1 }, k.hairFront);
	},
	buzz(k) { sE("path", { d: "M -22 -352 C -24 -380 -10 -386 0 -386 C 10 -386 24 -380 22 -352 C 18 -364 10 -368 0 -368 C -10 -368 -18 -364 -22 -352 Z", fill: skPat(k.C.hair, { gap: 6, op: 0.5, col: "#000" }), stroke: "#141414", "stroke-width": 1.8 }, k.hairFront); },
	spiky(k) { sE("path", { d: "M -23 -350 L -28 -372 L -18 -370 L -18 -390 L -6 -380 L 0 -398 L 8 -382 L 18 -392 L 18 -372 L 28 -374 L 23 -350 C 18 -362 8 -366 0 -366 C -8 -366 -18 -362 -23 -350 Z", fill: k.C.hair, stroke: "#141414", "stroke-width": 2, "stroke-linejoin": "round" }, k.hairFront); },
	side(k) { sE("path", { d: "M -23 -346 C -28 -380 -12 -390 4 -389 C 22 -388 28 -372 23 -350 C 18 -362 6 -368 -6 -362 C -14 -358 -20 -354 -23 -346 Z", fill: k.C.hair, stroke: "#141414", "stroke-width": 2, "stroke-linejoin": "round" }, k.hairFront); },
	bob(k) {
		sE("path", { d: "M -26 -360 C -30 -330 -28 -318 -24 -312 L 24 -312 C 28 -318 30 -330 26 -360 Z", fill: k.C.hair, stroke: "#141414", "stroke-width": 2 }, k.hairBack);
		sE("path", { d: "M -26 -322 C -32 -360 -22 -390 0 -390 C 22 -390 32 -360 26 -322 C 22 -330 20 -344 19 -356 Q 0 -352 -19 -360 C -20 -344 -22 -330 -26 -322 Z", fill: k.C.hair, stroke: "#141414", "stroke-width": 2, "stroke-linejoin": "round" }, k.hairFront);
	},
	long(k) {
		sE("path", { d: "M -26 -360 C -34 -320 -32 -290 -26 -266 Q 0 -260 26 -266 C 32 -290 34 -320 26 -360 Z", fill: k.C.hair, stroke: "#141414", "stroke-width": 2 }, k.hairBack);
		sE("path", { d: "M -25 -330 C -30 -368 -18 -390 0 -390 C 20 -390 30 -368 25 -330 C 22 -344 18 -356 12 -364 Q -2 -358 -16 -366 C -20 -356 -23 -344 -25 -330 Z", fill: k.C.hair, stroke: "#141414", "stroke-width": 2, "stroke-linejoin": "round" }, k.hairFront);
		sE("path", { d: "M -20 -350 Q -24 -320 -26 -290 M 20 -350 Q 24 -320 26 -292", fill: "none", stroke: "#666", "stroke-width": 1.1 }, k.hairBack);
	},
	pony(k) {
		sE("path", { d: "M 16 -382 C 40 -384 46 -350 38 -320 C 34 -338 28 -356 18 -366 Z", fill: k.C.hair, stroke: "#141414", "stroke-width": 2, "stroke-linejoin": "round" }, k.hairBack);
		sE("path", { d: "M -23 -350 C -26 -382 -10 -390 2 -390 C 18 -389 27 -378 23 -350 C 18 -362 10 -368 0 -368 C -10 -368 -18 -362 -23 -350 Z", fill: k.C.hair, stroke: "#141414", "stroke-width": 2, "stroke-linejoin": "round" }, k.hairFront);
		sE("circle", { cx: 20, cy: -376, r: 3.4, fill: SKOR, stroke: PEN, "stroke-width": 1.2 }, k.hairFront);
	},
	bun(k) {
		sE("circle", { cx: 0, cy: -394, r: 11, fill: k.C.hair, stroke: "#141414", "stroke-width": 2 }, k.hairBack);
		sE("path", { d: "M -23 -350 C -26 -382 -10 -388 0 -388 C 10 -388 26 -382 23 -350 C 18 -362 10 -367 0 -367 C -10 -367 -18 -362 -23 -350 Z", fill: k.C.hair, stroke: "#141414", "stroke-width": 2, "stroke-linejoin": "round" }, k.hairFront);
	},
	curly(k) {
		const g = k.hairFront, c = k.C.hair, pts = [[-22, -356, 7], [-24, -368, 8], [-18, -380, 9], [-8, -387, 9], [4, -389, 9], [15, -384, 9], [22, -373, 8], [23, -360, 7], [-12, -372, 6], [2, -376, 6], [13, -370, 6]];
		pts.forEach(([x, y, r]) => sE("circle", { cx: x, cy: y, r, fill: c, stroke: "#141414", "stroke-width": 1.8 }, g));
		pts.forEach(([x, y, r]) => sE("circle", { cx: x, cy: y, r: r - 1.6, fill: c }, g));
	},
};
const SKHAT = {
	cap(k) { sE("path", { d: "M -24 -356 C -26 -386 26 -386 24 -356 Z", fill: skPat(k.o.hatColor || "#7d7d7d", { gap: 10, op: 0.4 }), stroke: PEN, "stroke-width": 2 }, k.hairFront); sE("path", { d: "M -25 -357 Q 6 -347 38 -352 Q 30 -360 -25 -362 Z", fill: "#5a5a5a", stroke: PEN, "stroke-width": 1.8 }, k.hairFront); },
	beanie(k) { sE("path", { d: "M -25 -356 C -27 -394 27 -394 25 -356 Z", fill: skPat(k.o.hatColor || SKOR, { gap: 6, op: 0.35, ang: 90, col: "#6a3008" }), stroke: PEN, "stroke-width": 2 }, k.hairFront); sE("rect", { x: -26, y: -364, width: 52, height: 10, rx: 4, fill: skPat(k.o.hatColor || SKOR, { gap: 4, op: 0.5, ang: 90, col: "#6a3008" }), stroke: PEN, "stroke-width": 1.8 }, k.hairFront); },
	crown(k) { sE("path", { d: "M -16 -388 L -20 -408 L -9 -399 L 0 -414 L 9 -399 L 20 -408 L 16 -388 Q 0 -385 -16 -388 Z", fill: skPat(SKOR, { gap: 8, op: 0.3, col: "#6a3008" }), stroke: PEN, "stroke-width": 1.8, "stroke-linejoin": "round" }, k.hairFront); },
	headphones(k) { sE("path", { d: "M -26 -346 C -30 -402 30 -402 26 -346", fill: "none", stroke: PEN, "stroke-width": 6, "stroke-linecap": "round" }, k.hairFront); sE("path", { d: "M -26 -346 C -30 -402 30 -402 26 -346", fill: "none", stroke: "#777", "stroke-width": 2.4, "stroke-linecap": "round" }, k.hairFront); [-1, 1].forEach((s) => sE("rect", { x: s * 27 - 6, y: -360, width: 12, height: 22, rx: 5, fill: skPat(SKOR, { gap: 8, op: 0.3, col: "#6a3008" }), stroke: PEN, "stroke-width": 1.8 }, k.hairFront)); },
};

// ---------- props ----------
function skProp(kind, g, o = {}, k) {
	if (kind === "ring") { g._ring = true; sE("circle", { cx: 0, cy: -2, r: 6.4, fill: "none", stroke: PEN, "stroke-width": 5.4 }, g); sE("circle", { cx: 0, cy: -2, r: 6.4, fill: "none", stroke: SKOR, "stroke-width": 3.2 }, g); }
	if (kind === "phone") { sE("rect", { x: -7, y: -24, width: 14, height: 25, rx: 3, fill: "#2a2a2a", stroke: PEN, "stroke-width": 1.5 }, g); sE("rect", { x: -5, y: -21, width: 10, height: 17, rx: 1.5, fill: o.color || "#d8d8d8" }, g); }
	if (kind === "mic") { // handheld mic along +x: the fist grips the handle at the origin, the grille points away
		g._mic = true; const m = o.big || 1;
		const h = sE("g", { transform: `scale(${m})` }, g);
		sE("path", { d: "M -14 -2.4 L 12.5 -3.4 L 12.5 3.4 L -14 2.4 Q -16.2 0 -14 -2.4 Z", fill: "#3b3b3b", stroke: PEN, "stroke-width": 1.6, "stroke-linejoin": "round" }, h);
		sE("path", { d: "M -12 -1.3 L 11 -2", stroke: "#8a8a8a", "stroke-width": 1.1, "stroke-linecap": "round", fill: "none" }, h);
		sE("rect", { x: -13.4, y: -2.6, width: 2.6, height: 5.2, fill: SKOR, stroke: PEN, "stroke-width": 1 }, h);
		sE("path", { d: "M 12 -4.4 L 16.5 -5.2 L 16.5 5.2 L 12 4.4 Z", fill: "#6a6a6a", stroke: PEN, "stroke-width": 1.5, "stroke-linejoin": "round" }, h);
		sE("circle", { cx: 24.6, cy: 0, r: 9, fill: skPat("#b9b9b9", { gap: 3.2, op: 0.62, cross: true, col: "#444" }), stroke: PEN, "stroke-width": 1.9 }, h);
		sE("path", { d: "M 19.6 -5.6 Q 23 -8.2 27.4 -7.4", stroke: "#fff", "stroke-width": 1.6, "stroke-linecap": "round", fill: "none", opacity: 0.75 }, h);
	}
	if (kind === "suitcase") { sE("path", { d: "M -8 8 L -8 0 L 8 0 L 8 8", fill: "none", stroke: PEN, "stroke-width": 3 }, g); sE("rect", { x: -26, y: 7, width: 52, height: 38, rx: 5, fill: skPat(o.color || SKOR, { gap: 10, op: 0.32, col: "#6a3008" }), stroke: PEN, "stroke-width": 2 }, g); sE("path", { d: "M -26 22 L 26 22 M -14 7 L -14 45 M 14 7 L 14 45", stroke: PEN2, "stroke-width": 1.2, fill: "none" }, g); }
	if (kind === "boombox") { sE("path", { d: "M -16 6 Q 0 -8 16 6", fill: "none", stroke: PEN, "stroke-width": 3 }, g); sE("rect", { x: -36, y: 4, width: 72, height: 38, rx: 5, fill: skPat("#9a9a9a", { gap: 10, op: 0.4 }), stroke: PEN, "stroke-width": 2 }, g); [-18, 18].forEach((x) => { sE("circle", { cx: x, cy: 23, r: 11, fill: "#efefef", stroke: PEN, "stroke-width": 1.8 }, g); sE("circle", { cx: x, cy: 23, r: 4, fill: SKOR, stroke: PEN, "stroke-width": 1 }, g); }); }
	if (kind === "sign") { sE("path", { d: "M 0 8 L 0 -50", stroke: "#6b5a4a", "stroke-width": 5, "stroke-linecap": "round" }, g); sE("rect", { x: -50, y: -104, width: 100, height: 58, rx: 5, fill: "#FBFAF5", stroke: PEN, "stroke-width": 2 }, g); const t = sE("text", { x: 0, y: -66, "text-anchor": "middle", "font-size": o.size || 28, fill: o.color || PEN, "font-family": "Hand" }, g); t.textContent = o.text || ""; }
	if (kind === "stopsign") { const p = []; for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + (i * Math.PI) / 4; p.push([25 * Math.cos(a), -54 + 25 * Math.sin(a)]); } sE("path", { d: "M 0 6 L 0 -30", stroke: "#777", "stroke-width": 5, "stroke-linecap": "round" }, g); sE("polygon", { points: p.map((q) => q.join(",")).join(" "), fill: skPat(SKOR, { gap: 8, op: 0.3, col: "#6a3008" }), stroke: PEN, "stroke-width": 2 }, g); const t = sE("text", { x: 0, y: -48, "text-anchor": "middle", "font-size": 15, fill: "#fff", stroke: PEN, "stroke-width": 0.6, "paint-order": "stroke", "font-family": "Hand" }, g); t.textContent = "STOP"; }
	if (kind === "flag") { sE("path", { d: "M 0 8 L 0 -64", stroke: "#6b5a4a", "stroke-width": 4, "stroke-linecap": "round" }, g); sE("path", { d: "M 0 -64 L 46 -54 L 0 -40 Z", fill: skPat(o.color || SKOR, { gap: 8, op: 0.3 }), stroke: PEN, "stroke-width": 1.8 }, g); }
	if (kind === "notes") { sE("ellipse", { cx: 6, cy: -6, rx: 7, ry: 5, fill: PEN }, g); sE("path", { d: "M 12 -7 L 12 -32 Q 20 -27 19 -18", fill: "none", stroke: PEN, "stroke-width": 2.6 }, g); }
}

// ---------- keyframe helpers ----------
const skk = (r) => (r._sk ? r._sk : r);
function act(r, t, o) { const k = skk(r); k.keys.push({ t, ...o }); k.keys.sort((a, b) => a.t - b.t); return r; }
function walkTo(r, t0, t1, x1) { const k = skk(r); const last = k.walks.length ? k.walks[k.walks.length - 1].x1 : k.x0; k.walks.push({ t0, t1, x0: last, x1 }); return r; }
function hop(r, t, h = 34) { skk(r).hops.push({ t, h }); return r; }
function jump(r, t0, t1, x1, y1, o = {}) { const k = skk(r); const lastW = k.walks.length ? k.walks[k.walks.length - 1].x1 : k.x0; const prev = k.jumps.length ? k.jumps[k.jumps.length - 1] : null; k.jumps.push({ t0, t1, x0: prev ? prev.x1 : lastW, y0: prev ? prev.y1 : k.y0, x1, y1, h: o.h || 120, float: o.float || 0 }); return r; }
// talk(r, t0, t1) flaps the mouth; pass a voice curve ({fps, v: [0..1 per frame]}) to follow a real recording.
function talk(r, t0, t1, curve) { skk(r).talks.push([t0, t1, curve || null]); return r; }

// ---------- per-frame update ----------
function skHand(A, k, shape, W, ang, t) {
	// ang = direction the hand points (radians, screen space)
	const sg = A.sg, show = shape !== "pocket" && shape !== "hide";
	A.hand.style.display = show ? "" : "none";
	if (!show) return;
	const HS = 1.22, R = (x, y) => vadd(W, vrot([x * HS * sg * -1, y * HS], ang - Math.PI / 2));
	// local hand frame: +y along the fingers, +x toward the thumb side
	const up = -Math.PI / 2;
	let palm = "", fo = "", lines = "";
	const fing = (pts) => { fo += " M " + pts.map((p) => pt(p)).join(" L "); };
	const path = (pts, close = true) => "M " + pts.map((p) => pt(p)).join(" L ") + (close ? " Z" : "");
	const line = (pts) => { lines += " " + path(pts.map(([x, y]) => R(x, y)), false); };
	// closed fist / relaxed hand outlines (local units: wrist at y = 0, fingers toward +y, thumb toward +x)
	const FIST = [[5.6, 0], [7.6, 5], [8.4, 10.5], [7.2, 14.8], [4.4, 17.1], [0.8, 17.8], [-2.8, 17.5], [-5.8, 16.2], [-7.7, 11.5], [-7.3, 4.5], [-5.8, 0]];
	const RELAX = [[5.6, 0], [7.4, 4], [9, 8.5], [8.6, 12.5], [6.6, 14.6], [5.2, 17.8], [2.6, 20.2], [-0.8, 21.2], [-4.2, 20], [-6.6, 17], [-7.6, 11], [-7, 4.5], [-5.8, 0]];
	if (shape === "relax") {
		palm = cr(RELAX.map(([x, y]) => R(x, y)), true);
		line([[2, 15.6], [1.7, 20]]); line([[-1.7, 15.4], [-1.9, 20.6]]); line([[-4.9, 14.8], [-5.4, 18.8]]);
		lines += ` M ${pt(R(6.5, 14))} Q ${pt(R(4.7, 10))} ${pt(R(5.6, 5.8))}`;
	} else if (shape === "fist" || shape === "pinch" || shape === "point" || shape === "thumb" || shape[0] === "n") {
		palm = cr(FIST.map(([x, y]) => R(x, y)), true);
		if (shape === "fist") { line([[3, 17.2], [2.7, 13]]); line([[-0.6, 17.6], [-0.8, 12.8]]); line([[-4, 17], [-4.4, 12.8]]); }
		if (shape !== "thumb") lines += ` M ${pt(R(8.1, 9))} Q ${pt(R(4, 11.8))} ${pt(R(-0.5, 11.3))}`;
		if (shape === "point") fing([R(-3.4, 14.5), R(-3.9, 30.5)]);
		if (shape === "thumb") fo += ` M ${pt(R(5.5, 4))} L ${pt(vadd(R(5.5, 4), [0, -18]))}`;
		if (shape === "pinch") { fing([R(3, 14.5), R(2.4, 25)]); fing([R(7.4, 7), R(4.4, 24.5)]); }
		if (shape[0] === "n") { const n = +shape.slice(1); for (let i = 0; i < n; i++) { const fx = -5 + i * 3.6, b = R(fx, 3), tip = vadd(b, [((i - (n - 1) / 2) * 3.4), -31]); fing([vadd(b, [0, -12]), tip]); } }
	} else if (shape === "open" || shape === "palm") {
		// one outline: thumb, then index -> pinky, fingers close together and slightly fanned
		const spread = shape === "open" ? 1 : 0.35, pts = [];
		const P = (x, y) => pts.push(R(-x, y));
		const fin = (bx, by, a, L, w) => {
			const d = [Math.sin(a), Math.cos(a)], nn = [Math.cos(a), -Math.sin(a)];
			const at = (u, v) => [bx + d[0] * u + nn[0] * v, by + d[1] * u + nn[1] * v];
			P(...at(0, w)); P(...at(L, w));
			for (let j = 1; j < 6; j++) { const th = (Math.PI * j) / 6; P(...at(L + w * Math.sin(th), w * Math.cos(th))); }
			P(...at(L, -w)); P(...at(0, -w));
		};
		P(5.6, 0); P(7.1, 2.6);
		{ // thumb, angled out from the side of the palm
			const ta = shape === "open" ? 0.78 : 0.5, d = [Math.sin(ta), Math.cos(ta)], nn = [Math.cos(ta), -Math.sin(ta)], b0 = [7.3, 6.2], L = 8.8, w = 2.5;
			const at = (u, v) => [b0[0] + d[0] * u + nn[0] * v, b0[1] + d[1] * u + nn[1] * v];
			P(...at(0, w)); P(...at(L, w));
			for (let j = 1; j < 6; j++) { const th = (Math.PI * j) / 6; P(...at(L + w * Math.sin(th), w * Math.cos(th))); }
			P(...at(L, -w)); P(7.4, 11);
		}
		fin(5.1, 13.2, 0.16 * spread, 11, 1.75); P(3.4, 13.1);
		fin(1.7, 13.6, 0.04 * spread, 12.4, 1.75); P(-0.05, 13.4);
		fin(-1.8, 13.4, -0.09 * spread, 11.3, 1.72); P(-3.5, 13.1);
		fin(-5.2, 12.8, -0.24 * spread, 8.8, 1.6);
		P(-7.6, 8); P(-6.6, 2); P(-5.8, 0);
		palm = path(pts);
		lines += ` M ${pt(R(-6.9, 10.2))} Q ${pt(R(-3.6, 8.4))} ${pt(R(-2.6, 4.4))}`;
		if (shape === "palm") lines += ` M ${pt(R(-4.6, 12.2))} Q ${pt(R(0, 10.4))} ${pt(R(5.6, 11.4))}`;
	}
	A.palm.setAttribute("d", palm);
	A.fo.setAttribute("d", fo); A.fi.setAttribute("d", fo); A.fl.setAttribute("d", lines);
}

function skTick(k, t, GTnow, spb) {
	const o = k.o;
	// ---- keyframes ----
	let pose = "rest", prev = "rest", pt0 = -99, mood = "neutral", look = 0, plook = 0, lt0 = -99, turn = 0, pturn = 0, tt0 = -99, lean = 0, plean = 0, le0 = -99, hand = {}, crouch = 0, pcrouch = 0, cr0 = -99, stance = "normal";
	for (const kk of k.keys) {
		if (kk.t > t) break;
		if (kk.pose && kk.pose !== pose) { prev = pose; pose = kk.pose; pt0 = kk.t; }
		if (kk.mood) mood = kk.mood;
		if (kk.look !== undefined && kk.look !== look) { plook = look; look = kk.look; lt0 = kk.t; }
		if (kk.turn !== undefined && kk.turn !== turn) { pturn = turn; turn = kk.turn; tt0 = kk.t; }
		if (kk.lean !== undefined && kk.lean !== lean) { plean = lean; lean = kk.lean; le0 = kk.t; }
		if (kk.crouch !== undefined && kk.crouch !== crouch) { pcrouch = crouch; crouch = kk.crouch; cr0 = kk.t; }
		if (kk.hand !== undefined) hand = { ...hand, ...kk.hand };
		if (kk.stance) stance = kk.stance;
	}
	const pb = skb(skc((t - pt0) / 0.34));
	const M = SKMOOD[mood] || SKMOOD.neutral;
	// every channel eases from wherever it is when a new key arrives, so quick keys never jump
	const chanF = (get, dur) => { let from = 0, tgt = 0, tk = -99; for (const kk of k.keys) { if (kk.t > t) break; const v = get(kk); if (v === undefined || v === tgt) continue; from = from + (tgt - from) * ske(skc((kk.t - tk) / dur)); tgt = v; tk = kk.t; } return from + (tgt - from) * ske(skc((t - tk) / dur)); };
	const chan = (nm, dur) => chanF((kk) => kk[nm], dur);
	let lk = chan("look", 0.3), tn = chan("turn", 0.35), ln = chan("lean", 0.4), cro = chan("crouch", 0.25);
	const moodTilt = chanF((kk) => (kk.mood ? ((SKMOOD[kk.mood] || {}).tilt || 0) + (kk.mood === "confused" ? 7 : 0) + (kk.mood === "thinking" ? -5 : 0) : undefined), 0.3);
	// ---- walking: speeds up and slows down smoothly; ww fades the gait in and out ----
	let dx = 0, walking = false, wdir = 0, wph = 0, ww = 0, wt0 = 0;
	for (const w of k.walks) {
		if (t >= w.t1) dx = w.x1 - k.x0;
		else if (t >= w.t0) {
			const T = w.t1 - w.t0, tau = t - w.t0, a = Math.min(0.3, T / 3), vmax = 1 / (T - a);
			const p = tau < a ? (vmax * tau * tau) / (2 * a) : tau < T - a ? vmax * (a / 2 + tau - a) : 1 - (vmax * (T - tau) * (T - tau)) / (2 * a);
			dx = w.x0 - k.x0 + (w.x1 - w.x0) * p; walking = true; wdir = Math.sign(w.x1 - w.x0) || 1; wt0 = w.t0;
			wph = (Math.abs(w.x1 - w.x0) * p) / k.s / 118;
			ww = ske(skc(Math.min(tau, T - tau) / 0.22));
			break;
		} else break;
	}
	if (walking) { const q = ske(skc((t - wt0) / 0.25)); tn = tn + (0.85 * wdir - tn) * q; lk = lk + (0.3 * wdir - lk) * q; }
	else { let le = null, ld = 0; for (const w of k.walks) if (t >= w.t1) { le = w.t1; ld = Math.sign(w.x1 - w.x0); } if (le !== null && t - le < 0.45) { const q = ske((t - le) / 0.45); tn = 0.85 * ld * (1 - q) + tn * q; lk = 0.3 * ld * (1 - q) + lk * q; } }
	// ---- jumps (arc) and hops ----
	let jy = 0, air = 0, jdx = null, jdy = 0, armsOut = 0;
	for (const j of k.jumps) {
		if (t >= j.t1) { jdx = j.x1 - k.x0; jdy = j.y1 - k.y0; }
		else if (t >= j.t0 - 0.3) {
			if (t < j.t0) { cro = Math.max(cro, 0.55 * ske(skc((t - (j.t0 - 0.3)) / 0.3))); jdx = j.x0 - k.x0; jdy = j.y0 - k.y0; }
			else { const p = (t - j.t0) / (j.t1 - j.t0); jdx = j.x0 - k.x0 + (j.x1 - j.x0) * p; jdy = j.y0 - k.y0 + (j.y1 - j.y0) * p; jy = -j.h * Math.sin(Math.PI * p) / k.s; air = Math.sin(Math.PI * Math.min(1, p * 1.4)); armsOut = Math.sin(Math.PI * p); tn = Math.sign(j.x1 - j.x0) * 0.6 || tn; }
			break;
		} else break;
		const since = t - j.t1; if (since >= 0 && since < 0.35) cro = Math.max(cro, 0.6 * Math.sin(Math.PI * (1 - since / 0.35) * 0.5));
	}
	if (jdx !== null) dx = jdx;
	for (const h of k.hops) { const p = (t - h.t) / 0.5; if (p >= -0.25 && p < 0) cro = Math.max(cro, 0.3 * ske((p + 0.25) / 0.25)); if (p >= 0 && p <= 1) { jy += (-h.h * Math.sin(Math.PI * p)) / 1; air = Math.max(air, Math.sin(Math.PI * p)); } if (p > 1 && p < 1.4) cro = Math.max(cro, 0.25 * Math.sin(Math.PI * (p - 1) / 0.4)); }
	// ---- talking ----
	let open = 0, talking = false;
	for (const [a, b, cv] of k.talks) if (t >= a && t <= b) {
		talking = true;
		if (cv) { const f = (t - a) * cv.fps, i = Math.floor(f), w = f - i, v0 = cv.v[i] || 0, v1 = cv.v[i + 1] || 0; open = Math.max(open, Math.min(1, (v0 + (v1 - v0) * w) * 1.05)); continue; }
		const ramp = Math.min(1, (t - a) / 0.08, (b - t) / 0.08); const u = t + k.sd * 0.37; let v = 0.5 + 0.5 * Math.sin(2 * Math.PI * 4.6 * u + 2.1 * Math.sin(2 * Math.PI * 0.8 * u)); v = Math.pow(v, 1.4) * (0.7 + 0.3 * Math.sin(2 * Math.PI * 1.6 * u)); open = ramp * (0.1 + 0.9 * v);
	}
	// talk weight: gestures, head bobs and brows fade in and out instead of switching on and off
	let tw = 0;
	for (const [a, b] of k.talks) { if (t < a || t > b + 0.3) continue; tw = Math.max(tw, Math.min(ske(skc((t - a) / 0.3)), ske(skc((b + 0.3 - t) / 0.3)))); }
	// ---- pose blending: each change starts from wherever the arms are right now ----
	const Bof = (tt) => (GTnow - t + tt) / spb + (k.sd % 10) * 0.013;
	const B = Bof(t);
	const armTarget = (name, side, tt) => {
		if (name === "dance") {
			const bb = Bof(tt), w = 0.5 - 0.5 * Math.cos(Math.PI * bb), A0 = SKPOSE.danceA[side], A1 = SKPOSE.danceB[side];
			return { a: A0.a + (A1.a - A0.a) * w, b: A0.b + (A1.b - A0.b) * w + 10 * Math.sin(2 * Math.PI * bb), us: (A0.us || 1) + ((A1.us || 1) - (A0.us || 1)) * w, fs: (A0.fs || 1) + ((A1.fs || 1) - (A0.fs || 1)) * w, h: "fist", sh: 0 };
		}
		const P0 = SKPOSE[name] || SKPOSE.rest, q = P0[side];
		const r = { a: q.a, b: q.b, us: q.us || 1, fs: q.fs || 1, h: q.h, sh: P0.shrug || 0 };
		if ((name === "wave" && side === "R") || (name === "waveL" && side === "L") || name === "waveBoth") { r.b += 16 * Math.sin(2 * Math.PI * 2.2 * tt + (side === "L" ? 1 : 0)); r.a += 3 * Math.sin(2 * Math.PI * 2.2 * tt); }
		if (name === "cheer") r.a += 6 * Math.sin(2 * Math.PI * 2 * tt + (side === "L" ? 0 : 1.2));
		return r;
	};
	const mixArm = (x, y, p) => ({ a: x.a + (y.a - x.a) * p, b: x.b + (y.b - x.b) * p, us: x.us + (y.us - x.us) * p, fs: x.fs + (y.fs - x.fs) * p, sh: x.sh + (y.sh - x.sh) * p, h: p > 0.5 ? y.h : x.h });
	const hist = [];
	{ let nm = "rest"; for (const kk of k.keys) { if (kk.t > t) break; if (kk.pose && kk.pose !== nm) { hist.push([kk.t, kk.pose, nm]); nm = kk.pose; } } }
	const armNow = (side) => {
		let from = armTarget("rest", side, -99), name = "rest", tk = -99;
		for (const [tt, nm] of hist) { from = mixArm(from, armTarget(name, side, tt), skb(skc((tt - tk) / 0.34))); name = nm; tk = tt; }
		return mixArm(from, armTarget(name, side, t), skb(skc((t - tk) / 0.34)));
	};
	const lastH = hist.length ? hist[hist.length - 1] : null, pLin = lastH ? skc((t - lastH[0]) / 0.34) : 1;
	const wOf = (nm) => (lastH ? (lastH[1] === nm ? pLin : 0) + (lastH[2] === nm ? 1 - pLin : 0) : nm === "rest" ? 1 : 0);
	const dw = wOf("dance");
	const danceY = -8 * Math.abs(Math.sin(Math.PI * B)) * dw;
	const armS = { L: armNow("L"), R: armNow("R") };
	const shrug = armS.R.sh;
	// ---- body ----
	const breathe = Math.sin((2 * Math.PI * t) / 3.6 + k.sd);
	const sway = (1 - ww) * 1.4 * Math.sin((2 * Math.PI * t) / 5.3 + k.sd * 0.7);
	const bob = ww * (-3 * Math.abs(Math.cos(Math.PI * 2 * wph)) + 1.5);
	const pel = [sway + (walking ? 0 : 0), SKB.pel + cro * 64 + bob + danceY * 0.6 + tw * 0.8 * Math.sin(2 * Math.PI * 1.3 * t)];
	ln += ww * 3 * wdir;
	ln += air ? 0 : 0;
	k.upG.setAttribute("transform", `translate(${r1(pel[0])} ${r1(pel[1] - SKB.dp)}) rotate(${r1(ln)} 0 ${SKB.dp}) translate(0 ${r1(breathe * 0.6)})`);
	// head
	const tilt = tw * 2.6 * Math.sin(2 * Math.PI * 0.9 * t + k.sd) + (1 - tw) * 1.2 * Math.sin((2 * Math.PI * t) / 4.1 + k.sd) + dw * 5 * Math.sin(Math.PI * B) + moodTilt;
	const nod = tw * 1.4 * Math.max(0, Math.sin(2 * Math.PI * 1.7 * t + k.sd));
	const htf = `rotate(${r1(tilt)} 0 ${SKB.neck}) translate(0 ${r1(nod - shrug * 4)})`;
	k.head.setAttribute("transform", htf); k.hairBack.setAttribute("transform", htf);
	skFace(k, t, M, lk + (M.look || 0), tn, open, tw);
	if (k.hairTick) k.hairTick(t, 1.2 + ww * 1.5 + air * 3, ww * wdir * 0.4 + air * 0.6 * (tn || 0));
	// scarf tail
	if (k.scarfTail) {
		const sw = 2.5 * Math.sin(2 * Math.PI * 0.6 * t + k.sd) + ww * -6 * wdir + air * -10 * (tn || 0) - ln * 0.8;
		const lift = air * 22 + ww * 6;
		const p0 = [15, -300], p1 = [19 + sw * 0.3, -270], p2 = [21 + sw * 0.7, -242 - lift * 0.3], p3 = [22 + sw, -214 - lift * 0.6 - cro * 6];
		const ws = [8, 8.6, 9, 8.6], P4 = [p0, p1, p2, p3];
		const Lp = P4.map((p, i) => vadd(p, [-ws[i], 0])), Rp = P4.slice().reverse().map((p, i) => vadd(p, [ws[3 - i], 0]));
		k.scarfTail.setAttribute("d", cr([...Lp, ...Rp], true));
		let fr = ""; for (let i = -3; i <= 3; i++) { const b2 = vadd(p3, [i * 2.6, 0]); fr += ` M ${pt(b2)} L ${pt(vadd(b2, [i * 0.4 + sw * 0.15, 9]))}`; }
		fr += ` M ${pt(vadd(p0, [-2, 6]))} Q ${pt(vadd(p1, [-3, 0]))} ${pt(vadd(p2, [-4, 4]))} M ${pt(vadd(p1, [3, 6]))} Q ${pt(vadd(p2, [3, 0]))} ${pt(vadd(p3, [2, -6]))}`;
		k.fringe.setAttribute("d", fr);
	}
	// ---- arms ----
	const ph = 2 * Math.PI * wph;
	k.arms.forEach((A) => {
		const side = A.side, sg = A.sg;
		const st = armS[side];
		let ang1 = st.a, ang2 = st.b;
		const us = st.us, fs = st.fs;
		let hs = st.h;
		if (hand[side]) hs = hand[side];
		const swingW = ww * (wOf("rest") + (side === "L" ? wOf("carry") + wOf("pocketR") : wOf("pocketL")));
		if (swingW > 0) { const s2 = 17 * Math.cos(ph + (side === "L" ? 0 : Math.PI)) * wdir * sg * swingW; ang1 += s2; ang2 += s2 * 1.25 + 8 * swingW; }
		if (armsOut > 0 && (pose === "rest" || pose === "fly")) { ang1 += (110 - ang1) * armsOut; ang2 += (140 - ang2) * armsOut; if (hs === "relax") hs = "open"; }
		const gw = side === "R" ? tw * wOf("rest") * (1 - ww) : 0;
		if (gw > 0) { ang1 += gw * (6 + 4 * Math.sin(2 * Math.PI * 0.7 * t)); ang2 += gw * (30 + 14 * Math.sin(2 * Math.PI * 1.1 * t + 1)); if (hs === "relax" && gw > 0.5) hs = "palm"; }
		const S = [sg * SKB.sh[0], SKB.sh[1] - shrug * 6 + breathe * -0.4];
		const d1 = [sg * Math.sin(ang1 * D2R), Math.cos(ang1 * D2R)], d2 = [sg * Math.sin(ang2 * D2R), Math.cos(ang2 * D2R)];
		const E = vadd(S, vmul(d1, SKB.upper * us)), W = vadd(E, vmul(d2, SKB.fore * fs));
		const Wc = vadd(W, vmul(d2, -8));
		const start = vadd(S, vmul(d1, -3));
		const inPocket = hs === "pocket";
		const sleeveEnd = inPocket ? vadd(W, vmul(d2, 4)) : Wc;
		const mU = vadd(vlerp(S, E, 0.5), vmul(vperp(d1), sg * -1));
		const tb = tube([start, S, mU, E, sleeveEnd], [13.6, 14.2, 13.8, 12.8, inPocket ? 11.6 : 11.8], { flat: inPocket, startCap: o.outfit !== "tee" });
		A.sf.setAttribute("d", tb.fill); A.sl.setAttribute("d", tb.line); if (A.ss) A.ss.setAttribute("d", tb.shade);
		// cuff
		if (!inPocket && o.cuffs !== false && o.outfit !== "tee") { const c1 = vadd(Wc, vmul(d2, -3)), c2 = vadd(W, vmul(d2, 1)); const cu = tube([c1, c2], [9.8, 9.3], { flat: true }); A.cuff.setAttribute("d", cu.fill); let rb = ""; for (let i = -2; i <= 2; i++) { const pp = vadd(vlerp(c1, c2, 0.5), vmul(vperp(d2), i * 3.6)); rb += ` M ${pt(vadd(pp, vmul(d2, -4)))} L ${pt(vadd(pp, vmul(d2, 4)))}`; } A.rib.setAttribute("d", rb); }
		else { A.cuff.setAttribute("d", ""); A.rib.setAttribute("d", ""); }
		// forearm skin for t-shirts
		if (o.outfit === "tee") {
			const elbowCut = vlerp(S, E, 0.55);
			const tb2 = tube([start, S, elbowCut], [15, 15, 13.5]);
			A.sf.setAttribute("d", tb2.fill); A.sl.setAttribute("d", tb2.line); if (A.ss) A.ss.setAttribute("d", tb2.shade);
			const arm = tube([vlerp(S, E, 0.45), E, W], [8, 7.2, 6.2]);
			A.skin.setAttribute("d", arm.fill);
		}
		// creases at a bent elbow, bunching near the cuff
		let cd = "";
		const bend = Math.abs(ang2 - ang1);
		const fr1 = boneFrame(S, E), fr2 = boneFrame(E, W);
		if (bend > 25) { const inner = Math.sign((d1[0] * d2[1] - d1[1] * d2[0])) || 1; const ip = vadd(E, vmul(vnorm(vadd(fr1.n, fr2.n)), inner * 9)); cd += ` M ${pt(ip)} Q ${pt(vadd(ip, vmul(fr1.d, -9)))} ${pt(vadd(ip, vadd(vmul(fr1.d, -14), vmul(fr1.n, inner * -4))))}`; cd += ` M ${pt(ip)} Q ${pt(vadd(ip, vmul(fr2.d, 8)))} ${pt(vadd(ip, vadd(vmul(fr2.d, 13), vmul(fr2.n, inner * -4))))}`; }
		if (o.outfit !== "tee") { const q = vlerp(E, Wc, 0.62); cd += ` M ${pt(vadd(q, vmul(fr2.n, -10)))} Q ${pt(vadd(q, vmul(fr2.d, 3)))} ${pt(vadd(q, vmul(fr2.n, 9)))}`; const q2 = vlerp(E, Wc, 0.8); cd += ` M ${pt(vadd(q2, vmul(fr2.n, -9)))} Q ${pt(vadd(q2, vmul(fr2.d, -2)))} ${pt(vadd(q2, vmul(fr2.n, 10)))}`; const q3 = vlerp(S, E, 0.35); cd += ` M ${pt(vadd(q3, vmul(fr1.n, sg * 8)))} Q ${pt(vadd(q3, vmul(fr1.d, 6)))} ${pt(vadd(q3, vmul(fr1.n, sg * 14)))}`; }
		A.sd.setAttribute("d", cd);
		// hand
		let hang = Math.atan2(d2[1], d2[0]);
		if (hs && (hs[0] === "n" || hs === "thumb")) hang = -Math.PI / 2;
		skHand(A, k, hs || "relax", W, hang, t);
		if (A.prop._ring) A.prop.style.display = hs === "pinch" ? "" : "none";
		if (A.prop._mic) {
			const F = vadd(W, vmul(d2, 10 * 1.22)), fxm = tn * 7 + lk * 2.2;
			const aim = Math.atan2(-324 - F[1], fxm * 1.05 + 1 - F[0]), up = -Math.PI / 2 - 0.25 * A.sg;
			const wm = wOf("mic"), ang = up + (((aim - up + 3 * Math.PI) % (2 * Math.PI)) - Math.PI) * wm;
			A.prop.setAttribute("transform", `translate(${r1(F[0])} ${r1(F[1])}) rotate(${r1((ang * 180) / Math.PI)})`);
		} else {
			const po = hs === "pinch" ? 31 : 16;
			A.prop.setAttribute("transform", `translate(${r1(W[0] + d2[0] * po)} ${r1(W[1] + d2[1] * po)})`);
		}
		A._W = W; A._d2 = d2;
	});
	// ---- legs (IK, feet planted) ----
	const flip = 1;
	k.legs.forEach((L) => {
		const side = L.side;
		const H = [pel[0] + side * SKB.hip * (1 - 0.35 * Math.abs(tn)), pel[1]];
		let F;
		if (stance === "wide") F = [side * 30, 0]; else if (stance === "cross") F = side < 0 ? [10, 0] : [24, 0]; else F = [side * 22, 0];
		// toeX: sign = which way the shoe points, size = how side-on it is (passes through 0 while turning)
		const at = Math.abs(tn), kt = ske(skc((at - 0.2) / 0.6));
		let toeX = side * 0.62 * (1 - kt) + (Math.sign(tn) || side) * (0.62 + 0.38 * at) * kt;
		F = [F[0] * (1 - 0.5 * at), F[1]];
		let lift = 0;
		if (walking && ww > 0) {
			const u = (((wph + (side > 0 ? 0.5 : 0)) % 1) + 1) % 1, stride = 54;
			let fx, fy = 0;
			if (u < 0.5) fx = stride / 2 - stride * (u / 0.5); else { const v = (u - 0.5) / 0.5; fx = -stride / 2 + stride * ske(v); fy = -16 * Math.sin(Math.PI * v); }
			F = vlerp(F, [side * 6 + fx * wdir, fy], ww); toeX = toeX + (wdir - toeX) * ww;
		}
		if (air > 0) { F = vlerp(F, [side * 12 + (tn || 0) * 6, -60], air); }
		if (dw > 0) F = [F[0], F[1] - 6 * dw * Math.max(0, Math.sin(Math.PI * B + (side > 0 ? 0 : Math.PI / 2)))];
		const toeDir = Math.sign(toeX) || side, fw = Math.abs(toeX);
		const Aa = [F[0], F[1] - SKB.ank];
		// two-bone IK, knee bends outward (standing) or forward (walking)
		const dv = vsub(Aa, H); let d = vlen(dv); const Lmax = SKB.thigh + SKB.shin - 0.8; if (d > Lmax) d = Lmax;
		const u0 = vnorm(dv), ca = skc((SKB.thigh * SKB.thigh + d * d - SKB.shin * SKB.shin) / (2 * SKB.thigh * d), -1, 1), aa = Math.acos(ca);
		const bendS = skc(toeX * 1.6, -1, 1);
		const K1 = vadd(H, vmul(vrot(u0, aa), SKB.thigh)), K2 = vadd(H, vmul(vrot(u0, -aa), SKB.thigh));
		const K = vadd(H, vmul(vrot(u0, aa * bendS * (Math.sign(K1[0] - K2[0]) || 1)), SKB.thigh));
		const Af = vadd(K, vmul(vnorm(vsub(Aa, K)), SKB.shin));
		const top = vadd(H, [0, -14]);
		const hem = vadd(Af, vmul(vnorm(vsub(Af, K)), -3));
		const W0 = o.baggy || 1;
		const mth = vadd(vlerp(H, K, 0.5), vmul(vperp(vnorm(vsub(K, H))), side * 1.0)), msh = vlerp(K, hem, 0.55), nh = vlerp(K, hem, 0.84);
		const tb = tube([top, H, mth, K, msh, nh, hem], [21 * W0, 21 * W0, 21.5 * W0, 19 * W0, 19.6 * W0, 21.6 * W0, 20.4 * W0], { flat: true });
		L.pf.setAttribute("d", tb.fill); L.pl.setAttribute("d", tb.line); if (L.ps) L.ps.setAttribute("d", tb.shade);
		// creases: knee, stacking at the hem, a long fold on the thigh
		const f1 = boneFrame(H, K), f2 = boneFrame(K, Af);
		let pd = "";
		const kn = vlerp(H, K, 0.92);
		pd += ` M ${pt(vadd(kn, vmul(f1.n, -8)))} Q ${pt(vadd(kn, vmul(f1.d, 5)))} ${pt(vadd(kn, vmul(f1.n, 6)))}`;
		const st1 = vlerp(K, hem, 0.72), st2 = vlerp(K, hem, 0.86);
		pd += ` M ${pt(vadd(st1, vmul(f2.n, -14)))} Q ${pt(vadd(st1, vmul(f2.d, 5)))} ${pt(vadd(st1, vmul(f2.n, 4)))}`;
		pd += ` M ${pt(vadd(st2, vmul(f2.n, 2)))} Q ${pt(vadd(st2, vmul(f2.d, 4)))} ${pt(vadd(st2, vmul(f2.n, 15)))}`;
		const th = vlerp(H, K, 0.2);
		pd += ` M ${pt(vadd(th, vmul(f1.n, side * 4)))} Q ${pt(vadd(vlerp(H, K, 0.55), vmul(f1.n, side * 7)))} ${pt(vadd(vlerp(H, K, 0.85), vmul(f1.n, side * 3)))}`;
		L.pd.setAttribute("d", pd);
		if (L.cargo) { const c = (u, v) => onBone(H, K, 21 * W0, 19 * W0, u, v * (f1.n[0] * side > 0 ? 1 : -1)); L.cargo.setAttribute("d", skPoly([c(0.42, 0.25), c(0.42, 1.05), c(0.86, 1.08), c(0.86, 0.28)])); L.flap.setAttribute("d", skPoly([c(0.38, 0.2), c(0.38, 1.1), c(0.5, 1.12), c(0.5, 0.22)])); }
		if (L.rip) { const c = vlerp(H, K, 0.95); const pts = [[-7, -3], [-3, -6], [0, -3], [4, -7], [7, -2], [5, 3], [1, 5], [-4, 3]].map(([x, y]) => vadd(c, [x, y])); L.rip.setAttribute("d", skPoly(pts)); L.threads.setAttribute("d", `M ${pt(vadd(c, [-6, -1]))} L ${pt(vadd(c, [6, -1]))} M ${pt(vadd(c, [-5, 2]))} L ${pt(vadd(c, [5, 2]))}`); }
		// shoe at the ankle
		const toeDn = walking ? 18 * Math.sign(wdir) * skc(-F[1] / 10) : 0;
		L.shoe.setAttribute("transform", `translate(${r1(Af[0])} ${r1(Af[1])}) rotate(${r1(toeDn)}) scale(${r1(toeDir * fw * 112) / 100} 1.12)`);
		if (!L._shoe) { L._shoe = true; skShoe(L, k); }
		L._K = K; L._A = Af;
	});
	// draw order: crossing / walking leg in front
	const [l0, l1] = k.legs;
	if (stance === "cross" && !walking) { if (l0.g.nextSibling !== null) l0.g.parentNode.appendChild(l0.g); }
	// ---- whole body ----
	const sq = air > 0 ? -0.03 * air : 0;
	k.rig.setAttribute("transform", `translate(0 ${r1(jy)})`);
	const fl = k.flip || 1;
	k.mv.setAttribute("transform", `translate(${r1(k.x0 + dx)} ${r1(k.y0 + jdy)}) scale(${r1(k.s * fl * 1000) / 1000} ${r1(k.s * 1000) / 1000})`);
	k.shadow.setAttribute("rx", r1(58 * (1 - 0.35 * skc(-jy / 120))));
	k.shadow.setAttribute("opacity", r1(1 - 0.5 * skc(-jy / 120)));
}
function skShoe(L, k) {
	// chunky sneaker in side view: ankle at 0,0, toe along +x, sole on the ground at y = ankle height
	const g = SKB.ank, hi = k.o.highTops;
	L.sole.setAttribute("d", `M -14 ${g - 7} L 44 ${g - 7} Q 51 ${g - 5} 49 ${g + 1} L -14 ${g + 1} Q -18 ${g - 3} -14 ${g - 7} Z`);
	L.upper.setAttribute("d", hi ? `M -13 ${g - 7} L -12 -17 Q -1 -21 9 -17 L 11 -6 Q 28 -8 40 -3 Q 48 ${g - 8} 45 ${g - 7} Z` : `M -13 ${g - 7} L -12 -7 Q -1 -10 10 -7 Q 28 -8 40 -3 Q 48 ${g - 8} 45 ${g - 7} Z`);
	L.toe.setAttribute("d", `M 30 ${g - 7} Q 32 -4 40 -3 Q 48 ${g - 9} 45 ${g - 7} Z`);
	L.lace.setAttribute("d", hi ? "M 1 -14 L 10 -12 M 3 -10 L 14 -8 M 7 -6 L 19 -4.5 M -11 -10 L 9 -11" : "M 8 -7 L 15 -6 M 12 -5 L 21 -4 M -10 0 L 38 1");
}
// ---------- face ----------
function skFace(k, t, M, lk, tn, open, talking) {
	const fx = tn * 7 + lk * 2.2, o = k.o;
	// face outline with a slight 3/4 turn
	const j = tn * 4.5;
	const face = [[-21, -366], [-22.5, -352], [-21.5, -340], [-17.5 + j * 0.4, -330], [-8 + j, -321.5], [0 + j, -320], [8 + j, -321.5], [17.5 + j * 0.4, -330], [21.5, -340], [22.5, -352], [21, -366], [14, -380], [0, -383], [-14, -380]];
	k.face.setAttribute("d", cr(face, true));
	if (k.faceShade) { const sx = tn > 0 ? -1 : 1, base = [[21, -362], [22.5, -352], [21.5, -340], [17.5 + j * 0.4, -330], [8 + j, -321.5], [12 + j, -327], [16, -336], [17.5, -348], [17, -360]]; k.faceShade.setAttribute("d", cr(base.map(([x, y]) => [x * sx, y]), true)); }
	// ears
	const ear = (s, show) => (show <= 0.05 ? "" : `M ${r1(s * 21.5)} -352 C ${r1(s * (21.5 + 6 * show))} -356 ${r1(s * (21.5 + 7 * show))} -342 ${r1(s * 21)} -336 Z`);
	k.earL.setAttribute("d", ear(-1, 1 - Math.max(0, -tn) * 0.9)); k.earR.setAttribute("d", ear(1, 1 - Math.max(0, tn) * 0.9));
	k.earL.setAttribute("transform", `translate(${r1(Math.max(0, tn) * 3)} 0)`); k.earR.setAttribute("transform", `translate(${r1(Math.min(0, tn) * 3)} 0)`);
	// eyes
	const per = 3.1 + (k.sd % 7) * 0.31, bp = (t + (k.sd % 13) * 0.23) % per;
	const blink = bp < 0.14 ? Math.sin((Math.PI * bp) / 0.14) : 0;
	const kind = M.eye;
	k.eyes.forEach((e) => {
		const near = e.side * tn > 0 ? 1 : 0;
		const ex = e.side * 9.6 * (1 - 0.18 * Math.abs(tn) * (near ? 0 : 1)) + fx, ey = -348;
		const w = 5.4 * (1 - (near ? 0 : 0.22 * Math.abs(tn)));
		let openA = kind === "wide" ? 4.2 : kind === "half" ? 2.2 : 3.2;
		openA *= 1 - blink;
		const ix = ex + lk * 1.9, iy = ey + (kind === "half" ? 0.8 : 0.2);
		if (kind === "smile" && blink < 0.5) {
			e.white.setAttribute("d", ""); e.iris.style.display = "none"; e.glint.style.display = "none";
			e.lid.setAttribute("d", `M ${r1(ex - w)} ${ey + 1} Q ${r1(ex)} ${ey - 4.5} ${r1(ex + w)} ${ey + 1}`);
			e.low.setAttribute("d", `M ${r1(ex - w * 0.6)} ${ey + 4} Q ${r1(ex)} ${ey + 5} ${r1(ex + w * 0.6)} ${ey + 4}`);
			return;
		}
		const top = ey - openA, bot = ey + openA * 0.75;
		e.white.setAttribute("d", `M ${r1(ex - w)} ${ey} Q ${r1(ex - w * 0.2)} ${r1(top - 1)} ${r1(ex + w)} ${r1(ey - 0.6)} Q ${r1(ex)} ${r1(bot + 0.6)} ${r1(ex - w)} ${ey} Z`);
		const showI = openA > 0.6;
		e.iris.style.display = showI ? "" : "none"; e.glint.style.display = showI ? "" : "none";
		e.iris.setAttribute("cx", r1(ix)); e.iris.setAttribute("cy", r1(iy)); e.iris.setAttribute("r", r1(Math.min(3.5, 1.2 + openA * 0.75)));
		e.glint.setAttribute("cx", r1(ix - 1.2)); e.glint.setAttribute("cy", r1(iy - 1.3));
		// upper lid: thick, with a little flick at the outer corner
		const oc = e.side;
		const curve = `Q ${r1(ex - w * 0.2)} ${r1(top - 1.6)} ${r1(ex + w * 1.05)} ${r1(ey - 0.8)}`;
		e.lid.setAttribute("d", oc > 0 ? `M ${r1(ex - w * 1.05)} ${r1(ey + 0.4)} ${curve} L ${r1(ex + w * 1.3)} ${r1(ey - 2)}` : `M ${r1(ex - w * 1.3)} ${r1(ey - 1.6)} L ${r1(ex - w * 1.05)} ${r1(ey + 0.4)} ${curve}`);
		e.low.setAttribute("d", `M ${r1(ex - w * 0.7)} ${r1(bot + 0.8)} Q ${r1(ex)} ${r1(bot + 1.8)} ${r1(ex + w * 0.75)} ${r1(bot + 0.4)}`);
		// clip the iris to the eye opening
		if (!e.clip) { const id = "skc" + Math.random().toString(36).slice(2, 9); const cp = sE("clipPath", { id }, skDefs || document.querySelector("svg defs")); e.clipP = sE("path", {}, cp); e.iris.setAttribute("clip-path", `url(#${id})`); e.clip = true; }
		e.clipP.setAttribute("d", e.white.getAttribute("d"));
	});
	// brows
	const raise = (M.brow || 0) + talking * 1.2 * Math.max(0, Math.sin(2 * Math.PI * 0.8 * t + k.sd));
	k.brows.forEach((b, i) => {
		const s = i ? 1 : -1, bx = s * 10 + fx, by = -357.5 - raise - (M.asym && s > 0 ? M.asym : 0), inner = M.inner || 0;
		const ix = bx - s * 6, ox = bx + s * 6.5;
		b.setAttribute("d", `M ${r1(ix)} ${r1(by + 0.8 - inner)} Q ${r1(bx)} ${r1(by - 2.4)} ${r1(ox)} ${r1(by + 0.6)} Q ${r1(bx)} ${r1(by - 0.6)} ${r1(ix)} ${r1(by + 2.4 - inner)} Z`);
	});
	// nose
	const nx = fx * 1.15 + 0.5;
	k.nose.setAttribute("d", `M ${r1(nx + 1.5)} -346 Q ${r1(nx + 2.8 + tn * 2)} -340 ${r1(nx + 2.4 + tn * 2)} -337.5 Q ${r1(nx)} -336 ${r1(nx - 2.6)} -337.5`);
	// mouth
	const mx = fx * 1.05, my = -329.5;
	let mk = M.mouth;
	if (open > 0.08) {
		const w = 6 + 2.5 * open, h = 1.5 + 6.5 * open;
		k.mouth.setAttribute("d", `M ${r1(mx - w)} ${my} Q ${r1(mx)} ${r1(my - 1.2)} ${r1(mx + w)} ${my} Q ${r1(mx + w * 0.8)} ${r1(my + h)} ${r1(mx)} ${r1(my + h + 0.8)} Q ${r1(mx - w * 0.8)} ${r1(my + h)} ${r1(mx - w)} ${my} Z`);
		k.mouth.setAttribute("fill", "#3a2626");
		k.teeth.setAttribute("d", h > 3 ? `M ${r1(mx - w * 0.82)} ${r1(my + 0.3)} Q ${r1(mx)} ${r1(my - 0.6)} ${r1(mx + w * 0.82)} ${r1(my + 0.3)} L ${r1(mx + w * 0.7)} ${r1(my + 2.6)} Q ${r1(mx)} ${r1(my + 3.2)} ${r1(mx - w * 0.7)} ${r1(my + 2.6)} Z` : "");
		k.lip.setAttribute("d", `M ${r1(mx - 3)} ${r1(my + h + 4)} Q ${r1(mx)} ${r1(my + h + 5)} ${r1(mx + 3)} ${r1(my + h + 4)}`);
		return;
	}
	k.teeth.setAttribute("d", ""); k.lip.setAttribute("d", "");
	if (mk === "grin") {
		k.mouth.setAttribute("d", `M ${r1(mx - 9)} ${r1(my - 1.5)} Q ${r1(mx)} ${r1(my + 0.5)} ${r1(mx + 9)} ${r1(my - 1.5)} Q ${r1(mx + 6)} ${r1(my + 7)} ${r1(mx)} ${r1(my + 7.5)} Q ${r1(mx - 6)} ${r1(my + 7)} ${r1(mx - 9)} ${r1(my - 1.5)} Z`);
		k.mouth.setAttribute("fill", "#3a2626");
		k.teeth.setAttribute("d", `M ${r1(mx - 8)} ${r1(my - 1)} Q ${r1(mx)} ${r1(my + 0.6)} ${r1(mx + 8)} ${r1(my - 1)} L ${r1(mx + 6.5)} ${r1(my + 2.4)} Q ${r1(mx)} ${r1(my + 3.4)} ${r1(mx - 6.5)} ${r1(my + 2.4)} Z`);
		k.lip.setAttribute("d", `M ${r1(mx - 3)} ${r1(my + 10.5)} Q ${r1(mx)} ${r1(my + 11.5)} ${r1(mx + 3)} ${r1(my + 10.5)} M ${r1(mx - 11)} ${r1(my - 3.5)} Q ${r1(mx - 9.5)} ${r1(my - 1.5)} ${r1(mx - 10)} ${r1(my + 0.5)} M ${r1(mx + 11)} ${r1(my - 3.5)} Q ${r1(mx + 9.5)} ${r1(my - 1.5)} ${r1(mx + 10)} ${r1(my + 0.5)}`);
		return;
	}
	k.mouth.setAttribute("fill", "none");
	const shapes = {
		flat: `M ${r1(mx - 5)} ${my + 0.6} Q ${r1(mx)} ${my + 1.2} ${r1(mx + 5)} ${my + 0.2}`,
		smile: `M ${r1(mx - 6.5)} ${my - 0.8} Q ${r1(mx)} ${my + 3.6} ${r1(mx + 6.5)} ${my - 0.8}`,
		smirk: `M ${r1(mx - 5)} ${my + 1} Q ${r1(mx + 1)} ${my + 2.2} ${r1(mx + 6)} ${my - 1.6}`,
		frown: `M ${r1(mx - 5.5)} ${my + 2.4} Q ${r1(mx)} ${my - 1.2} ${r1(mx + 5.5)} ${my + 2.4}`,
		wavy: `M ${r1(mx - 6)} ${my + 1} Q ${r1(mx - 3)} ${my - 1} ${r1(mx)} ${my + 1} Q ${r1(mx + 3)} ${my + 3} ${r1(mx + 6)} ${my + 0.5}`,
		o: `M ${r1(mx - 3)} ${my + 1} a 3 3.6 0 1 0 6 0 a 3 3.6 0 1 0 -6 0 Z`,
	};
	k.mouth.setAttribute("d", shapes[mk] || shapes.flat);
	if (mk === "o") k.mouth.setAttribute("fill", "#3a2626");
	k.lip.setAttribute("d", mk === "o" ? "" : `M ${r1(mx - 2.5)} ${my + 5} Q ${r1(mx)} ${my + 5.8} ${r1(mx + 2.5)} ${my + 5}`);
}

// ---------- the cast ----------
// From the blueprint: Allen has shoulder-length locs, a big smile, a gray zip hoodie over an orange tee,
// baggy ripped jeans and high-tops. Sai has a thick shaggy wolf cut, a tall-collar jacket,
// an orange scarf, giant cargo pants and chunky sneakers.
function ALLEN(x, y, s = 1, o = {}) { return sk(x, y, s, { who: "ALLEN", seed: 23, skin: "#9C8270", skinLine: "#3a2a20", skinHatch: 0.32, hair: "locs", outfit: "hoodie", top: "#9E9E9E", top2: "#8A8A8A", tee: SKOR, zipOpen: true, pants: "#BDBDBD", rip: true, highTops: true, shoe: "#F2F2F2", shoe2: "#8f8f8f", mood: "beam", ...o }); }
function SAI(x, y, s = 1, o = {}) { return sk(x, y, s, { who: "SAI", seed: 11, skin: "#C9A17A", skinLine: "#5a3f2a", skinHatch: 0.2, hair: "shag", outfit: "jacket", collar: true, scarf: true, top: "#A0A0A0", top2: "#8B8B8B", pants: "#A9A9A9", cargo: true, baggy: 1.12, shoe: "#F4F4F4", shoe2: "#B8B8B8", mood: "cool", pose: "pockets", ...o }); }
const SKSKIN = ["#EFE3D3", "#E2CDB6", "#C9AD92", "#A88A72", "#8C6F5C", "#D9C2A9"];
const SKTOPS = ["#A8A8A8", "#C4C4C4", "#8E8E8E", "#B5B5B5", "#9A9A9A", "#D0D0D0"];
const SKPANTS = ["#8F8F8F", "#B2B2B2", "#7E7E7E", "#A3A3A3", "#C2C2C2"];
const SKHAIRS = ["short", "bob", "pony", "buzz", "long", "bun", "side", "curly", "spiky"];
const SKOUT = ["tee", "hoodie", "tee", "jacket", "tee", "hoodie"];
function person(x, y, s = 1, i = 0, o = {}) {
	const j = (n) => (i * 7 + n * 3 + Math.floor(i / 3)) % n;
	const accent = o.accent ?? (i % 4 === 1);
	return sk(x, y, s, { skin: SKSKIN[(i * 5 + 1) % SKSKIN.length], hair: SKHAIRS[j(SKHAIRS.length)], hairColor: ["#262626", "#3a3a3a", "#1d1d1d", "#4a4a4a"][i % 4], outfit: SKOUT[(i * 5 + 2) % SKOUT.length], top: accent ? SKOR : SKTOPS[(i * 5 + 3) % SKTOPS.length], top2: accent ? SKORD : SKTOPS[(i * 5 + 4) % SKTOPS.length], pants: SKPANTS[(i * 2 + 1) % SKPANTS.length], shoe: i % 3 ? "#F2F2F2" : "#5a5a5a", seed: 100 + i * 37, lite: s < 0.5, ...o });
}
