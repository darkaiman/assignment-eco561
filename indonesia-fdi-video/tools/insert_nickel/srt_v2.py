"""Shift the film subtitles after the insert and add the insert's own subtitles."""
import json, re
CUT, INS = 314.6667, 80.0
P = "/home/user/assignment-eco561/indonesia-fdi-video/transcript/subtitles_final_video.srt"
def p(t):
    h, m, s = t.split(":"); s, ms = s.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
def f(x):
    ms = int(round(x * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
cues = []
for blk in open(P).read().strip().split("\n\n"):
    ln = blk.split("\n"); a, b = [p(x.strip()) for x in ln[1].split("-->")]
    if a >= CUT: a += INS; b += INS
    cues.append((a, b, "\n".join(ln[2:])))
for a, b, txt, iv in json.load(open("/tmp/claude-0/s/317471920685/scratchpad/nk/cues.json")):
    cues.append((CUT + a, CUT + b, txt))
cues.sort()
open(P, "w").write("\n\n".join(f"{i+1}\n{f(a)} --> {f(b)}\n{t}" for i, (a, b, t) in enumerate(cues)) + "\n")
print(len(cues))
