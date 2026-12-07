// node preview8.js id:t id:t ...   (t = seconds, "end", or "bN+x" = x seconds after beat N)  -> prev8/p_<id>_<t>.jpg
const { chromium } = require("playwright");
const { SCRIPT, sceneTiming } = require("./script.js");
(async () => {
	const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
	const errs = []; p.on("pageerror", (e) => errs.push(e.message)); p.on("console", (m) => { if (m.type() === "error") errs.push(m.text()); });
	await p.goto("file://" + __dirname + "/index8.html"); await p.evaluate(() => window.ready);
	for (const spec of process.argv.slice(2)) {
		const [id, ts] = spec.split(":"); const r = await p.evaluate((id) => build(+id), id);
		const st = sceneTiming(SCRIPT.find((s) => s.id === +id)).starts;
		let t = ts === "end" ? r.duration - 0.9 : +ts;
		const m = /^b(\d+)([+-][\d.]+)?$/.exec(ts); if (m) t = st[+m[1]] + (m[2] ? +m[2] : 0);
		await p.evaluate(([id, t]) => render(+id, t, 0), [id, t]);
		await p.screenshot({ path: `prev8/p_${id}_${ts}.jpg`, type: "jpeg", quality: 85 });
		console.log(spec, "t", t.toFixed(1), "dur", r.duration.toFixed(1), "sfx", r.sfx.length);
	}
	console.log("errors", errs.slice(0, 6));
	await b.close();
})();
