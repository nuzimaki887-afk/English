function uiBuild(scene) {
	while (ui.firstChild) ui.removeChild(ui.firstChild); UI = [];
	// corner badge for whoever is speaking, whenever that host is not standing on the page
	const wins = { SAI: [], ALLEN: [] };
	scene.beats.forEach((b, i) => {
		if (!wins[b[0]]) return;
		const t0 = timing.starts[i] - 0.12, t1 = i + 1 < scene.beats.length ? timing.starts[i + 1] - 0.12 : timing.duration - 0.45;
		const onScreen = CHARS.some((c) => !c.isCam && c.k.who === b[0] && c.t <= t0 + 0.5 && (c.out === undefined || c.out >= t1 - 0.5));
		if (!onScreen) wins[b[0]].push([t0, t1]);
	});
	for (const who of ["SAI", "ALLEN"]) { const m = []; for (const w of wins[who]) { const L = m[m.length - 1]; if (L && w[0] - L[1] < 0.05) L[1] = w[1]; else m.push([w[0], w[1]]); } wins[who] = m; }
	const all = [...wins.SAI, ...wins.ALLEN].sort((a, b) => a[0] - b[0]);
	if (all.length) {
		const blocks = [];
		for (const [a, b] of all) { const L = blocks[blocks.length - 1]; if (L && a - L[1] < 0.35) L[1] = Math.max(L[1], b); else blocks.push([a, b]); }
		const f = facecamBoth(); ui.appendChild(f.el);
		UI.push({ kind: "face", el: f.el, blocks, wins, hosts: f.hosts, labels: f.labels });
	}
	// scene change: the page fades in from blank paper and back out to it
	const veil = el("image", { href: "paper.jpg", x: 0, y: 0, width: 1280, height: 720 }); ui.appendChild(veil); UI.push({ kind: "veil", el: veil });
}
function uiUpdate(t) {
	const D = timing.duration;
	for (const u of UI) {
		if (u.kind === "face") {
			const blk = u.blocks.find(([a, b]) => t >= a && t < b + 0.3);
			u.el.style.display = blk ? "" : "none";
			if (blk) {
				const [a, b] = blk;
				u.el.setAttribute("opacity", Math.min(clamp((t - a) / 0.3), 1 - clamp((t - b) / 0.3)).toFixed(3));  // fades in and out, no bounce
				for (const who of ["SAI", "ALLEN"]) {
					let op = 0;
					for (const [wa, wb] of u.wins[who]) {
						const first = Math.abs(wa - a) < 0.01, last = Math.abs(wb - b) < 0.01;
						if (t < wa - 0.12 || (t > wb + 0.12 && !last)) continue;
						op = Math.max(op, Math.min(first ? 1 : clamp((t - wa + 0.12) / 0.24), last ? 1 : clamp((wb + 0.12 - t) / 0.24)));
					}
					u.hosts[who].style.opacity = op.toFixed(3); u.labels[who].style.opacity = op.toFixed(3);
				}
			}
		}
		if (u.kind === "veil") { const o = t < 0.4 ? 1 - ease(clamp(t / 0.4)) : t > D - 0.4 ? ease(clamp((t - (D - 0.4)) / 0.4)) : 0; u.el.style.opacity = o.toFixed(3); u.el.style.visibility = o > 0.002 ? "visible" : "hidden"; }
	}
}
