// Renders every scene of index8.html (the photo version) to video-only clips and writes the timed sound-effect cues.
//   node record8.js [sceneIds...]
//   node record8.js --cues          only rewrite the sound-effect cues and offsets (after a timing change), no rendering
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const fs = require("fs");
const { SCRIPT, sceneTiming } = require("./script.js");
const FPS = 30, WORKERS = 4;
const ids = SCRIPT.map((s) => s.id);
// frame-accurate start time of every scene in the final video
const offsets = {}; let acc = 0;
for (const s of SCRIPT) { offsets[s.id] = acc; acc += Math.round(sceneTiming(s).duration * FPS) / FPS; }
const total = acc;
(async () => {
	const cuesOnly = process.argv.includes("--cues");
	const only = process.argv.slice(2).filter((a) => a !== "--cues").map(Number);
	const queue = (only.length ? only : ids).slice();
	fs.mkdirSync("clips8", { recursive: true });
	const cues = fs.existsSync("cues8.json") ? JSON.parse(fs.readFileSync("cues8.json")) : {};
	const b = await chromium.launch();
	async function worker() {
		const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
		const errs = []; p.on("pageerror", (e) => errs.push(e.message));
		await p.goto("file://" + __dirname + "/index8.html"); await p.evaluate(() => window.ready);
		while (queue.length) {
			const id = queue.shift(); const r = await p.evaluate((id) => build(id), id);
			cues[id] = r.sfx.map((e) => ({ ...e, t: +(e.t + offsets[id]).toFixed(3) }));
			if (cuesOnly) continue;
			const n = Math.round(r.duration * FPS), out = `clips8/scene${String(id).padStart(2, "0")}.mp4`;
			const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out]);
			ff.stderr.on("data", (d) => process.stderr.write(d));
			for (let f = 0; f < n; f++) {
				await p.evaluate(([id, t, off]) => render(id, t, off), [id, f / FPS, offsets[id]]);
				const buf = await p.screenshot({ type: "jpeg", quality: 92 });
				if (!ff.stdin.write(buf)) await new Promise((res) => ff.stdin.once("drain", res));
			}
			ff.stdin.end(); await new Promise((res) => ff.on("close", res));
			console.log("scene", id, r.duration.toFixed(1) + "s", n, "frames", errs.length ? errs.slice(0, 2) : "");
		}
	}
	await Promise.all([...Array(WORKERS)].map(worker));
	await b.close();
	fs.writeFileSync("cues8.json", JSON.stringify(cues));
	const events = Object.values(cues).flat().sort((a, z) => a.t - z.t);
	fs.writeFileSync("events8.json", JSON.stringify({ total, events }));
	fs.writeFileSync("offsets8.json", JSON.stringify({ offsets, total }));
	console.log("total", total.toFixed(2), "events", events.length);
})();
