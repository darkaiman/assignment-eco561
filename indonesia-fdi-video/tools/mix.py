"""Build the final soundtrack (48 kHz stereo WAV) for the 635 s film.

Speech: original voices, gain-matched per section (no other processing).
Music: opener strings, one bed per section (looped, ducked under speech
via sidechain compression), heroic cue for the ending.
SFX: whooshes on layout changes and transitions, soft impacts on title reveals.
"""
import json, subprocess, sys

ROOT = "/tmp/claude-0/s/317471920685/scratchpad"
T = json.load(open(f"{ROOT}/build/timing.json"))
TOTAL = T["total"]
A = f"{ROOT}/audio"

SPEECH_GAIN = {1: -9.0, 2: -6.0, 3: -8.4, 4: -4.6}       # -> ~ -16 LUFS each
BED_GAIN = {"bed_hopeful": -7.0, "bed_serious": 2.0}     # bed ~ -31 LUFS before ducking

inputs, filters, mix = [], [], []

def inp(path, loop=False):
    inputs.extend((["-stream_loop", "-1"] if loop else []) + ["-i", path])
    return len(inputs_idx()) - 1

_idx = []
def inputs_idx():
    return _idx

def add_input(path, loop=False):
    _idx.append(path)
    inputs.extend((["-stream_loop", "-1"] if loop else []) + ["-i", path])
    return len(_idx) - 1

def ms(t):
    return int(round(t * 1000))

# ---- speech ----
sp = add_input(f"{ROOT}/build/speech.wav")
secs = T["sections"]
filters.append(f"[{sp}:a]asplit=4" + "".join(f"[sp{n}]" for n in range(1, 5)))
for s in secs:
    n = s["n"]; a, b = s["src"]
    filters.append(f"[sp{n}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.05:.3f}:d=0.05,"
                   f"volume={SPEECH_GAIN[n]}dB,adelay={ms(s['start'])}|{ms(s['start'])}[v{n}]")
filters.append("".join(f"[v{n}]" for n in range(1, 5)) + f"amix=inputs=4:normalize=0,apad=whole_dur={TOTAL}[voice]")

run_stem = None
def flush(name, final):
    global inputs, filters, _idx
    filters.append(final)
    open(f"{ROOT}/build/f_{name}.txt", "w").write(";\n".join(filters))
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs + [
        "-filter_complex_script", f"{ROOT}/build/f_{name}.txt", "-map", "[o]", "-t", str(TOTAL), "-ar", "48000", "-c:a", "pcm_f32le",
        f"{ROOT}/build/stem_{name}.wav"]
    subprocess.run(cmd, check=True)
    inputs, filters, _idx[:] = [], [], []
flush("voice", f"[voice]apad[o]")

# ---- music ----
music = []
# opener strings: 0 -> card1 end, fade out into speaker 1
o = add_input(f"{A}/open_strings.mp3")
o_end = secs[0]["start"] + 1.5
filters.append(f"[{o}:a]atrim=0:{o_end},asetpts=PTS-STARTPTS,volume=6dB,afade=t=out:st={o_end-3.0:.2f}:d=3.0[mo]")
music.append("mo")
for s in secs:
    n = s["n"]; bed = s["bed"]
    st = s["card_start"] - 0.3
    en = s["start"] + s["dur"] + (0.6 if n < 4 else 1.2)
    d = en - st
    i = add_input(f"{A}/{bed}.mp3", loop=True)
    filters.append(f"[{i}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS,volume={BED_GAIN[bed]}dB,"
                   f"afade=t=in:d=1.2,afade=t=out:st={d-1.2:.3f}:d=1.2,adelay={ms(st)}|{ms(st)}[mb{n}]")
    music.append(f"mb{n}")
e = add_input(f"{A}/end_heroic.mp3")
es = T["end_start"] - 0.4
ed = TOTAL - es
filters.append(f"[{e}:a]atrim=0:{ed:.3f},asetpts=PTS-STARTPTS,volume=7dB,afade=t=in:d=0.8,"
               f"afade=t=out:st={ed-4.0:.3f}:d=4.0,adelay={ms(es)}|{ms(es)}[me]")
music.append("me")
filters.append("".join(f"[{m}]" for m in music) + f"amix=inputs={len(music)}:normalize=0,apad=whole_dur={TOTAL}[music]")
flush("music_raw", f"[music]apad[o]")
v = add_input(f"{ROOT}/build/stem_voice.wav"); m = add_input(f"{ROOT}/build/stem_music_raw.wav")
flush("music", f"[{m}:a][{v}:a]sidechaincompress=threshold=0.02:ratio=4:attack=40:release=600:makeup=1[o]")

# ---- sfx ----
cues = []  # (time, file, gain_db, rate)
O = 0.0
for t in (3.4, 6.8, 10.8):
    cues.append((O + t - 0.15, "whoosh.mp3", -8, 0.92))
cues.append((O + 13.2 - 3.0, "riser.mp3", -14, 1.0, 7.0))       # last 3 s of riser into the title
cues.append((O + 13.2, "impact-bass-1.mp3", -10, 1.0))
for s in secs:
    cs = s["card_start"]
    cues.append((cs - 0.25, "whoosh-cinematic.mp3", -11, 1.0))
    cues.append((cs + 0.35, "impact-bass-2.mp3", -15, 1.0))
    cues.append((s["start"] - 0.2, "whoosh.mp3", -12, 1.08))      # push into the speaker
    cues.append((s["start"] + 0.6, "click-soft.mp3", -14, 1.0))   # lower third
rates = [0.94, 1.0, 1.07]
for k, (t, kind) in enumerate(T["sfx"]):
    if kind == "swish":
        cues.append((t - 0.12, "whoosh.mp3", -17, rates[k % 3]))
    elif kind == "stamp":
        cues.append((t, "impact-bass-2.mp3", -18, 1.1))
E0 = T["end_start"]
for t in (2.0, 4.0, 6.0, 8.6):
    cues.append((E0 + t - 0.15, "whoosh.mp3", -12, rates[int(t) % 3]))
cues.append((E0 + 15.6 - 3.0, "riser.mp3", -16, 1.0, 7.0))
cues.append((E0 + 15.6, "impact-bass-1.mp3", -10, 1.0))

files = sorted({c[1] for c in cues})
fidx = {f: add_input(f"{A}/{f}") for f in files}
uses = {f: [c for c in cues if c[1] == f] for f in files}
labels = []
for f in files:
    us = uses[f]
    filters.append(f"[{fidx[f]}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(us)}" + "".join(f"[{f[:-4]}{j}]" for j in range(len(us))).replace("-", "_"))
    for j, c in enumerate(us):
        t, _, g, r = c[:4]
        skip = c[4] if len(c) > 4 else 0
        lab = f"{f[:-4]}{j}".replace("-", "_")
        rate = f"asetrate={int(48000*r)},aresample=48000," if r != 1.0 else ""
        filters.append(f"[{lab}]atrim={skip}:,asetpts=PTS-STARTPTS,{rate}volume={g}dB,adelay={ms(max(t,0))}|{ms(max(t,0))}[x{lab}]")
        labels.append(f"x{lab}")
filters.append("".join(f"[{l}]" for l in labels) + f"amix=inputs={len(labels)}:normalize=0,apad=whole_dur={TOTAL}[sfx]")

flush("sfx", f"[sfx]apad[o]")
ins = [add_input(f"{ROOT}/build/stem_{n}.wav") for n in ("voice", "music", "sfx")]
inputs += ["-i", f"{ROOT}/build/stem_voice.wav"]
filters.append("[0:a][1:a][2:a]amix=inputs=3:normalize=0:duration=longest,apad,alimiter=limit=0.89:attack=5:release=60:level=disabled[o]")
open(f"{ROOT}/build/f_mix.txt", "w").write(";\n".join(filters))
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + inputs[:6] + ["-filter_complex_script", f"{ROOT}/build/f_mix.txt",
    "-map", "[o]", "-t", str(TOTAL), "-ar", "48000", "-c:a", "pcm_s24le", f"{ROOT}/build/mix.wav"], check=True)
print(len(cues), "sfx cues; ok")
