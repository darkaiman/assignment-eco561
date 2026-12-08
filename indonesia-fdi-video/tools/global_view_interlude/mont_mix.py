"""Interlude soundtrack: clip audio (narration + its music) from 3.0 s, dark bed under the intro and
ducked under the clip, bass hits on title and chapters, matched to the film's loudness (~-8 LUFS)."""
import json, subprocess, re
R = "/tmp/claude-0/s/317471920685/scratchpad"; M = f"{R}/mont"
T = json.load(open(f"{M}/timing.json")); TOTAL = T["total"]; IN = T["intro"]; FOOT = T["foot"]
def ms(t): return int(round(max(t, 0) * 1000))
def run(inputs, filters, out, codec="pcm_f32le"):
    open(f"{M}/mf.txt", "w").write(";\n".join(filters))
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs + ["-filter_complex_script", f"{M}/mf.txt",
                    "-map", "[o]", "-t", str(TOTAL), "-ar", "48000", "-ac", "2", "-c:a", codec, out], check=True)
def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
run(["-i", f"{M}/dl/src.mp4"], [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{FOOT},asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st={FOOT - 0.8:.2f}:d=0.8,adelay={ms(IN)}|{ms(IN)},apad[o]"], f"{M}/s_clip.wav")
run(["-i", f"{R}/audio/bed_serious.mp3", "-i", f"{M}/s_clip.wav"],
    [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOTAL:.2f},asetpts=PTS-STARTPTS,lowpass=f=2500,volume=-3dB,afade=t=in:d=0.6,afade=t=out:st={TOTAL - 1.5:.2f}:d=1.5,apad[b]",
     "[b][1:a]sidechaincompress=threshold=0.01:ratio=8:attack=20:release=500:makeup=1,volume=-8dB[o]"], f"{M}/s_bed.wav")
cues = [(0.0, "whoosh-cinematic.mp3", -14), (0.35, "impact-bass-1.mp3", -8), (IN - 0.4, "whoosh.mp3", -16)]
for t, _ in T["chapters"][1:]:
    cues += [(IN + t - 0.15, "whoosh-short.mp3", -18), (IN + t + 0.05, "impact-bass-2.mp3", -17)]
cues += [(TOTAL - 0.9, "whoosh-cinematic.mp3", -17)]
files = sorted({c[1] for c in cues}); ins = []; f = []; labs = []
for k, fn in enumerate(files):
    ins += ["-i", f"{R}/audio/{fn}"]; us = [c for c in cues if c[1] == fn]
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(us)}" + "".join(f"[f{k}_{j}]" for j in range(len(us))))
    for j, (t, _, g) in enumerate(us):
        f.append(f"[f{k}_{j}]volume={g}dB,adelay={ms(t)}|{ms(t)}[x{k}_{j}]"); labs.append(f"x{k}_{j}")
f.append("".join(f"[{l}]" for l in labs) + f"amix=inputs={len(labs)}:normalize=0,apad[o]")
run(ins, f, f"{M}/s_sfx.wav")
run(["-i", f"{M}/s_clip.wav", "-i", f"{M}/s_bed.wav", "-i", f"{M}/s_sfx.wav"], ["[0:a][1:a][2:a]amix=inputs=3:normalize=0,acompressor=threshold=0.06:ratio=4:attack=5:release=120:makeup=3,apad[o]"], f"{M}/pre.wav")
g = -6.3 - lufs(f"{M}/pre.wav")
run(["-i", f"{M}/pre.wav"], [f"[0:a]volume={g:.2f}dB,alimiter=limit=0.95:attack=3:release=60:level=disabled,apad[o]"], f"{M}/mont_mix.wav")
print("final", lufs(f"{M}/mont_mix.wav"))
