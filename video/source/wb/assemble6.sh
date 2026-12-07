#!/bin/bash
# Joins the rendered scenes (clips5/), builds the sound effects, lays Sai's recorded lines on top (effects dip
# under the voice), cuts per-chapter clips, and writes the scripts + YouTube description into final6/.
set -e
SP=/tmp/claude-0/-home-user-English/37e229a3-5d28-529b-ab46-3e590d356912/scratchpad
cd "$SP/wb"
rm -rf final6; mkdir -p final6/chapter_clips
ls clips5/scene*.mp4 | sort | sed "s|^|file '|; s|$|'|" > list6.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list6.txt -c copy video6_only.mp4
./aenv/bin/python "$SP/guide_tools/sfx_mix.py" events5.json sfx6.wav
node export6.js
./aenv/bin/python "$SP/voice/voice_mix.py" voice_cues6.json sfx6.wav mix6.wav voice6.wav
OUT=final6/K-pop_Diffusion_Video_SAI_VOICE.mp4
ffmpeg -y -loglevel error -i video6_only.mp4 -i mix6.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
node -e '
const { offsets } = require("./offsets5.json"); const { SCRIPT, sceneTiming } = require("./script.js");
for (const s of SCRIPT) { const d = Math.round(sceneTiming(s).duration * 30) / 30; console.log(s.id, offsets[s.id].toFixed(4), d.toFixed(4)); }' | while read id off dur; do
	n=$(printf "%02d" "$id")
	ffmpeg -y -loglevel error -ss "$off" -i "$OUT" -t "$dur" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k "final6/chapter_clips/scene$n.mp4" < /dev/null
done
node -e 'global.window = {}; require("./photos.js"); require("fs").writeFileSync("photos.json", JSON.stringify(window.PHOTOS));'
cp thumbnail5.jpg final6/thumbnail.jpg
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
