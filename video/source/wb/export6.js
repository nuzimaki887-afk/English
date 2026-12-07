// Exports the timeline after a render: where each of Sai's clips goes, and the full script timing.
//   node export6.js  ->  voice_cues6.json, timing6.json
const fs = require("fs");
const { SCRIPT, TONES, sceneTiming, beatSeconds, voiceOf } = require("./script.js");
const { offsets, total } = JSON.parse(fs.readFileSync("offsets5.json"));
const lines = [], timing = [];
for (const s of SCRIPT) {
	const t = sceneTiming(s);
	const beats = s.beats.map((b, i) => {
		const at = offsets[s.id] + t.starts[i], v = voiceOf(b);
		if (v) lines.push({ t: +at.toFixed(3), clip: b[3] });
		const next = i + 1 < s.beats.length ? offsets[s.id] + t.starts[i + 1] : offsets[s.id] + t.duration;
		return { who: b[0], text: b[1], at: +at.toFixed(3), len: +(v ? v.dur : beatSeconds(b) - 0.45).toFixed(2), until: +next.toFixed(3), recorded: !!v, clip: b[3] || null, tone: (TONES[s.id] || {})[i] || "" };
	});
	timing.push({ id: s.id, title: s.title, start: +offsets[s.id].toFixed(3), dur: Math.round(t.duration * 30) / 30, beats });
}
fs.writeFileSync("voice_cues6.json", JSON.stringify({ total, lines }));
fs.writeFileSync("timing6.json", JSON.stringify(timing, null, 1));
console.log("lines", lines.length, "total", total.toFixed(2));
