# Writes script.js (the beats the renderer and the docs read) from the recording script, using the words
# as they were actually said in the chosen takes.
#   python3 make_script8.py
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rerecord_script import SCENES

# where the recording differs a little from the page
SPOKEN = {
    "relocation_def": "Relocation: people move and bring their own culture with them.",
    "cupid2": "In 2023, a sped-up clip of \"Cupid\" by FIFTY FIFTY spread on TikTok. This song reached number 17 on the Billboard Hot 100, even though the group was brand new.",
    "al_fans": "By 2023, there were about 225 million Korean Wave fans around the world.",
    "al_horse_dance": "People sent \"Gangnam Style\" to their friends and copied the horse dance. It hit a billion views in 159 days.",
    "al_english": "BTS recorded \"Dynamite\" all in English to reach the world.",
    "al_tsc": "That's called time-space convergence. Better technology makes ideas spread faster, so faraway places feel closer.",
    "al_culture_both": "So the culture is changing both ways. It brings people together, but it also makes some places push back.",
}
REAL_AT = [0.3, 5.9, 12.0, 19.0, 26.8, 31.0, 35.6, 40.2]   # seconds into the real-footage segment
J = lambda s: json.dumps(s, ensure_ascii=False)

out = ['// The voiceover script. Each scene is a list of beats: [speaker, line, fixed seconds (0 = as long as the clip), recorded clip].',
       '// Every line is recorded: Sai reads both parts, and Allen\'s lines are lowered in editing (voice.js / voice.json).',
       '// Visuals are timed to these beats. Made by make_script8.py from rerecord_script.py.',
       'const VOICE_DATA = (typeof VOICE !== "undefined") ? VOICE : (typeof require !== "undefined" ? (() => { try { return require("./voice.json"); } catch (e) { return {}; } })() : {});',
       'const SCRIPT = [', '\t{ id: 0, title: "Title", beats: [], fixed: 6 },']
real = None
for sid, title, beats in SCENES:
    if sid == "R": real = beats; continue
    out.append(f'\t{{ id: {sid}, title: {J(title)}, beats: [')
    for who, label, text in beats: out.append(f'\t\t[{J(who)}, {J(SPOKEN.get(label, text))}, 0, {J(label)}],')
    out.append('\t] },')
out += ['\t{ id: 14, title: "Photo credits", beats: [], fixed: 9 },', '];', '',
        '// The class version adds real footage after chapter 6. Times are seconds from the start of that segment;',
        '// they line up with the footage (Seoul, the gate, the stream, Koreatown photos).', 'const REAL_SEGMENT = [']
assert len(real) == len(REAL_AT)
for (who, label, text), at in zip(real, REAL_AT): out.append(f'\t[{J(who)}, {J(SPOKEN.get(label, text))}, {at}, {J(label)}],')
out += ['];', '', 'const TONES = {};  // every line is recorded now, so there are no delivery notes',
        '// Spoken length of a line: numbers take longer to say than one word.',
        'function spokenWords(line) {', '\treturn line.split(/\\s+/).filter((w) => /[A-Za-z0-9]/.test(w)).reduce((n, w) => n + (/\\d/.test(w) ? 2.5 : 1), 0);', '}',
        '// A recorded line lasts as long as its clip; a short breath follows before the next line.',
        'function voiceOf(b) { return b[3] ? VOICE_DATA[b[3]] : null; }',
        'function beatSeconds(b) {', '\tif (b[2]) return b[2];', '\tconst v = voiceOf(b);', '\tif (v) return v.dur + 0.45;',
        '\treturn Math.max(1.6, spokenWords(b[1]) / 2.5) + 0.45;', '}',
        'function sceneTiming(scene) {', '\tif (scene.fixed) return { starts: [], duration: scene.fixed };', '\tlet t = 0.5; // a moment before the first line',
        '\tconst starts = scene.beats.map((b) => { const s = t; t += beatSeconds(b); return s; });', '\treturn { starts, duration: t + 1.0 };', '}',
        'if (typeof module !== "undefined") module.exports = { SCRIPT, TONES, REAL_SEGMENT, VOICE_DATA, beatSeconds, sceneTiming, voiceOf, spokenWords };', '']
open(os.path.join(HERE, "script.js"), "w").write("\n".join(out))
print("wrote script.js")
