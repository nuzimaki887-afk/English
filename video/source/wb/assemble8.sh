#!/bin/bash
# Joins the rendered scenes (clips8/), builds the (quiet) sound effects, lays the recorded lines on top
# (effects dip under the voice), cuts per-chapter clips, and writes the photo list into final8/.
set -e
SP=/tmp/claude-0/-home-user-English/37e229a3-5d28-529b-ab46-3e590d356912/scratchpad
cd "$SP/wb"
mkdir -p final8/chapter_clips
ls clips8/scene*.mp4 | sort | sed "s|^|file '|; s|$|'|" > list8.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list8.txt -c copy video8_only.mp4
./aenv/bin/python "$SP/guide_tools/sfx_mix.py" events8.json sfx8_full.wav
# the photo version is calmer, so the effects sit lower than before
ffmpeg -y -loglevel error -i sfx8_full.wav -af "volume=${SFX_GAIN:-0.5}" -c:a pcm_s16le sfx8.wav
node export8.js
./aenv/bin/python "$SP/voice2/voice_mix.py" voice_cues8.json sfx8.wav mix8.wav voice8.wav
OUT=final8/K-pop_Diffusion_Video.mp4
ffmpeg -y -loglevel error -i video8_only.mp4 -i mix8.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
node -e '
const { offsets } = require("./offsets8.json"); const { SCRIPT, sceneTiming } = require("./script.js");
for (const s of SCRIPT) { const d = Math.round(sceneTiming(s).duration * 30) / 30; console.log(s.id, offsets[s.id].toFixed(4), d.toFixed(4)); }' | while read id off dur; do
	n=$(printf "%02d" "$id")
	ffmpeg -y -loglevel error -ss "$off" -i "$OUT" -t "$dur" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k "final8/chapter_clips/scene$n.mp4" < /dev/null
done
node -e 'global.window = {}; require("./photos.js"); require("fs").writeFileSync("photos.json", JSON.stringify(window.PHOTOS));'
[ -f thumbnail8.jpg ] && cp thumbnail8.jpg final8/thumbnail.jpg
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
