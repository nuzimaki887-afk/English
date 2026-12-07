# Class version of the voiced video: the real-footage segment (with the recorded lines over the city sound) goes in
# after chapter 6.
#   python build_class8.py <scratchpad>
import json, subprocess, sys
SP = sys.argv[1]; WB = f"{SP}/wb"; OUTD = f"{WB}/final8_class"
TIMING_ONLY = "--timing-only" in sys.argv  # just rewrite timing8_class.json (script words changed, video did not)
if not TIMING_ONLY: subprocess.run(["rm", "-rf", OUTD], check=True); subprocess.run(["mkdir", "-p", OUTD], check=True)
OUT = f"{OUTD}/K-pop_Diffusion_Video_CLASS_VERSION.mp4"
seg = f"{SP}/real/Real_Korea_Segment_v5.mp4"
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
run = lambda cmd: subprocess.run(cmd, check=True)
D = dur(seg)
# the recorded lines over the segment's city sound (the city sound dips under the voice)
REAL = json.loads(subprocess.check_output(["node", "-e", 'const s=require("./script.js"); console.log(JSON.stringify({seg: s.REAL_SEGMENT, voice: s.VOICE_DATA}))'], cwd=WB))
if not TIMING_ONLY:
    cues = {"total": D, "lines": [{"t": b[2], "clip": b[3]} for b in REAL["seg"] if len(b) > 3]}
    json.dump(cues, open(f"{WB}/voice_cues8_seg.json", "w"))
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", seg, "-vn", "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", f"{WB}/seg_amb.wav"])
    run([f"{WB}/aenv/bin/python", f"{SP}/voice2/voice_mix.py", f"{WB}/voice_cues8_seg.json", f"{WB}/seg_amb.wav", f"{WB}/seg_mix.wav"])
    segv = f"{OUTD}/scene06b_real_korea.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", seg, "-i", f"{WB}/seg_mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{D:.3f}", segv])
    # join: chapters 0-6, the segment, chapters 7-14
    ch = lambda i: f"{WB}/final8/chapter_clips/scene{i:02d}.mp4"
    n_ch = len(json.load(open(f"{WB}/timing8.json")))
    clips = [ch(i) for i in range(0, 7)] + [segv] + [ch(i) for i in range(7, n_ch)]
    inp = []; fc = []
    for i, c in enumerate(clips):
        inp += ["-i", c]
        fc.append(f"[{i}:v]fps=30,scale=1280:720,setsar=1,format=yuv420p[v{i}];[{i}:a]aresample=44100,aformat=channel_layouts=stereo[a{i}]")
    fc.append("".join(f"[v{i}][a{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=1[v][a]")
    run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
# timing: chapters 7+ move later by the segment's length
t6 = json.load(open(f"{WB}/timing8.json")); start = next(s for s in t6 if s["id"] == 7)["start"]
beats = []
for i, b in enumerate(REAL["seg"]):
    nxt = REAL["seg"][i + 1][2] if i + 1 < len(REAL["seg"]) else D
    v = REAL["voice"].get(b[3]) if len(b) > 3 else None
    beats.append({"who": b[0], "text": b[1], "at": round(start + b[2], 3), "len": round(v["dur"], 2) if v else None, "until": round(start + nxt, 3), "recorded": bool(v), "clip": b[3] if len(b) > 3 else None, "tone": ""})
segsc = {"id": 6.5, "title": "Real Korea", "label": "Real footage", "clip": "scene06b_real_korea.mp4", "start": round(start, 3), "dur": round(D, 3),
         "note": "Real video of Seoul (Mixkit, personal/non-commercial license) and real photos of Koreatown. Class version only: don't upload this version to YouTube.", "beats": beats}
out = []
for s in t6:
    if s["id"] == 7: out.append(segsc)
    if s["id"] >= 7: s = dict(s, start=round(s["start"] + D, 3), beats=[dict(b, at=round(b["at"] + D, 3), until=round(b["until"] + D, 3)) for b in s["beats"]])
    out.append(s)
json.dump(out, open(f"{WB}/timing8_class.json", "w"), indent=1)
print("segment", round(D, 2), "starts at", round(start, 2), "video", "(not rebuilt)" if TIMING_ONLY else round(dur(OUT), 2))
