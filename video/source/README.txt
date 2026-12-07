Source for the K-pop diffusion video (photo version)
====================================================
The code that cuts the voice, lays out the photos, times everything and builds the video.
It's kept here so the video can be rebuilt. You don't need any of it to watch or present the video.

How the video is built
1. Voice: voice/ finds the best take of every line in the recordings (A: Sai's lines, C: Allen's lines),
   cuts out the stutters and restarts, and evens out the sound (match_takes.py, edl2.py, edit_voice2.py,
   verify2.py). gate.py takes the low room hum out of recording C between words; Allen's voice is kept as
   recorded. An older take of Allen's lines (recording B, lowered with pitch.py) is no longer used.
2. Script: wb/script.js lists every line and who says it. Each scene lasts as long as its recorded lines.
3. Pictures: picks8.json names the photos; guide_tools/make_photos8.py writes wb/photos.js with the credits.
4. Scenes: wb/parts8/ holds the scenes (scenes_a.js, scenes_b.js, scenes_c.js) and the drawing helpers.
   wb/parts8/assemble.py joins them into wb/index8.html, which draws the video in Chromium.
5. Render: wb/record8.js renders each scene; wb/assemble8.sh joins them and mixes the voice and the
   (quiet) sound effects; guide_tools/build_class8.py adds the real-footage segment for the class version.
6. Docs: guide_tools/script_doc8.py (voiceover scripts and the YouTube description),
   guide_tools/make_lesson_docs8.py (lesson plan, guided notes, cue cards, Q&A sheet),
   final_plan/fill_form9.py (the Final Lesson Plan form, short version), guide_tools/media8.py (the image citations).
7. publish8.sh copies the finished files into this repository.

Other files
wb/sk.js                the two hosts (they only appear at the start and the end)
wb/worldmap.js          the small world map (made by mapgen/gen.mjs)
wb/voice.js             the length of every recorded line and a mouth-open curve (no audio)
wb/thumb8.js            makes thumbnail.jpg
wb/preview8.js, wb/review8.py   still frames for checking a scene
guide_tools/commons_fetch2.py   finds freely licensed photos on Wikimedia Commons
real/build_real.py      the class-only real-footage segment
wb/photo_pageids.json   Wikimedia Commons page numbers, for the short photo links in the YouTube description
transcribe.py, vad.py, checkmix.py, fullscan.py   small tools for checking the audio and the render
verify_final8.py        listens to the finished video and checks every line against the script

Left out on purpose
- Voice recordings and the cut voice clips. They're private and stay off GitHub.
- The real Seoul footage (Mixkit, personal use only, class version only).
- The photo files. They're from Wikimedia Commons; the credits and links are in wb/photos.js,
  in the video's last screen and in YouTube_Description.txt.
- Fonts: Patrick Hand (wb/fonts/x.ttf) and Permanent Marker (wb/fonts/marker.woff2), both from Google Fonts.
- The paper and grain textures, and the Node and Python packages.
