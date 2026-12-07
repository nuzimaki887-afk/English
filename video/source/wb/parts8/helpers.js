// a photo that fills the whole frame, darker toward the bottom so white text reads on it
function fullPhoto(key, o = {}) {
	const g = G(), im = el("image", { href: PHOTOS[key].src, x: 0, y: 0, width: 1280, height: 720, preserveAspectRatio: "xMidYMid slice" });
	g.appendChild(im); g.appendChild(el("rect", { x: 0, y: 0, width: 1280, height: 720, fill: "#000", opacity: o.dim ?? 0.28 })); g.appendChild(el("rect", { x: 0, y: 0, width: 1280, height: 720, fill: "url(#fade)" }));
	g._img = im; g._box = [0, 0, 1280, 720]; g._kb = o.kb || { zoom: 0.1, dx: 0, dy: 0 };
	return g;
}
// a small copy of the world map inside a box, with named cities marked
function miniMap(x, y, w, marks = []) {
	const k = w / 1280, g = G(worldMap());
	marks.forEach(([city, label, dx = 16, dy = -14]) => {
		const [cx, cy] = WORLD.cities[city];
		g.appendChild(dot(cx, cy, 9 / k, OR)); g.appendChild(el("circle", { cx, cy, r: 9 / k, fill: "none", stroke: INK, "stroke-width": 2.2 / k }));
		if (label) g.appendChild(txt(cx + dx / k, cy + dy / k, label, { size: 26 / k, bold: 0.6 / k, anchor: dx < 0 ? "end" : "start" }));
	});
	g.setAttribute("transform", `translate(${x} ${y}) scale(${k})`);
	return g;
}
// a ring chart: pct of the ring is filled
function donut(cx, cy, r, pct, color) {
	const a = -Math.PI / 2 + 2 * Math.PI * pct, x = cx + r * Math.cos(a), y = cy + r * Math.sin(a);
	return G(circ(cx, cy, 2 * r, { fill: "#E3DED3", fillStyle: "solid" }), path(`M ${cx} ${cy} L ${cx} ${cy - r} A ${r} ${r} 0 ${pct > 0.5 ? 1 : 0} 1 ${x} ${y} Z`, { fill: color, fillStyle: "hachure", hachureGap: 5, stroke: INK }), circ(cx, cy, r * 1.1, { fill: WHITE, fillStyle: "solid", stroke: INK }));
}
