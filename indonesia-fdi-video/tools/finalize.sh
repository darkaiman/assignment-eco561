#!/bin/bash
# Concatenate rendered chunks, mux the soundtrack, encode the H.264 delivery file.
set -e
S=/tmp/claude-0/s/317471920685/scratchpad
cd $S/render
ls c_*.mp4 | sort | sed "s/^/file '/; s/$/'/" > list.txt
cat list.txt
ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i list.txt -c copy picture.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 picture.mp4
nice -n 5 ffmpeg -y -hide_banner -loglevel error -i picture.mp4 -i $S/build/mix.wav \
  -map 0:v:0 -map 1:a:0 -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -profile:v high -level 4.1 \
  -r 30 -g 60 -movflags +faststart -c:a aac -b:a 192k -ar 48000 -shortest \
  -metadata title="Indonesia & Foreign Direct Investment" \
  $S/render/Indonesia_FDI_Documentary_1080p.mp4
ls -la $S/render/Indonesia_FDI_Documentary_1080p.mp4
