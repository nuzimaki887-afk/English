# "Real Korea" segment: real Seoul footage (Mixkit) + real Koreatown photos with slow camera moves, captions, city sound.
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
SP = os.path.dirname(HERE); PH = os.path.join(SP, "wb", "photos", "koreatown")
W, H, FPS, XF = 1280, 720, 30, 0.45
def run(cmd): subprocess.run(cmd, check=True)
def probe(src):  # (frame rate, frame count) of a video
	o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=r_frame_rate,nb_read_packets", "-of", "csv=p=0", src], text=True).strip().split(",")
	a, b = map(int, o[0].split("/")); return a / b, int(o[1])
os.makedirs("parts", exist_ok=True); os.makedirs("ov", exist_ok=True)

# (kind, source, start, length, step or camera move, caption-key) - lengths are the on-screen durations before cross-dissolves.
# Video "step" = source frames per output frame. Every output frame is one real source frame (no blending or
# duplicated frames), so motion stays even at 30 fps; a clip that runs out holds its last frame under the dissolve.
PARTS = [
	("vid", "hd/30161.mp4", 1.0, 6.0, 2, "t_seoul"),
	("vid", "hd/22337.mp4", 2.0, 7.0, 1, "c_screens"),
	("vid", "hd/20089.mp4", 0.5, 6.0, 1, "c_gate"),
	("vid", "hd/39466.mp4", 0.0, 5.0, 1, "c_stream"),
	("vid", "hd/20093.mp4", 0.5, 4.6, 1, None),
	("img", f"{PH}/02.jpg", 0, 4.8, (1.0, 1.14, 0.0, 0.0), "t_ktown"),
	("img", f"{PH}/07.jpg", 0, 4.8, (1.12, 1.0, -0.04, 0.02), "c_olympic"),
	("img", f"{PH}/08.jpg", 0, 8.8, (1.0, 1.16, 0.03, 0.0), "c_sign"),
]
files = []
for i, (kind, src, st, dur, sp, cap) in enumerate(PARTS):
	out = f"parts/p{i}.mp4"; files.append(out)
	if kind == "vid":
		n = int(round(dur * FPS)); fr, nb = probe(src)
		lead = max(0, n - int((nb - round(st * fr)) // sp)) // 2  # a short clip holds half its missing frames at each end, inside the dissolves
		run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(st), "-i", src, "-vf", f"select='not(mod(n\\,{sp}))',setpts=N/({FPS}*TB),scale={W}:{H}:flags=lanczos,eq=saturation=1.08,tpad=start_mode=clone:start={lead}:stop_mode=clone:stop_duration=2", "-an", "-r", str(FPS), "-frames:v", str(n), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", out])
	else:  # slow zoom/pan across a still photo (Ken Burns), drawn with sub-pixel accuracy so the motion stays even
		z0, z1, dx, dy = sp; n = int(round(dur * FPS)); zm = max(z0, z1)
		im = Image.open(src).convert("RGB")
		CW, CH = round(2 * W * zm), round(2 * H * zm)  # the photo covers this canvas; frames are drawn at 2x, then halved
		k = max(CW / im.width, CH / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
		ox, oy = (im.width - CW) / 2, (im.height - CH) / 2
		ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
		for on in range(n):
			z = z0 + (z1 - z0) * on / n; cw, ch = CW / z, CH / z
			x = ox + (CW - cw) / 2 + dx * CW * on / n; y = oy + (CH - ch) / 2 + dy * CH * on / n
			fr = im.transform((2 * W, 2 * H), Image.AFFINE, (cw / (2 * W), 0, x, 0, ch / (2 * H), y), resample=Image.BICUBIC).reduce(2)
			ff.stdin.write(fr.tobytes())
		ff.stdin.close()
		if ff.wait(): sys.exit("ffmpeg failed on " + out)
# cross-dissolve everything together
durs = [p[3] for p in PARTS]; inputs = []
for f in files: inputs += ["-i", f]
fc = []; last = "0:v"; acc = durs[0]
for i in range(1, len(files)):
	off = acc - XF; fc.append(f"[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]"); last = f"x{i}"; acc = off + durs[i]
run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "joined.mp4"])
total = acc
starts = [0.0]
for i in range(1, len(PARTS)): starts.append(starts[-1] + durs[i - 1] - XF)
print("total", round(total, 2), "starts", [round(s, 2) for s in starts])
if len(sys.argv) > 1 and sys.argv[1] == "parts": sys.exit(0)  # only rebuild the footage, keep captions and sound

# ---- captions
B = "/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf"; F = lambda s: ImageFont.truetype(B, s)
def pill(lines, pos, accent, big, name):
	im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
	sizes = [(ln, F(40 if (big and i == 0) else 30 if i == 0 else 24)) for i, ln in enumerate(lines)]
	pad = 22; lh = [f.getbbox(t)[3] - f.getbbox(t)[1] + 14 for t, f in sizes]
	bw = max(d.textlength(t, font=f) for t, f in sizes) + pad * 2 + 10; bh = sum(lh) + pad * 2 - 6
	x = 40 if pos[1] == "l" else (W - bw) // 2; y = H - bh - 46 if pos[0] == "b" else 40 if pos[0] == "t" else (H - bh) // 2
	sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([x + 4, y + 6, x + bw + 4, y + bh + 6], 18, fill=(0, 0, 0, 120))
	im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), im); d = ImageDraw.Draw(im)
	d.rounded_rectangle([x, y, x + bw, y + bh], 18, fill=(18, 14, 36, 215)); d.rounded_rectangle([x, y, x + 10, y + bh], 5, fill=accent + (255,))
	ty = y + pad - 4
	for (t, f), h in zip(sizes, lh): d.text((x + pad + 10, ty), t, font=f, fill=(255, 255, 255, 255) if f.size >= 30 else (215, 210, 235, 255)); ty += h
	im.save(f"ov/{name}.png")
CAPS = {
	"t_seoul": (["Seoul, South Korea · the hearth of K-pop", "Real footage: how K-pop's home looks today"], "tc", (255, 46, 136), True),
	"c_screens": (["Giant screens, bright signs, and crowds", "Seoul's cultural landscape at night"], "bl", (34, 211, 224), False),
	"c_gate": (["Heunginjimun Gate (built in 1398) in modern traffic", "Old and new Korean culture in one landscape"], "bl", (255, 210, 63), False),
	"c_stream": (["Cheonggyecheon stream, downtown Seoul", "A public space people use every day"], "bl", (167, 123, 255), False),
	"t_ktown": (["Koreatown, Los Angeles", "about 9,600 km (6,000 miles) from Seoul"], "tc", (34, 211, 224), True),
	"c_olympic": (["Korean signs on Olympic Boulevard (archive photo)", "Korean writing in an American city"], "bl", (255, 138, 61), False),
	"c_sign": (["One sign, three languages: Korean, English, Spanish", "Korean immigrants brought their culture with them"], "bl", (255, 46, 136), False),
	"end": (["Relocation diffusion", "Same culture, new place"], "cc", (255, 46, 136), True),
}
for k, (lines, pos, acc_, big) in CAPS.items(): pill(lines, pos, acc_, big, k)
def credit(text, name):
	im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = F(16)
	tw = d.textlength(text, font=f); d.rounded_rectangle([W - tw - 34, H - 34, W - 12, H - 10], 8, fill=(0, 0, 0, 140)); d.text((W - tw - 23, H - 31), text, font=f, fill=(235, 235, 235, 255))
	im.save(f"ov/{name}.png")
credit("Video: Mixkit (mixkit.co)", "cr_mixkit")
credit("Photo: M. Johnson, public domain, via Wikimedia Commons", "cr_02")
credit("Photo: Ken Hively, Los Angeles Times, CC BY 4.0, via Wikimedia Commons", "cr_07")
credit("Photo: Downtowngal, CC BY-SA 4.0, via Wikimedia Commons", "cr_08")
caps = []
for i, p in enumerate(PARTS):
	if not p[5]: continue
	a = starts[i] + (0.5 if i else 0.4); b = starts[i] + durs[i] - (0.6 if i < len(PARTS) - 1 else 3.4)
	caps.append([p[5], round(a, 2), round(b, 2)])
caps.append(["end", round(total - 3.1, 2), round(total - 0.2, 2)])
credits = [["cr_mixkit", 0.3, round(starts[5] + 0.2, 2)], ["cr_02", round(starts[5] + 0.3, 2), round(starts[6] + 0.3, 2)], ["cr_07", round(starts[6] + 0.4, 2), round(starts[7] + 0.3, 2)], ["cr_08", round(starts[7] + 0.4, 2), round(total - 0.3, 2)]]
seoul_end = starts[5]
tl = {"total": round(total, 3), "seoul_end": round(seoul_end, 3), "end_at": round(total - 3.1, 3), "pops": [c[1] for c in caps], "caps": caps, "footsteps": False}
json.dump(tl, open("timeline.json", "w"), indent=1)
# ---- sound (synthesized city ambience) + captions
run([os.path.join(SP, "wb", "aenv", "bin", "python"), os.path.join(SP, "pov", "audio_pov.py"), "timeline.json", "real_audio.wav"])
inputs = ["-i", "joined.mp4"]; fc = []; last = "0:v"
for k, (name, a, b) in enumerate(caps + credits):
	d = b - a; inputs += ["-loop", "1", "-t", f"{d:.2f}", "-i", f"ov/{name}.png"]; j = k + 1
	fc.append(f"[{j}:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st={d - 0.3:.2f}:d=0.3:alpha=1,setpts=PTS-STARTPTS+{a}/TB[c{j}]")
	fc.append(f"[{last}][c{j}]overlay=0:0:eof_action=pass[v{j}]"); last = f"v{j}"
fc.append(f"[{last}]fade=in:st=0:d=0.4,fade=out:st={total - 0.5:.2f}:d=0.5[vout]")
inputs += ["-i", "real_audio.wav"]; ai = len(caps) + len(credits) + 1
run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", f"{ai}:a", "-t", str(total), "-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", "Real_Korea_Segment.mp4"])
print("done", total)
