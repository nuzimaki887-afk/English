#!/bin/bash
# After the render: YouTube version, class version, scripts, Allen's guide, lesson docs, checks.
set -e
SP=/tmp/claude-0/-home-user-English/37e229a3-5d28-529b-ab46-3e590d356912/scratchpad
cd "$SP/wb"
./assemble6.sh
python3 "$SP/guide_tools/build_class6.py" "$SP"
python3 -I "$SP/guide_tools/script_doc4.py" full timing6.json photos.json final6/Voiceover_Script_Sai_and_Allen.docx final6/YouTube_Description.txt
VIDEO_NAME=K-pop_Diffusion_Video_CLASS_VERSION_SAI_VOICE.mp4 python3 -I "$SP/guide_tools/script_doc4.py" full timing6_class.json photos.json final6_class/Voiceover_Script_CLASS_VERSION.docx ""
python3 -I "$SP/guide_tools/script_doc4.py" allen timing6_class.json timing6.json final6/Allen_Script.docx
python3 "$SP/guide_tools/allen_guide.py" final6_class/K-pop_Diffusion_Video_CLASS_VERSION_SAI_VOICE.mp4 timing6_class.json final6/Allen_Recording_Guide.mp4
cd "$SP" && python3 -I guide_tools/make_lesson_docs6.py lesson6
cd "$SP/wb"
for f in final6/K-pop_Diffusion_Video_SAI_VOICE.mp4 final6_class/K-pop_Diffusion_Video_CLASS_VERSION_SAI_VOICE.mp4 final6/Allen_Recording_Guide.mp4; do
	echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f") s $(du -m "$f" | cut -f1) MB"
done
python3 "$SP/fullscan.py" final6/K-pop_Diffusion_Video_SAI_VOICE.mp4 offsets5.json | tail -5
echo POST_DONE
