// ---------------- thumbnail ----------------
function buildThumb() {
	for (const L of [cam, ui]) while (L.firstChild) L.removeChild(L.firstChild);
	items = []; CHARS = []; SKS = []; seed = 4242; cam.setAttribute("transform", "");
	cam.appendChild(fullPhoto("seoul_neon", { dim: 0.45 }));
	cam.appendChild(photo("psy_stage", 770, 40, 420, 264, { rot: 4 }));
	cam.appendChild(photo("bts_stage", 660, 350, 320, 200, { rot: -5 }));
	cam.appendChild(photo("dance", 940, 420, 290, 190, { rot: 6 }));
	const bar = (x, y, w, h, r) => { const e = el("rect", { x, y, width: w, height: h, rx: 8, fill: "#E8731A" }); e.setAttribute("transform", `rotate(${r} ${x + w / 2} ${y + h / 2})`); return e; };
	const w1 = textWidth("HOW K-POP", { font: "Marker", size: 118 }), w2 = textWidth("WENT GLOBAL", { font: "Marker", size: 118 });
	cam.appendChild(bar(36, 96, w1 + 44, 128, -1.2)); cam.appendChild(bar(36, 240, w2 + 44, 128, -1.2));
	const o = { size: 118, font: "Marker", color: "#FFFFFF", outline: "rgba(20,12,6,0.9)", ow: 10 };
	const t1 = txt(58, 200, "HOW K-POP", o), t2 = txt(58, 344, "WENT GLOBAL", o);
	t1.setAttribute("transform", "rotate(-1.2 300 160)"); t2.setAttribute("transform", "rotate(-1.2 300 304)");
	cam.appendChild(t1); cam.appendChild(t2);
	cam.appendChild(tag(46, 420, 500, 72, "The 4 types of diffusion", WHITE, 42, INK));
	cam.appendChild(txt(50, 560, "AP Human Geography  •  Topics 3.4 and 3.6", { size: 34, color: "#FFE3C2", outline: "rgba(0,0,0,0.6)", ow: 5 }));
}
