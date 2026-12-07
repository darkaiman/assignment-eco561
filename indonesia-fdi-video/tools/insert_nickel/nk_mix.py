"""Soundtrack for the 'THE NICKEL RUSH' insert: narrator + interview voices, strings/serious/heroic
music ducked under speech, SFX on reveals. Ends at -16 LUFS like the main film."""
import json, subprocess, re

R = "/tmp/claude-0/s/317471920685/scratchpad"
N = f"{R}/nk"
TOTAL = 80.0
V = json.load(open(f"{N}/voice_times.json"))
W = json.load(open(f"{N}/words.json"))
def ms(t): return int(round(t * 1000))
def wt(line, k): return V[line] + W[line][k][1]

def run(inputs, filters, out, codec="pcm_f32le"):
    open(f"{N}/mf.txt", "w").write(";\n".join(filters))
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs +
                   ["-filter_complex_script", f"{N}/mf.txt", "-map", "[o]", "-t", str(TOTAL), "-ar", "48000", "-ac", "2", "-c:a", codec, out], check=True)

def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])

# voice: narrator clean and warm; interviews get a room tone and slight band-limit so they read as recorded interviews
ins = []; f = []
for k, (line, t) in enumerate(V.items()):
    ins += ["-i", f"{N}/{line}.wav"]
    if line[0] == "n":
        chain = "highpass=f=70,equalizer=f=180:t=q:w=1:g=2,acompressor=threshold=0.12:ratio=2.5:attack=8:release=120"
    else:
        chain = "highpass=f=140,lowpass=f=9000,equalizer=f=2500:t=q:w=1.2:g=2,aecho=0.8:0.5:22|37:0.18|0.12,acompressor=threshold=0.12:ratio=2.5:attack=8:release=120"
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,{chain},adelay={ms(t)}|{ms(t)}[v{k}]")
f.append("".join(f"[v{k}]" for k in range(len(V))) + f"amix=inputs={len(V)}:normalize=0,apad[o]")
run(ins, f, f"{N}/s_voice.wav")
g = -17.0 - lufs(f"{N}/s_voice.wav")
print("voice gain", round(g, 2))

# music: strings under ident/title, serious bed for the body, heroic cue for the close
f = ["[0:a]atrim=0:9.5,asetpts=PTS-STARTPTS,volume=1dB,afade=t=in:d=0.4,afade=t=out:st=7.0:d=2.5[a]",
     "[1:a]asetpts=PTS-STARTPTS,volume=-1dB,afade=t=in:d=2.0,afade=t=out:st=60.0:d=3.0,adelay=6500|6500[b]",
     "[2:a]atrim=0:18.0,asetpts=PTS-STARTPTS,volume=-1dB,afade=t=in:d=2.0,afade=t=out:st=15.5:d=2.5,adelay=62000|62000[c]",
     "[a][b][c]amix=inputs=3:normalize=0,apad[m]",
     f"[3:a]volume={g:.2f}dB[sc]",
     "[m][sc]sidechaincompress=threshold=0.015:ratio=5:attack=25:release=450:makeup=1[o]"]
run(["-i", f"{R}/audio/open_strings.mp3", "-i", f"{R}/audio/bed_serious.mp3", "-i", f"{R}/audio/end_heroic.mp3", "-i", f"{N}/s_voice.wav"], f, f"{N}/s_music.wav")

# sfx
cues = [(0.1, "whoosh-cinematic.mp3", -18), (2.55, "impact-bass-1.mp3", -9), (2.35, "whoosh-cinematic.mp3", -15),
        (wt("n2", 5) - 0.45, "whoosh.mp3", -20), (wt("n3", 1) - 0.45, "whoosh.mp3", -20),
        (V["n4"] - 0.1, "whoosh-cinematic.mp3", -17), (wt("n4", 5), "click-soft.mp3", -18),
        (V["n5"] - 0.1, "whoosh.mp3", -20), (wt("n6", 3) - 0.05, "impact-bass-2.mp3", -13),
        (V["n7"] - 0.3, "whoosh.mp3", -20), (wt("n7", 1), "pop.mp3", -20),
        (V["i1"] - 0.45, "whoosh-short.mp3", -21), (V["i2"] - 0.45, "whoosh-short.mp3", -21), (V["i3"] - 0.45, "whoosh-short.mp3", -21),
        (73.3, "whoosh-cinematic.mp3", -15), (73.65, "impact-bass-1.mp3", -12)]
files = sorted({c[1] for c in cues}); ins = []; f = []; labs = []
for k, fn in enumerate(files):
    ins += ["-i", f"{R}/audio/{fn}"]
    us = [c for c in cues if c[1] == fn]
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(us)}" + "".join(f"[f{k}_{j}]" for j in range(len(us))))
    for j, (t, _, gg) in enumerate(us):
        f.append(f"[f{k}_{j}]volume={gg}dB,adelay={ms(max(t, 0))}|{ms(max(t, 0))}[x{k}_{j}]"); labs.append(f"x{k}_{j}")
f.append("".join(f"[{l}]" for l in labs) + f"amix=inputs={len(labs)}:normalize=0,apad[o]")
run(ins, f, f"{N}/s_sfx.wav")

run(["-i", f"{N}/s_voice.wav", "-i", f"{N}/s_music.wav", "-i", f"{N}/s_sfx.wav"],
    [f"[0:a]volume={g:.2f}dB[v]", "[v][1:a][2:a]amix=inputs=3:normalize=0,afade=t=in:d=0.3,afade=t=out:st=" + f"{TOTAL - 1.2:.2f}:d=1.2,apad[o]"],
    f"{N}/pre.wav")
g2 = -16.0 - lufs(f"{N}/pre.wav")
run(["-i", f"{N}/pre.wav"], [f"[0:a]volume={g2:.2f}dB,alimiter=limit=0.89:level=disabled,apad[o]"], f"{N}/nk_mix.wav", "pcm_s24le")
print("final LUFS", lufs(f"{N}/nk_mix.wav"), "voice-only LUFS", round(lufs(f"{N}/s_voice.wav") + g, 1))
