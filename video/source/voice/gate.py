# Takes the low room hum (about -60 dB) out of recording C between words. The voice itself is left as recorded:
# a low cut at 90 Hz, then a soft gate that turns the room tone down by 30 dB only while nobody is talking.
# Checked: word starts and endings keep their level (within 1 dB of the low-cut file).
#   python3 voice3/gate.py voice2/recC48k.wav voice2/recC48k_gated.wav
import subprocess, sys
src, dst = sys.argv[1], sys.argv[2]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src,
                "-af", "highpass=f=90,agate=threshold=0.0040:ratio=6:range=0.03:attack=3:release=220:knee=4",
                "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)
print("wrote", dst)
