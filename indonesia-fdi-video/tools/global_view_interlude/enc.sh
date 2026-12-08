#!/bin/bash
# Final film with the 'THE GLOBAL VIEW' interlude after section 03: Full HD best (HEVC 50p) + WhatsApp (H.264 30p)
cd /tmp/claude-0/s/317471920685/scratchpad/mont
S=../wa/src.mp4; CUT=547.42; D=/home/user/assignment-eco561/deliver
IN="-t $CUT -i $S -i picture.mp4 -ss $CUT -i $S -i full_mix.wav"
fc() { echo "[0:v]fps=$1,setsar=1,format=yuv420p[a];[1:v]fps=$1,setsar=1,format=yuv420p[i];[2:v]fps=$1,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[b];[a][i][b]concat=n=3:v=1:a=0[v]"; }
HB="-c:v libx265 -preset medium -b:v 3650k -maxrate 7000k -bufsize 12000k -pix_fmt yuv420p -tag:v hvc1 -g 100"
nice ffmpeg -y -hide_banner -loglevel error $IN -filter_complex "$(fc 50)" -map "[v]" $HB -x265-params pass=1:stats=hb.log:no-slow-firstpass=1:aq-mode=3:log-level=error -an -f mp4 /dev/null && echo HB1
nice ffmpeg -y -hide_banner -loglevel error $IN -filter_complex "$(fc 50)" -map "[v]" -map 3:a $HB -x265-params pass=2:stats=hb.log:aq-mode=3:log-level=error \
  -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart -metadata title="Indonesia & Foreign Direct Investment" $D/Final_FullHD_Best.mp4 && echo HB2
X="-c:v libx264 -preset slow -profile:v high -level 4.0 -b:v 2750k -maxrate 5500k -bufsize 8000k -pix_fmt yuv420p -g 60 -x264-params aq-mode=3:psy-rd=1.0,0.15"
nice ffmpeg -y -hide_banner -loglevel error $IN -filter_complex "$(fc 30)" -map "[v]" $X -pass 1 -passlogfile wa -an -f mp4 /dev/null && echo WA1
nice ffmpeg -y -hide_banner -loglevel error $IN -filter_complex "$(fc 30)" -map "[v]" -map 3:a $X -pass 2 -passlogfile wa \
  -c:a aac -b:a 160k -ar 48000 -ac 2 -movflags +faststart -metadata title="Indonesia & Foreign Direct Investment" $D/Final_WhatsApp_1080p.mp4 && echo WA2
ls -la $D/Final_*.mp4
echo ALLDONE
