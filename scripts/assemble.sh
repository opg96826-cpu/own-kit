#!/bin/bash
# Assemble demo-ownkit-v1.mp4 from rendered frames + Kokoro VO + captions.
# Grade: kit face glow (style bible) — format=gbrp, split, curves, gblur 20, screen blend 0.4.
# Usage: ./assemble.sh [output.mp4]   (default: ~/workspace/ricks-clips-style/demo-ownkit-v1.mp4)
set -e
cd "$(dirname "$0")/.."
OUT="${1:-/home/hatch/workspace/ricks-clips-style/demo-ownkit-v1.mp4}"
ffmpeg -y -framerate 30 -i frames/f%04d.jpg -i data/voice_tight.wav \
  -filter_complex "[0:v]format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',gblur=sigma=20[g];[a][g]blend=all_mode=screen:all_opacity=0.4,format=yuv420p,ass=data/captions.ass[v]" \
  -map "[v]" -map 1:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 160k -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 "$OUT"
