#!/bin/bash
# Splice the 114 s "THE NICKEL RUSH" insert into the film between section 02 (Faris) and the section 03 card.
set -e
S=/tmp/claude-0/s/317471920685/scratchpad
N=$S/nk
CUT=314.6667          # section 03 card start in the film
INS=80.0
OUT=$S/render/Indonesia_FDI_Documentary_1080p_v2.mp4

# audio: film up to the cut (short fade), insert (+ the card whoosh head so the card's whoosh lands whole), film after the cut
nice -n 5 ffmpeg -y -hide_banner -loglevel error \
  -i $S/build/mix.wav -i $N/nk_mix.wav -i $S/audio/whoosh-cinematic.mp3 \
  -filter_complex "[0:a]atrim=0:$CUT,asetpts=PTS-STARTPTS,afade=t=out:st=$(python3 -c "print($CUT-0.25)"):d=0.25,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[a];
  [2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:0.25,volume=-11dB,adelay=$(python3 -c "print(int(($INS-0.25)*1000))")|$(python3 -c "print(int(($INS-0.25)*1000))"),apad,atrim=0:$INS[w];
  [1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[i0];[i0][w]amix=inputs=2:normalize=0,atrim=0:$INS,asetpts=PTS-STARTPTS,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[i];
  [0:a]atrim=start=$CUT,asetpts=PTS-STARTPTS,afade=t=in:d=0.015,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[b];
  [a][i][b]concat=n=3:v=0:a=1[o]" -map "[o]" -c:a pcm_s24le $N/mix_v2.wav

# picture: three inputs, frame-accurate
nice -n 5 ffmpeg -y -hide_banner -loglevel error \
  -t $CUT -i $S/render/picture.mp4 -i $N/nk_picture.mp4 -ss $CUT -i $S/render/picture.mp4 -i $N/mix_v2.wav \
  -filter_complex "[0:v]fps=30,setsar=1,format=yuv420p[a];[1:v]fps=30,setsar=1,format=yuv420p,trim=0:$INS,setpts=PTS-STARTPTS[i];[2:v]fps=30,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[b];[a][i][b]concat=n=3:v=1:a=0[v]" \
  -map "[v]" -map 3:a:0 -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -profile:v high -level 4.1 \
  -r 30 -g 60 -movflags +faststart -c:a aac -b:a 192k -ar 48000 -shortest \
  -metadata title="Indonesia & Foreign Direct Investment" $OUT
ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT
ls -la $OUT
echo SPLICED
