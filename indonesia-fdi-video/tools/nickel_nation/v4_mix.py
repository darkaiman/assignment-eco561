"""Soundtrack for 'NICKEL NATION': real speech from the clips (each gain-matched), narrator links,
strings / serious / heroic music ducked under all speech, SFX on reveals. Final -16 LUFS."""
import json, subprocess, re

R = "/tmp/claude-0/s/317471920685/scratchpad"
D = f"{R}/v4"
TOTAL = 80.0
SEG = json.load(open(f"{D}/seg.json"))
def ms(t): return int(round(t * 1000))
def run(inputs, filters, out, codec="pcm_f32le"):
    open(f"{D}/mf.txt", "w").write(";\n".join(filters))
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs +
                   ["-filter_complex_script", f"{D}/mf.txt", "-map", "[o]", "-t", str(TOTAL), "-ar", "48000", "-ac", "2", "-c:a", codec, out], check=True)
def lufs(path, ss=None, t=None):
    cmd = ["ffmpeg", "-hide_banner"] + (["-ss", str(ss), "-t", str(t)] if ss is not None else []) + ["-i", path, "-af", "ebur128", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])

# per-segment gain so every speaker sits at about -17 LUFS
ins = []; f = []
for k, (kind, src, a, b, f0) in enumerate(SEG):
    path = f"{D}/tts/{src}.wav" if kind == "vo" else f"{D}/s{src}.mp4"
    lv = lufs(path, a, b - a)
    g = -17.0 - lv
    ins += ["-i", path]
    eq = "highpass=f=70,equalizer=f=180:t=q:w=1:g=2" if kind == "vo" else "highpass=f=80"
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={a}:{b},asetpts=PTS-STARTPTS,{eq},volume={g:.2f}dB,"
             f"afade=t=in:d=0.05,afade=t=out:st={b - a - 0.12:.3f}:d=0.12,adelay={ms(f0)}|{ms(f0)}[v{k}]")
    print(kind, src, a, b, "LUFS", lv, "gain", round(g, 1))
f.append("".join(f"[v{k}]" for k in range(len(SEG))) + f"amix=inputs={len(SEG)}:normalize=0,alimiter=limit=0.95:level=disabled,apad[o]")
run(ins, f, f"{D}/s_voice.wav")

f = ["[0:a]atrim=0:11.0,asetpts=PTS-STARTPTS,volume=2dB,afade=t=in:d=0.4,afade=t=out:st=8.8:d=2.2[a]",
     "[1:a]asetpts=PTS-STARTPTS,volume=-2dB,afade=t=in:d=2.0,afade=t=out:st=58.0:d=3.0,adelay=9000|9000[b]",
     "[2:a]atrim=0:13.0,asetpts=PTS-STARTPTS,volume=0dB,afade=t=in:d=1.5,afade=t=out:st=10.5:d=2.5,adelay=67500|67500[c]",
     "[a][b][c]amix=inputs=3:normalize=0,apad[m]",
     "[m][3:a]sidechaincompress=threshold=0.012:ratio=6:attack=25:release=450:makeup=1[o]"]
run(["-i", f"{R}/audio/open_strings.mp3", "-i", f"{R}/audio/bed_serious.mp3", "-i", f"{R}/audio/end_heroic.mp3", "-i", f"{D}/s_voice.wav"], f, f"{D}/s_music.wav")

cues = [(0.1, "whoosh-cinematic.mp3", -18), (2.5, "whoosh.mp3", -18), (5.75, "whoosh-cinematic.mp3", -14), (6.0, "impact-bass-1.mp3", -9),
        (9.75, "whoosh.mp3", -18), (19.0, "click-soft.mp3", -18), (23.25, "whoosh.mp3", -18),
        (42.65, "whoosh-cinematic.mp3", -16), (43.0, "impact-bass-2.mp3", -14), (45.15, "whoosh.mp3", -18),
        (50.45, "whoosh-short.mp3", -20), (62.45, "whoosh.mp3", -18), (64.9, "pop.mp3", -20), (69.65, "whoosh.mp3", -18),
        (72.55, "whoosh-cinematic.mp3", -15), (72.95, "impact-bass-1.mp3", -11)]
files = sorted({c[1] for c in cues}); ins = []; f = []; labs = []
for k, fn in enumerate(files):
    ins += ["-i", f"{R}/audio/{fn}"]
    us = [c for c in cues if c[1] == fn]
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(us)}" + "".join(f"[f{k}_{j}]" for j in range(len(us))))
    for j, (t, _, gg) in enumerate(us):
        f.append(f"[f{k}_{j}]volume={gg}dB,adelay={ms(t)}|{ms(t)}[x{k}_{j}]"); labs.append(f"x{k}_{j}")
f.append("".join(f"[{l}]" for l in labs) + f"amix=inputs={len(labs)}:normalize=0,apad[o]")
run(ins, f, f"{D}/s_sfx.wav")

run(["-i", f"{D}/s_voice.wav", "-i", f"{D}/s_music.wav", "-i", f"{D}/s_sfx.wav"],
    ["[0:a][1:a][2:a]amix=inputs=3:normalize=0,afade=t=in:d=0.3,afade=t=out:st=" + f"{TOTAL - 1.2:.2f}:d=1.2,apad[o]"], f"{D}/pre.wav")
g2 = -16.0 - lufs(f"{D}/pre.wav")
run(["-i", f"{D}/pre.wav"], [f"[0:a]volume={g2:.2f}dB,alimiter=limit=0.89:level=disabled,apad[o]"], f"{D}/v4_mix.wav", "pcm_s24le")
print("final", lufs(f"{D}/v4_mix.wav"), "music 25-40", lufs(f"{D}/s_music.wav", 25, 15), "voice 25-40", lufs(f"{D}/s_voice.wav", 25, 15))
