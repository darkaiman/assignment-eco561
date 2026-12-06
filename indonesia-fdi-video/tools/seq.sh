#!/bin/bash
cd /tmp/claude-0/s/317471920685/scratchpad
sleep 10
while read a b; do ./render.sh $a $b; echo "chunk $a: $([ -s render/c_$(printf %04d $a).mp4 ] && echo ok || echo FAILED) $(date +%T)"; done < chunks.txt
echo ALLDONE
