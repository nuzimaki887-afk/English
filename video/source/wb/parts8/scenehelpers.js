// ---------------- scene helpers ----------------
// Everything added while fn runs comes back as a group, so a whole "page" can be cleared later.
function group(fn) { const g = [], prev = GROUP; GROUP = g; fn(); GROUP = prev; return g; }
function clearAt(t, g, dur = 0.35) { for (const it of g) if (it.el) { it.until = t; it.outHow = "fade"; it.outDur = dur; } }
// a photo dropped onto the page at time t
function P(t, key, x, y, w, h, o = {}) { const e = photo(key, x, y, w, h, o); S.ph(t, e, o.quiet ? { quiet: true } : undefined); return e; }
// quiet write-on text (the photos and big numbers get the sound)
const W = (t, x, y, str, o = {}) => S.w(t, x, y, str, { quiet: true, ...o });
// a big number or key word in marker with a highlighter swipe, and a smaller line or two under it
function stat(t, x, y, big, small, o = {}) {
	const size = o.size || 50, w = textWidth(big, { font: "Marker", size }), left = o.anchor === "start", x0 = left ? x : x - w / 2;
	add(t, hlBar(x0 - 10, y - size * 0.74, w + 20, size * 0.84, o.hl || OR, 0.42), "write", 0.3, { quiet: true });
	S.w(t + 0.08, x0, y, big, { font: "Marker", size, color: o.color || INK, quiet: !!o.quiet });
	if (small) W(t + 0.7, x, y + (o.gap || size * 0.76), small, { size: o.small || 26, anchor: left ? "start" : "middle", color: o.scol || INK });
}
// "How to spot it" note taped to the page
function spot(t, x, y, w, h, kind, line1, line2) {
	S.p(t, G(callout(x, y, w, h, TYPE[kind]), txt(x + w / 2, y + h * 0.42, line1, { size: 27, anchor: "middle", color: TYPE[kind], bold: 0.6 }), txt(x + w / 2, y + h * 0.8, line2, { size: 32, anchor: "middle", bold: 0.8 })), 0.4);
}
