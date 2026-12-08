"""Cartoon teaser soundtrack: punchy VO, heroic music ducked lightly, pops/whooshes/impacts on every hit. -14 LUFS."""
import json, subprocess, re
R = "/tmp/claude-0/s/317471920685/scratchpad"; C = f"{R}/cart"; TOTAL = 35.0
VO = json.load(open(f"{C}/vo_times.json"))
def ms(t): return int(round(t * 1000))
def run(inputs, filters, out, codec="pcm_f32le"):
    open(f"{C}/mf.txt", "w").write(";\n".join(filters))
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs + ["-filter_complex_script", f"{C}/mf.txt", "-map", "[o]", "-t", str(TOTAL), "-ar", "48000", "-ac", "2", "-c:a", codec, out], check=True)
def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
ins = []; f = []
for k, (v, t) in enumerate(VO.items()):
    ins += ["-i", f"{C}/tts/{v}.wav"]
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3:attack=5:release=80,adelay={ms(t)}|{ms(t)}[v{k}]")
f.append("".join(f"[v{k}]" for k in range(len(VO))) + f"amix=inputs={len(VO)}:normalize=0,apad[o]")
run(ins, f, f"{C}/s_voice.wav"); g = -15.0 - lufs(f"{C}/s_voice.wav")
run(["-i", f"{R}/audio/end_heroic.mp3", "-i", f"{C}/s_voice.wav"],
    [f"[0:a]atrim=0:{TOTAL},asetpts=PTS-STARTPTS,volume=1dB,afade=t=in:d=0.3,afade=t=out:st={TOTAL - 1.5}:d=1.5,apad[m]", f"[1:a]volume={g:.2f}dB[sc]",
     "[m][sc]sidechaincompress=threshold=0.03:ratio=3:attack=20:release=300:makeup=1[o]"], f"{C}/s_music.wav")
cues = [(0.3, "pop.mp3", -10), (0.5, "whoosh.mp3", -14), (VO["v1"] + 1.7, "pop.mp3", -10), (VO["v1"] + 3.0, "whoosh-short.mp3", -12), (VO["v1"] + 3.5, "impact-bass-1.mp3", -8),
        (5.15, "whoosh-cinematic.mp3", -14), (5.5, "pop.mp3", -11), (5.7, "pop.mp3", -11), (VO["v2"], "impact-bass-2.mp3", -10), (VO["v2"] + 0.4, "whoosh-short.mp3", -12),
        (VO["v2"] + 1.1, "click-soft.mp3", -10), (VO["v2"] + 1.6, "whoosh.mp3", -9),
        (8.95, "whoosh-cinematic.mp3", -14), (9.3, "pop.mp3", -10), (VO["v3"] + 0.3, "pop.mp3", -9), (VO["v3"] + 1.8, "pop.mp3", -12), (VO["v4"] - 2.6, "riser.mp3", -16), (VO["v4"] + 0.25, "impact-bass-1.mp3", -6),
        (14.55, "whoosh-cinematic.mp3", -14), (VO["v5"] + 0.3, "pop.mp3", -12), (VO["v5"] + 2.25, "impact-bass-2.mp3", -6), (VO["v5"] + 2.6, "whoosh.mp3", -13),
        (19.95, "whoosh-cinematic.mp3", -14), (20.3, "pop.mp3", -11), (20.45, "pop.mp3", -11)] + \
       [(VO["v6"] + 1.0 + k * 0.07, "pop.mp3", -17) for k in range(0, 13, 2)] + \
       [(22.4, "pop.mp3", -10), (24.55, "whoosh-cinematic.mp3", -14), (VO["v7"] + 0.15, "impact-bass-1.mp3", -8), (VO["v7"] + 0.5, "pop.mp3", -11), (VO["v7"] + 0.8, "pop.mp3", -11),
        (27.95, "whoosh-cinematic.mp3", -14), (VO["v8"] + 0.15, "impact-bass-2.mp3", -9)] + [(28.6 + k * 0.22, "pop.mp3", -12) for k in range(4)] + \
       [(31.75, "whoosh-cinematic.mp3", -13), (31.95, "pop.mp3", -8), (VO["v9"] + 0.25, "impact-bass-1.mp3", -7)]
files = sorted({c[1] for c in cues}); ins = []; f = []; labs = []
for k, fn in enumerate(files):
    ins += ["-i", f"{R}/audio/{fn}"]; us = [c for c in cues if c[1] == fn]
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(us)}" + "".join(f"[f{k}_{j}]" for j in range(len(us))))
    for j, (t, _, gg) in enumerate(us):
        f.append(f"[f{k}_{j}]volume={gg}dB,adelay={ms(max(t, 0))}|{ms(max(t, 0))}[x{k}_{j}]"); labs.append(f"x{k}_{j}")
f.append("".join(f"[{l}]" for l in labs) + f"amix=inputs={len(labs)}:normalize=0,apad[o]")
run(ins, f, f"{C}/s_sfx.wav")
run(["-i", f"{C}/s_voice.wav", "-i", f"{C}/s_music.wav", "-i", f"{C}/s_sfx.wav"],
    [f"[0:a]volume={g:.2f}dB[v]", f"[v][1:a][2:a]amix=inputs=3:normalize=0,afade=t=out:st={TOTAL - 0.6}:d=0.6,apad[o]"], f"{C}/pre.wav")
g2 = -14.0 - lufs(f"{C}/pre.wav")
run(["-i", f"{C}/pre.wav"], [f"[0:a]volume={g2:.2f}dB,alimiter=limit=0.89:level=disabled,apad[o]"], f"{C}/cart_mix.wav", "pcm_s24le")
print("final", lufs(f"{C}/cart_mix.wav"))
