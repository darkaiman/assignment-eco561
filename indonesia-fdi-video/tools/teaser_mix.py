"""Soundtrack for the 60 s TikTok teaser: original speech clips back to back,
an energetic cinematic bed ducked under speech, whooshes on cuts, impact on the end card."""
import json, subprocess

R = "/tmp/claude-0/s/317471920685/scratchpad"
T = json.load(open(f"{R}/build/teaser_timing.json"))
TOTAL = T["total"]; END = T["end"]
GAIN = lambda src: -9.0 if src < 149.6 else (-6.0 if src < 293.88 else (-8.4 if src < 434.2 else -4.6))
def ms(t): return int(round(t * 1000))

def run(inputs, filters, out, codec="pcm_f32le"):
    open(f"{R}/build/tf.txt", "w").write(";\n".join(filters))
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs +
                   ["-filter_complex_script", f"{R}/build/tf.txt", "-map", "[o]", "-t", str(TOTAL), "-ar", "48000", "-c:a", codec, out], check=True)

# voice
n = len(T["clips"])
f = [f"[0:a]asplit={n}" + "".join(f"[s{i}]" for i in range(n))]
for i, c in enumerate(T["clips"]):
    f.append(f"[s{i}]atrim={c['src']}:{c['src'] + c['d']},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={c['d'] - 0.08:.3f}:d=0.08,"
             f"volume={GAIN(c['src'])}dB,adelay={ms(c['t0'])}|{ms(c['t0'])}[v{i}]")
f.append("".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad[o]")
run(["-i", f"{R}/build/speech.wav"], f, f"{R}/build/t_voice.wav")

# music: strings intro for the hook, heroic cue underneath the rest, ducked
f = [f"[0:a]atrim=0:7.0,asetpts=PTS-STARTPTS,volume=4dB,afade=t=out:st=5.5:d=1.5[a]",
     f"[1:a]atrim=0:{TOTAL - 5.5:.2f},asetpts=PTS-STARTPTS,volume=4dB,afade=t=in:d=1.0,afade=t=out:st={TOTAL - 5.5 - 2.5:.2f}:d=2.5,adelay=5500|5500[b]",
     "[a][b]amix=inputs=2:normalize=0,apad[m]",
     "[m][2:a]sidechaincompress=threshold=0.02:ratio=4:attack=30:release=400:makeup=1[o]"]
run(["-i", f"{R}/audio/open_strings.mp3", "-i", f"{R}/audio/end_heroic.mp3", "-i", f"{R}/build/t_voice.wav"], f, f"{R}/build/t_music.wav")

# sfx
cues = [(c["t0"] - 0.12, "whoosh.mp3", -19, [0.94, 1.0, 1.07][i % 3]) for i, c in enumerate(T["clips"]) if i > 0]
cues += [(END - 0.15, "whoosh-cinematic.mp3", -12, 1.0), (END + 0.15, "impact-bass-1.mp3", -9, 1.0)]
files = sorted({c[1] for c in cues}); ins = []; f = []; labs = []
for k, fn in enumerate(files):
    ins += ["-i", f"{R}/audio/{fn}"]
    us = [c for c in cues if c[1] == fn]
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(us)}" + "".join(f"[f{k}_{j}]" for j in range(len(us))))
    for j, (t, _, g, r) in enumerate(us):
        rate = f"asetrate={int(48000 * r)},aresample=48000," if r != 1.0 else ""
        f.append(f"[f{k}_{j}]{rate}volume={g}dB,adelay={ms(max(t, 0))}|{ms(max(t, 0))}[x{k}_{j}]"); labs.append(f"x{k}_{j}")
f.append("".join(f"[{l}]" for l in labs) + f"amix=inputs={len(labs)}:normalize=0,apad[o]")
run(ins, f, f"{R}/build/t_sfx.wav")

run(["-i", f"{R}/build/t_voice.wav", "-i", f"{R}/build/t_music.wav", "-i", f"{R}/build/t_sfx.wav"],
    ["[0:a][1:a][2:a]amix=inputs=3:normalize=0,volume=2dB,afade=t=out:st=" + f"{TOTAL - 1.0:.2f}:d=1.0,alimiter=limit=0.89:level=disabled,apad[o]"],
    f"{R}/build/teaser_mix.wav", "pcm_s24le")
print("ok")
