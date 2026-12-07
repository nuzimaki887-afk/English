Source for the K-pop diffusion video
====================================
The code that draws, times and builds the video. It's kept here so the video can be rebuilt
after the re-record. You don't need any of it to watch or present the video.

wb/index5.html, wb/sk.js    the pencil-style scenes and the character rig, drawn in Chromium
wb/record5.js               renders each scene to video
wb/script.js                the voiceover beats; the scene visuals are timed to these
wb/rerecord_script.py       the new script for the re-record (Sai voices both parts)
wb/assemble6.sh             joins the scenes and mixes the sound effects and voice
post_render6.sh             builds the class version, the Word scripts and the lesson docs
voice/                      cuts the best take of each line out of a recording (edit_voice.py, edl.py)
guide_tools/                the Word scripts, lesson docs, class version and sound effects
real/build_real.py          the class-only real-footage segment
mapgen/gen.mjs              the world map

Left out on purpose:
- Voice recordings and clips. They're private and stay off GitHub.
- The real Seoul and Koreatown footage (Mixkit, class version only).
- Photos. They're from Wikimedia Commons; the credits are in wb/photos.js and in the video.
- Fonts: Patrick Hand (wb/fonts/x.ttf) and Permanent Marker (wb/fonts/marker.woff2), both from Google Fonts.
- The paper and grain textures, and the Node and Python packages.
