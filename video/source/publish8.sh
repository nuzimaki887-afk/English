#!/bin/bash
# Copies the finished photo version (videos, clips, thumbnail, scripts, lesson docs, source code) into the repo.
set -e
SP=/tmp/claude-0/-home-user-English/37e229a3-5d28-529b-ab46-3e590d356912/scratchpad
R=/home/user/English
WB=$SP/wb
# --- videos, clips, thumbnail, scripts ---
rm -f "$R"/video/K-pop_Diffusion_Video_SAI_VOICE.mp4 "$R"/video/K-pop_Diffusion_Video_CLASS_VERSION_SAI_VOICE.mp4 "$R"/video/Recording_Script_Both_Voices.docx
cp "$WB/final8/K-pop_Diffusion_Video.mp4" "$R/video/K-pop_Diffusion_Video.mp4"
cp "$WB/final8_class/K-pop_Diffusion_Video_CLASS_VERSION.mp4" "$R/video/K-pop_Diffusion_Video_CLASS_VERSION.mp4"
rm -rf "$R/video/chapter_clips"; mkdir -p "$R/video/chapter_clips"
cp "$WB"/final8/chapter_clips/scene*.mp4 "$R/video/chapter_clips/"
cp "$WB/final8_class/scene06b_real_korea.mp4" "$R/video/chapter_clips/"
cp "$WB/final8/thumbnail.jpg" "$R/video/thumbnail.jpg"
cp "$SP/docs8/Voiceover_Script_Sai_and_Allen.docx" "$SP/docs8/Voiceover_Script_CLASS_VERSION.docx" "$SP/docs8/YouTube_Description.txt" "$R/video/"
# --- lesson docs ---
cp "$SP"/lesson8/*.docx "$R/lesson_plan/"
cp "$SP/final_plan/filled8.docx" "$R/Hser_Sai_Htoo_-_Final_Lesson_Plan_FILLED.docx"
# --- source: code only (no recordings, no voice clips, no photos, no footage) ---
S=$R/video/source
rm -rf "$S"; mkdir -p "$S/wb/parts8" "$S/voice" "$S/guide_tools" "$S/real" "$S/mapgen" "$S/final_plan"
cp "$WB"/index8.html "$WB"/sk.js "$WB"/worldmap.js "$WB"/script.js "$WB"/photos.js "$WB"/voice.js "$WB"/record8.js "$WB"/export8.js "$WB"/assemble8.sh \
   "$WB"/thumb8.js "$WB"/preview8.js "$WB"/review8.py "$WB"/make_script8.py "$WB"/rerecord_script.py "$WB"/package.json "$WB"/photo_pageids.json "$S/wb/"
cp "$WB"/parts8/helpers.js "$WB"/parts8/scenehelpers.js "$WB"/parts8/ui.js "$WB"/parts8/ui2.js "$WB"/parts8/scenes_a.js "$WB"/parts8/scenes_b.js "$WB"/parts8/scenes_c.js \
   "$WB"/parts8/thumb.js "$WB"/parts8/assemble.py "$S/wb/parts8/"
cp "$SP"/voice2/edl2.py "$SP"/voice2/edit_voice2.py "$SP"/voice2/match_takes.py "$SP"/voice2/islands.py "$SP"/voice2/island_stt.py "$SP"/voice2/pitch.py "$SP"/voice2/measure_pitch.py \
   "$SP"/voice2/verify2.py "$SP"/voice2/voice_mix.py "$SP"/voice3/gate.py "$S/voice/"
cp "$SP"/transcribe.py "$SP"/vad.py "$SP"/checkmix.py "$SP"/fullscan.py "$SP"/verify_final8.py "$SP"/publish8.sh "$S/"
cp "$SP"/guide_tools/build_class8.py "$SP"/guide_tools/script_doc8.py "$SP"/guide_tools/make_lesson_docs8.py "$SP"/guide_tools/media8.py "$SP"/guide_tools/commons_fetch2.py \
   "$SP"/guide_tools/make_photos8.py "$SP"/guide_tools/sfx_mix.py "$S/guide_tools/"
cp "$SP"/picks8.json "$S/"
cp "$SP"/real/build_real.py "$S/real/"
cp "$SP"/mapgen/gen.mjs "$SP"/mapgen/package.json "$S/mapgen/"
cp "$SP"/final_plan/fill_form8.py "$S/final_plan/"
cp "$SP"/source_README8.txt "$S/README.txt"
echo "published"; find "$R/video" -type f | sort | sed "s|$R/||" | head -100
