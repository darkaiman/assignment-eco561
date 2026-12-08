"""AURA sneak-peek soundtrack: original speech per clip, dark bed -> heroic bed (ducked),
bass hits on title/name cards, whooshes on cuts, risers into title and end card. Final -14 LUFS."""
import json, subprocess, re
R = "/tmp/claude-0/s/317471920685/scratchpad"; A = f"{R}/aura"
T = json.load(open(f"{A}/timing.json")); TOTAL = T["total"]; END = T["end"]
GAIN = lambda src: -9.0 if src < 149.6 else (-6.0 if src < 293.88 else (-8.4 if src < 434.2 else -4.6))
def ms(t): return int(round(max(t, 0) * 1000))
def run(inputs, filters, out, codec="pcm_f32le"):
    open(f"{A}/mf.txt", "w").write(";\n".join(filters))
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs + ["-filter_complex_script", f"{A}/mf.txt",
                    "-map", "[o]", "-t", str(TOTAL), "-ar", "48000", "-ac", "2", "-c:a", codec, out], check=True)
def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])

clips = [i for i in T["items"] if i["kind"] == "clip"]
n = len(clips)
f = [f"[0:a]aformat=channel_layouts=stereo,asplit={n}" + "".join(f"[s{i}]" for i in range(n))]
for i, c in enumerate(clips):
    f.append(f"[s{i}]atrim={c['src']}:{c['src'] + c['d']},asetpts=PTS-STARTPTS,highpass=f=80,acompressor=threshold=0.1:ratio=2.5:attack=6:release=120,"
             f"afade=t=in:d=0.03,afade=t=out:st={c['d'] - 0.07:.3f}:d=0.07,volume={GAIN(c['src'])}dB,adelay={ms(c['t0'])}|{ms(c['t0'])}[v{i}]")
f.append("".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad[o]")
run(["-i", f"{R}/build/speech.wav"], f, f"{A}/s_voice.wav")

c4 = next(i["t0"] for i in T["items"] if i["kind"] == "card" and i["spk"] == 4)
title = next(i["t0"] for i in T["items"] if i["kind"] == "title")
f = [f"[0:a]atrim=0:{title + 0.1:.2f},asetpts=PTS-STARTPTS,volume=-6dB,afade=t=in:d=1.0,afade=t=out:st={title - 0.15:.2f}:d=0.25[r1]",
     f"[1:a]atrim=0:{c4 - title + 1:.2f},asetpts=PTS-STARTPTS,volume=1dB,afade=t=out:st={c4 - title - 0.5:.2f}:d=1.5,adelay={ms(title)}|{ms(title)}[b]",
     f"[2:a]atrim=0:{TOTAL - c4:.2f},asetpts=PTS-STARTPTS,volume=1dB,afade=t=in:d=0.6,afade=t=out:st={TOTAL - c4 - 2.0:.2f}:d=2.0,adelay={ms(c4)}|{ms(c4)}[c]",
     "[r1][b][c]amix=inputs=3:normalize=0,apad[m]",
     "[m][3:a]sidechaincompress=threshold=0.015:ratio=5:attack=20:release=380:makeup=1[o]"]
run(["-i", f"{R}/audio/riser.mp3", "-i", f"{R}/audio/bed_serious.mp3", "-i", f"{R}/audio/end_heroic.mp3", "-i", f"{A}/s_voice.wav"], f, f"{A}/s_music.wav")

cues = []
for kind, t in T["cuts"]:
    if kind == "cut" and t > 0.1: cues.append((t - 0.1, "whoosh-short.mp3", -20))
    if kind in ("card", "title"): cues += [(t - 0.35, "whoosh-cinematic.mp3", -15), (t, "impact-bass-1.mp3", -8)]
    if kind == "title2": cues.append((t, "impact-bass-2.mp3", -10))
    if kind == "aura": cues += [(t + 0.12, "impact-bass-2.mp3", -12), (t + 0.12, "pop.mp3", -16)]
cues += [(END - 3.0, "riser.mp3", -14), (END - 0.3, "whoosh-cinematic.mp3", -12), (END, "impact-bass-1.mp3", -6), (END + 1.15, "click-soft.mp3", -14)]
files = sorted({c[1] for c in cues}); ins = []; f = []; labs = []
for k, fn in enumerate(files):
    ins += ["-i", f"{R}/audio/{fn}"]; us = [c for c in cues if c[1] == fn]
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(us)}" + "".join(f"[f{k}_{j}]" for j in range(len(us))))
    for j, (t, _, g) in enumerate(us):
        trim = ",atrim=0:3.0,afade=t=out:st=2.6:d=0.4" if fn == "riser.mp3" else ""
        f.append(f"[f{k}_{j}]volume={g}dB{trim},adelay={ms(t)}|{ms(t)}[x{k}_{j}]"); labs.append(f"x{k}_{j}")
f.append("".join(f"[{l}]" for l in labs) + f"amix=inputs={len(labs)}:normalize=0,apad[o]")
run(ins, f, f"{A}/s_sfx.wav")

run(["-i", f"{A}/s_voice.wav", "-i", f"{A}/s_music.wav", "-i", f"{A}/s_sfx.wav"],
    [f"[0:a][1:a][2:a]amix=inputs=3:normalize=0,afade=t=out:st={TOTAL - 1.0:.2f}:d=1.0,apad[o]"], f"{A}/pre.wav")
g = -14.0 - lufs(f"{A}/pre.wav")
run(["-i", f"{A}/pre.wav"], [f"[0:a]volume={g:.2f}dB,alimiter=limit=0.89:level=disabled,apad[o]"], f"{A}/aura_mix.wav", "pcm_s24le")
print("final", lufs(f"{A}/aura_mix.wav"))
