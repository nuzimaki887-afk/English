# One-off: builds index8.html (photo-first scenes) from the engine in index5.html plus the new parts.
import re
L = open("index5.html").read().split("\n")
ln = lambda a, b: L[a - 1:b]          # 1-indexed, inclusive
P = lambda name: open(f"parts8/{name}").read().rstrip("\n").split("\n")
out = []
out += ln(1, 62)                       # page head, drawing basics
out += ln(63, 63) + ln(71, 78) + ln(92, 93) + ln(99, 107) + [""]   # star, arrow, box, check, highlighter, tape, tags, cards
out += ["// ---------------- map ----------------"] + ln(140, 145)
out += ln(146, 161) + P("helpers.js") + [""]
out += ln(163, 269)                    # timeline engine through apply()
out += [""] + P("ui.js") + ln(335, 356) + P("ui2.js")
out += ln(416, 424)                    # talkBeat, autoTalk
out += P("scenehelpers.js") + [""] + P("scenes_a.js") + P("scenes_b.js") + P("scenes_c.js") + [""]
out += P("thumb.js") + [""]
out += ln(724, 752)
s = "\n".join(out) + "\n"
# engine tweaks
s = s.replace("let items = [], SFX = [], SHAKE = [], CAMK = [], CAMO = {}, CHARS = [], LATER = [], NOCAM = false, cur = -1, timing = null, GT = 0, LT = 0;",
              "let items = [], SFX = [], CHARS = [], LATER = [], GROUP = null, cur = -1, timing = null, GT = 0, LT = 0;")
s = s.replace("\titems.push(it); e._it = it; orig._it = it;", "\tif (GROUP) GROUP.push(it);\n\titems.push(it); e._it = it; orig._it = it;")
a = s.index("\tbig: (t, x, y, str, o = {}) =>"); b = s.index("\n", a)
s = s[:a] + '\tbig: (t, x, y, str, o = {}) => { const it = add(t, txt(x, y, str, { anchor: "middle", font: "Marker", outline: PAPER, ow: 8, ...o }), "fade", 0.45, { quiet: true }); sfx(t, "swish"); return end(it); },' + s[b:]
a = s.index("\tcount: (t, x, y, o) =>"); b = s.index("\n", a); s = s[:a] + s[b + 1:]
s = s.replace("\tconst it = { t, el: e, type, dur, cam: !o.layer && !o.nocam };", "\tconst it = { t, el: e, type, dur };")
s = s.replace(", cam: o.cam !== false && !o.layer, isCam: !!o.isCam };", ", isCam: !!o.isCam };")
s = s.replace('\titems = []; SFX = []; SHAKE = []; CAMO = {}; CHARS = []; LATER = []; SKS = []; NOCAM = false; seed = id * 1000 + 7;', '\titems = []; SFX = []; CHARS = []; LATER = []; SKS = []; GROUP = null; seed = id * 1000 + 7;')
s = s.replace("\tplanCamera(scene);\n", "")
s = s.replace('<mask id="irisM" maskUnits="userSpaceOnUse" x="0" y="0" width="1280" height="720"><rect width="1280" height="720" fill="white"/><circle id="irisC" cx="640" cy="360" r="0" fill="black"/></mask>\n', "")
s = s.replace("// ---------------- doodles (pencil) ----------------", "// ---------------- pencil marks ----------------")
# calmer entrances: callouts fade up instead of bouncing, photos settle with a smaller move
a = s.index('\t\telse if (it.type === "pop") {'); b = s.index("\n", a)
s = s[:a] + '\t\telse if (it.type === "pop") { const sc = 0.94 + 0.06 * e; it.el.style.opacity = Math.min(1, p * 2.2); it.el.setAttribute("transform", `translate(${it.cx} ${it.cy}) scale(${sc}) translate(${-it.cx} ${-it.cy})`); }' + s[b:]
a = s.index('\t\telse if (it.type === "drop") {'); b = s.index("\n", a)
s = s[:a] + '\t\telse if (it.type === "drop") { const sc = 1.07 - 0.07 * e; it.el.style.opacity = Math.min(1, p * 2.2); it.el.setAttribute("transform", `translate(${it.cx} ${it.cy - 10 * (1 - e)}) scale(${sc}) translate(${-it.cx} ${-it.cy})`); }' + s[b:]
# one soft page-turn sound per scene instead of a whoosh in and a whoosh out
assert s.count('\tsfx(0.02, "whooshIn"); sfx(timing.duration - 0.5, "whooshOut");') == 1
s = s.replace('\tsfx(0.02, "whooshIn"); sfx(timing.duration - 0.5, "whooshOut");', '\tsfx(0.05, "swish");')
open("index8.html", "w").write(s)
for bad in ("SHAKE", "CAMK", "CAMO", "NOCAM", "planCamera", "rippleFX", "alive(", "skyline", "irisC", "S.count", "person(", "globe(", "germ(", "walkTo(r"):
    if bad in s: print("still has", bad, s.count(bad))
print(len(s.split("\n")), "lines")
