#!/bin/bash
# render chunk i: [a,b)
cd /tmp/claude-0/s/317471920685/scratchpad/hf/doc
a=$1; b=$2; out=../../render/c_$(printf %04d $a).mp4
[ -s "$out" ] && exit 0
HYPERFRAMES_RENDER_LOCK_DIR=/tmp/claude-0/s/317471920685/scratchpad/locks/$a HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell \
  npx hyperframes render --start $a --end $b -q delivery --workers 2 -o "$out.tmp.mp4" > ../../render/log_$a.txt 2>&1 && mv "$out.tmp.mp4" "$out"
