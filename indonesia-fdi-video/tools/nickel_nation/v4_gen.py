#!/usr/bin/env python3
"""'NICKEL NATION': 80 s Discovery-style short built from the user's four clips
(President Prabowo, Minister Bahlil, a TikTok explainer, Halmahera green ore) plus narrator links."""
import json, os, html, shutil

R = "/tmp/claude-0/s/317471920685/scratchpad"
D = f"{R}/v4"
P = f"{R}/hf/v4"
os.makedirs(f"{P}/assets/vendor", exist_ok=True)
os.makedirs(f"{P}/assets/video", exist_ok=True)
shutil.copy(f"{R}/hf/node_modules/gsap/dist/gsap.min.js", f"{P}/assets/vendor/gsap.min.js")
for f in ("hyperframes.json", "package.json"):
    shutil.copy(f"{R}/hf/teaser/{f}", f"{P}/{f}")
def link(src, name):
    dst = f"{P}/assets/video/{name}"
    if os.path.exists(dst):
        os.remove(dst)
    os.link(src, dst)
link(f"{D}/broll_dim.mp4", "broll.mp4")
for i in (1, 2, 3, 4):
    link(f"{D}/v{i}.mp4", f"s{i}.mp4")
MAPJ = json.load(open(f"{R}/hf/map.json"))
TR = json.load(open(f"{D}/tr.json"))
E = html.escape
TOTAL = 80.0
NAVY = "#0A1426"; INK = "#F3F6FA"; MUTED = "#B4C0D3"; AMBER = "#E8A33D"; RED = "#E2574C"

# ---------- edit decision list ----------
# (kind, src, src_in, src_out, film_start)
SEG = [
    ("vo", "na", 0, 3.11, 2.7),
    ("clip", 3, 3.70, 16.90, 9.9),
    ("clip", 1, 19.10, 38.20, 23.4),
    ("vo", "nb", 0, 2.24, 42.8),
    ("clip", 2, 0.00, 5.15, 45.3),
    ("clip", 2, 11.60, 23.40, 50.55),
    ("clip", 2, 60.80, 67.70, 62.6),
    ("clip", 1, 44.75, 47.30, 69.8),
    ("vo", "nc", 0, 5.72, 72.7),
]
json.dump(SEG, open(f"{D}/seg.json", "w"))
def ft(src, t):  # film time of a source timestamp
    for k, s, a, b, f0 in SEG:
        if k == "clip" and s == src and a <= t <= b:
            return f0 + t - a
    raise ValueError((src, t))

# frame crops: source region (x0, y0, w, h) shown at height 760
CROP = {1: (0, 140, 720, 780), 2: (0, 90, 576, 680), 3: (0, 0, 576, 880), 4: (120, 330, 456, 670)}
FH = 760; FX = 110; FY = 120
SRCW = {1: (720, 1280), 2: (576, 1024), 3: (576, 1024), 4: (576, 1024)}

H = []; J = []; n = [0]
def nid(p):
    n[0] += 1
    return f"{p}{n[0]}"
def clip(t0, t1, inner, track, style=""):
    i = nid("c")
    H.append(f'<div id="{i}" class="clip" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="{track}" style="position:absolute;inset:0;{style}">{inner}</div>')
    return i
def fin(sel, t, y=18, d=0.6, x=0):
    J.append(f'tl.fromTo("{sel}",{{opacity:0,y:{y},x:{x}}},{{opacity:1,y:0,x:0,duration:{d},ease:"power3.out"}},{t:.3f});')
def fout(sel, t, d=0.4):
    J.append(f'tl.to("{sel}",{{opacity:0,duration:{d},ease:"power2.in"}},{t:.3f});')
def wipe(sel, t, d=0.7):
    J.append(f'tl.fromTo("{sel}",{{yPercent:110}},{{yPercent:0,duration:{d},ease:"power3.out"}},{t:.3f});')
def counter(el, a, b, t, d, dec, pre="", suf="", comma=False):
    o = nid("o")
    fmt = f'{o}.v.toFixed({dec})' if not comma else f'Math.round({o}.v).toLocaleString("en-US")'
    J.append(f'const {o}={{v:{a}}}; tl.fromTo({o},{{v:{a}}},{{v:{b},duration:{d},ease:"power2.out",onUpdate:()=>{{document.querySelector("#{el}").textContent="{pre}"+{fmt}+"{suf}";}}}},{t:.3f});')

# ---------- background: cinematic b-roll, dim layer, letterbox ----------
H.append(f'<video id="broll" class="clip" data-start="0" data-duration="{TOTAL}" data-media-start="0" data-track-index="1" muted playsinline src="assets/video/broll.mp4" style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover"></video>')
clip(0, TOTAL, '<div style="position:absolute;inset:0;background:radial-gradient(130% 100% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%)"></div>'
     '<div id="dim" style="position:absolute;inset:0;background:#050B16;opacity:0"></div>', 2)
clip(0, TOTAL, '<div style="position:absolute;left:0;right:0;top:0;height:64px;background:#000"></div><div style="position:absolute;left:0;right:0;bottom:0;height:64px;background:#000"></div>'
     '<div id="blk" style="position:absolute;inset:0;background:#000"></div>', 20)
J.append('tl.fromTo("#blk",{opacity:1},{opacity:0,duration:1.0,ease:"power1.out"},0.15);')
J.append(f'tl.to("#blk",{{opacity:1,duration:1.0,ease:"power1.in"}},{TOTAL - 1.0:.3f});')

# ---------- framed source clips ----------
def frame(src, s_in, s_out, f0, label=None, source=None, lt=None, x=FX, band=False):
    x0, y0, w, h = CROP[src]; sc = FH / h; W = round(w * sc)
    sw, sh = SRCW[src]
    vid = nid("v"); box = nid("fb")
    d = s_out - s_in
    H.append(f'<div id="{box}w" style="position:absolute;left:{x}px;top:{FY}px;width:{W}px;height:{FH}px;overflow:hidden">'
             f'<video id="{vid}" class="clip" data-start="{f0:.3f}" data-duration="{d:.3f}" data-media-start="{s_in:.3f}" data-track-index="3" muted playsinline src="assets/video/s{src}.mp4" '
             f'style="position:absolute;left:{-x0 * sc:.1f}px;top:{-y0 * sc:.1f}px;width:{sw * sc:.1f}px;height:{sh * sc:.1f}px;object-fit:fill"></video></div>')
    deco = f'<div id="{box}" style="position:absolute;left:{x - 6}px;top:{FY - 6}px;width:{W + 12}px;height:{FH + 12}px;border:6px solid {AMBER};box-sizing:border-box"></div>'
    if band:  # hide the source's burned-in captions
        deco += f'<div style="position:absolute;left:{x}px;top:{FY + FH - 150}px;width:{W}px;height:150px;background:linear-gradient(180deg,rgba(6,12,24,0) 0%,rgba(6,12,24,.96) 38%)"></div>'
    if source:
        deco += f'<div style="position:absolute;left:{x}px;top:{FY + FH + 12}px;width:{W}px;font-weight:500;font-size:17px;letter-spacing:.06em;color:rgba(255,255,255,.55)">{E(source)}</div>'
    if lt:
        li = nid("lt")
        deco += (f'<div id="{li}" style="position:absolute;left:{x + 24}px;top:{FY + FH - 120}px;display:flex"><div style="width:7px;background:{AMBER}"></div>'
                 f'<div style="padding:10px 22px 12px;background:rgba(6,12,24,.9)"><div style="font-weight:900;font-size:34px;letter-spacing:.02em">{E(lt[0])}</div>'
                 f'<div style="margin-top:2px;font-weight:500;font-size:22px;color:{MUTED}">{E(lt[1])}</div></div></div>')
        J.append(f'tl.fromTo("#{li}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.6,ease:"power3.out"}},{f0 + 0.5:.3f});')
        J.append(f'tl.to("#{li}",{{opacity:0,duration:0.4}},{min(f0 + 6.0, f0 + d - 0.5):.3f});')
    if label:
        deco += (f'<div style="position:absolute;left:{x}px;top:{FY - 50}px;font-weight:800;font-size:20px;letter-spacing:.28em;color:{AMBER}">{E(label)}</div>')
    clip(f0, f0 + d, deco, 4)
    J.append(f'tl.fromTo("#{box}",{{opacity:0,scale:1.04,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:0.5,ease:"power3.out"}},{f0:.3f});')
    J.append(f'tl.fromTo("#{box}w",{{opacity:0}},{{opacity:1,duration:0.35}},{f0:.3f});')
    return x + W

# ---------- ident ----------
logo = (f'<div style="position:absolute;left:0;right:0;top:450px;display:flex;flex-direction:column;align-items:center">'
        f'<div id="lg1" style="display:flex;align-items:center;gap:26px">'
        f'<div id="lgbox" style="width:74px;height:74px;border:6px solid {AMBER};border-radius:50%;position:relative">'
        f'<div style="position:absolute;left:12px;right:12px;top:28px;height:6px;background:{AMBER}"></div></div>'
        f'<div style="font-weight:900;font-size:76px;letter-spacing:.22em;color:{INK}">TERRA&nbsp;FILES</div></div>'
        f'<div id="lg2" style="margin-top:22px;font-weight:600;font-size:26px;letter-spacing:.5em;color:{MUTED}">PRESENTS</div></div>')
clip(0.15, 2.65, logo, 6)
fin("#lg1", 0.3, y=0, d=0.8)
J.append('tl.fromTo("#lgbox",{rotation:-90,scale:.6},{rotation:0,scale:1,duration:0.9,ease:"power3.out"},0.3);')
fin("#lg2", 0.7, y=10)
fout("#lg1, #lg2", 2.15, 0.4)

# ---------- hook: green gold (s4, muted) ----------
x_end = frame(4, 1.0, 4.3, 2.6, label="HALMAHERA · NORTH MALUKU", source="Source: TikTok @naiiti", x=1180)
hook = (f'<div id="hk" style="position:absolute;left:130px;top:330px;width:900px">'
        f'<div style="font-weight:700;font-size:26px;letter-spacing:.32em;color:{AMBER}">EMAS HIJAU</div>'
        f'<div style="overflow:hidden;margin-top:10px"><div id="hk1" style="font-weight:900;font-size:120px;line-height:1">&ldquo;GREEN GOLD&rdquo;</div></div>'
        f'<div id="hk2" style="margin-top:18px;font-weight:500;font-size:34px;color:{MUTED}">Nickel ore, straight out of the ground</div></div>')
clip(2.7, 5.85, hook, 6)
fin("#hk", 2.75, y=10)
wipe("#hk1", 3.3)
fin("#hk2", 4.1)
fout("#hk", 5.45)

# ---------- title ----------
title = (f'<div style="position:absolute;left:0;right:0;top:370px;text-align:center">'
         f'<div id="tt0" style="font-weight:700;font-size:28px;letter-spacing:.45em;color:{AMBER}">A TERRA FILES SHORT</div>'
         f'<div style="overflow:hidden;margin-top:18px"><div id="tt1" style="font-weight:900;font-size:160px;letter-spacing:.04em;line-height:1;color:{INK}">NICKEL NATION</div></div>'
         f'<div id="ttr" style="margin:28px auto 0;width:560px;height:4px;background:{AMBER};transform-origin:50% 50%"></div>'
         f'<div id="tt2" style="margin-top:26px;font-weight:500;font-size:36px;color:{MUTED}">Indonesia, green gold and the race for the future</div></div>')
clip(5.8, 9.75, title, 6)
fin("#tt0", 5.9, y=10)
wipe("#tt1", 6.0, 0.9)
J.append('tl.fromTo("#ttr",{scaleX:0},{scaleX:1,duration:0.8,ease:"power3.inOut"},6.5);')
fin("#tt2", 6.8)
fout("#tt0, #tt1, #ttr, #tt2", 9.3, 0.4)

# ---------- right-hand graphics column ----------
def col(t0, t1, inner, x=None):
    i = nid("col")
    clip(t0, t1, f'<div id="{i}" style="position:absolute;left:{x}px;top:150px;width:{1840 - x}px">{inner}</div>', 6)
    fout("#" + i, t1 - 0.4)
    return i

# C1: TikTok explainer (s3)
xr = frame(3, 3.70, 16.90, 9.9, label="THE METAL OF THE FUTURE", source="Source: TikTok @biartau3") + 90
col(9.9, 23.1,
    f'<div id="q1" style="font-weight:900;font-size:62px;line-height:1.1">&ldquo;The <span style="color:{AMBER}">petrol</span> of the world&rsquo;s future&rdquo;</div>'
    f'<div id="k1" style="margin-top:46px;font-weight:700;font-size:24px;letter-spacing:.3em;color:{AMBER}">INDONESIA&rsquo;S SHARE OF GLOBAL NICKEL OUTPUT</div>'
    f'<div id="k2" style="margin-top:8px;font-weight:900;font-size:150px;line-height:1">~<span id="k2n">0</span>%</div>'
    f'<div id="k3" style="margin-top:36px;display:flex;gap:18px;align-items:center"><span style="font-weight:600;font-size:28px;color:{MUTED}">Wanted by</span>'
    f'<span id="k3a" style="padding:10px 22px;border:3px solid {INK};font-weight:900;font-size:34px;letter-spacing:.12em">TESLA</span>'
    f'<span id="k3b" style="padding:10px 22px;border:3px solid {INK};font-weight:900;font-size:34px;letter-spacing:.12em">HYUNDAI</span></div>', x=xr)
fin("#q1", ft(3, 4.1) - 0.2)
fin("#k1", ft(3, 9.5) - 0.3, y=10)
fin("#k2", ft(3, 9.5) - 0.2)
counter("k2n", 0, 50, ft(3, 10.3), 1.0, 0)
fin("#k3", ft(3, 12.9), y=10)
fin("#k3a", ft(3, 15.5), y=14)
fin("#k3b", ft(3, 16.2), y=14)

# C2: President Prabowo
xr = frame(1, 19.10, 38.20, 23.4, label="THE PRESIDENT", source="Source: YouTube / Sekretariat Presiden, via tirto.id",
           lt=("PRABOWO SUBIANTO", "President of Indonesia")) + 90
items = [("NICKEL", 25.72), ("GOLD", 27.18), ("COPPER", 28.32), ("RARE EARTHS", 32.68)]
lst = "".join(f'<div id="r{k}" style="display:flex;align-items:center;gap:22px;margin-top:18px">'
              f'<div style="width:46px;height:46px;background:{AMBER};display:flex;align-items:center;justify-content:center;font-weight:900;font-size:30px;color:{NAVY}">+</div>'
              f'<div style="font-weight:900;font-size:58px;letter-spacing:.04em">{w}</div></div>' for k, (w, _) in enumerate(items))
col(23.4, 42.5,
    f'<div id="p0" style="font-weight:700;font-size:24px;letter-spacing:.3em;color:{AMBER}">&ldquo;EVERY MONTH, EVERY WEEK&hellip;&rdquo;</div>'
    f'<div id="p1" style="margin-top:12px;font-weight:900;font-size:66px;line-height:1.08">we discover<br>new wealth</div>'
    f'<div id="p2" style="margin-top:40px;font-weight:700;font-size:24px;letter-spacing:.3em;color:{MUTED}">NEW RESERVES</div>{lst}'
    f'<div id="p3" style="margin-top:34px;font-weight:900;font-size:44px;color:{AMBER}">&ldquo;Luar biasa&rdquo; &mdash; extraordinary</div>', x=xr)
fin("#p0", ft(1, 19.2), y=10)
fin("#p1", ft(1, 22.0))
fin("#p2", ft(1, 24.88) - 0.2, y=10)
for k, (_, t) in enumerate(items):
    fin(f"#r{k}", ft(1, t) - 0.1, y=0, x=-24, d=0.45)
fin("#p3", ft(1, 35.58))

# nb: narrator link over the smelter smoke
pr = (f'<div style="position:absolute;left:0;right:0;top:420px;text-align:center"><div style="overflow:hidden"><div id="pr1" style="font-weight:900;font-size:110px;letter-spacing:.03em">THE PRICE OF A BOOM</div></div></div>')
clip(42.8, 45.2, pr, 6)
wipe("#pr1", 43.0, 0.8)
fout("#pr1", 44.8)

# C3/C4: Minister Bahlil
x3 = frame(2, 0.00, 5.15, 45.3, label="THE MINISTER", source="Source: YouTube / Kementerian ESDM", lt=("BAHLIL LAHADALIA", "Minister of Energy & Mineral Resources"), band=True) + 90
frame(2, 11.60, 23.40, 50.55, label="THE MINISTER", source="Source: YouTube / Kementerian ESDM", band=True)
frame(2, 60.80, 67.70, 62.6, label="THE MINISTER", source="Source: YouTube / Kementerian ESDM", band=True)
col(45.3, 50.5,
    f'<div style="font-weight:700;font-size:24px;letter-spacing:.3em;color:{AMBER}">NICKEL PRICE &middot; US$ PER TON</div>'
    f'<div id="b1" style="margin-top:14px;display:flex;align-items:baseline;gap:28px"><span style="font-weight:800;font-size:70px;color:{MUTED};text-decoration:line-through">16,000</span>'
    f'<span style="font-size:60px;color:{RED};font-weight:900">&darr;</span><span id="b1n" style="font-weight:900;font-size:140px;line-height:1">16,000</span></div>'
    f'<div id="b2" style="margin-top:18px;font-weight:600;font-size:34px;color:{MUTED}">Prices are falling</div>', x=x3)
counter("b1n", 16000, 15800, ft(2, 3.96), 1.0, 0, comma=True)
fin("#b1", 45.6)
fin("#b2", ft(2, 2.5))
BW = 760
col(50.55, 62.35,
    f'<div id="c0" style="font-weight:900;font-size:58px;line-height:1.1">&ldquo;Our production is <span style="color:{AMBER}">flat out</span>&rdquo;</div>'
    f'<div id="c1" style="margin-top:50px;font-weight:700;font-size:24px;letter-spacing:.3em;color:{MUTED}">WORLD DEMAND PER YEAR</div>'
    f'<div id="c1b" style="margin-top:12px;height:64px;width:{BW}px;background:{INK};transform-origin:0 50%;display:flex;align-items:center;padding-left:20px;font-weight:900;font-size:36px;color:{NAVY}">3.5 million t</div>'
    f'<div id="c2" style="margin-top:34px;font-weight:700;font-size:24px;letter-spacing:.3em;color:{AMBER}">OVERSUPPLY</div>'
    f'<div id="c2b" style="margin-top:12px;height:64px;width:{BW * 0.8 / 3.5:.0f}px;background:{RED};transform-origin:0 50%"></div>'
    f'<div id="c2t" style="margin-top:10px;font-weight:900;font-size:60px">~800,000 t</div>', x=x3)
fin("#c0", ft(2, 11.9))
fin("#c1", ft(2, 14.7) - 0.2, y=10)
J.append(f'tl.fromTo("#c1b",{{scaleX:0}},{{scaleX:1,duration:0.9,ease:"power3.out"}},{ft(2, 16.0):.3f});')
fin("#c2", ft(2, 20.4) - 0.2, y=10)
J.append(f'tl.fromTo("#c2b",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"power3.out"}},{ft(2, 22.1):.3f});')
fin("#c2t", ft(2, 22.2), y=10)
col(62.6, 69.5,
    f'<div id="d0" style="font-weight:700;font-size:24px;letter-spacing:.3em;color:{AMBER}">THE PLAN</div>'
    f'<div id="d1" style="margin-top:14px;font-weight:900;font-size:64px;line-height:1.1">Control supply<br>and demand</div>'
    f'<div id="d2" style="margin-top:34px;display:flex;align-items:center;gap:22px"><span style="padding:12px 26px;background:{AMBER};color:{NAVY};font-weight:900;font-size:52px;letter-spacing:.1em">RKAB</span>'
    f'<span style="font-weight:600;font-size:30px;line-height:1.3;color:{MUTED}">government-approved<br>mining work plans &amp; quotas</span></div>', x=x3)
fin("#d0", 62.7, y=10)
fin("#d1", ft(2, 62.0) - 0.2)
fin("#d2", ft(2, 64.16) - 0.1)

# C5: Prabowo, the key
xr = frame(1, 44.75, 47.30, 69.8, label="THE PRESIDENT", source="Source: YouTube / Sekretariat Presiden, via tirto.id") + 90
col(69.8, 72.5,
    f'<div id="e0" style="font-weight:900;font-size:84px;line-height:1.08">&ldquo;The key is<br><span style="color:{AMBER}">working together.</span>&rdquo;</div>'
    f'<div id="e1q" style="margin-top:24px;font-weight:600;font-size:30px;color:{MUTED}">&mdash; President Prabowo Subianto</div>', x=xr)
fin("#e0", ft(1, 44.84))
fin("#e1q", ft(1, 46.0))

# end slate
endg = (f'<div style="position:absolute;left:0;right:0;top:350px;text-align:center">'
        f'<div style="overflow:hidden"><div id="z1" style="font-weight:900;font-size:130px;letter-spacing:.04em;line-height:1">NICKEL NATION</div></div>'
        f'<div id="z2" style="margin:26px auto 0;width:440px;height:4px;background:{AMBER}"></div>'
        f'<div id="z3" style="margin-top:24px;display:inline-flex;align-items:center;gap:16px;font-weight:800;font-size:30px;letter-spacing:.3em;color:{INK}">'
        f'<span style="width:34px;height:34px;border:5px solid {AMBER};border-radius:50%;display:inline-block;box-sizing:border-box"></span>A TERRA FILES SHORT</div>'
        f'<div id="z4" style="margin-top:100px;font-weight:500;font-size:19px;line-height:1.6;letter-spacing:.06em;color:rgba(255,255,255,.55)">'
        f'Clips: Sekretariat Presiden via tirto.id &middot; Kementerian ESDM &middot; TikTok @biartau3, @naiiti<br>Narration: AI voice &middot; English subtitles translated from Bahasa Indonesia</div></div>')
clip(72.7, TOTAL, endg, 6)
wipe("#z1", 72.9, 0.9)
J.append('tl.fromTo("#z2",{scaleX:0},{scaleX:1,duration:0.8,ease:"power3.inOut"},73.4);')
fin("#z3", 73.8)
fin("#z4", 74.4, y=0)

# ---------- subtitles (English) ----------
SUB = [  # (film start, film end, text, speaker-is-clip)
    (2.75, 5.85, "In Halmahera, miners call it green gold.", 0),
    (ft(3, 3.78), ft(3, 6.0), "Nickel: the petrol of the world's future.", 1),
    (ft(3, 6.52), ft(3, 9.3), "Today Indonesia is the world's nickel king.", 1),
    (ft(3, 9.5), ft(3, 12.8), "We hold about 50% of global nickel output.", 1),
    (ft(3, 12.94), ft(3, 14.85), "Indonesian nickel is fought over", 1),
    (ft(3, 14.85), ft(3, 16.85), "by giants like Tesla and Hyundai.", 1),
    (ft(1, 19.2), ft(1, 21.64), "Every month, every week,", 1),
    (ft(1, 21.64), ft(1, 24.88), "we discover new wealth, new wealth.", 1),
    (ft(1, 24.88), ft(1, 27.7), "Reserves of nickel, reserves of gold,", 1),
    (ft(1, 27.8), ft(1, 31.7), "reserves of copper,", 1),
    (ft(1, 31.9), ft(1, 34.5), "our rare earth reserves.", 1),
    (ft(1, 35.58), ft(1, 38.15), "Extraordinary. Extraordinary.", 1),
    (42.85, 45.1, "But every rush has a price.", 0),
    (ft(2, 0.0), ft(2, 5.1), "The nickel price is now below 16,000: 15,800.", 1),
    (ft(2, 11.68), ft(2, 13.4), "Because our production is flat out.", 1),
    (ft(2, 14.7), ft(2, 18.9), "Total world demand is only 3.5 million a year.", 1),
    (ft(2, 20.02), ft(2, 23.35), "Now there's an oversupply of almost 800,000 tons.", 1),
    (ft(2, 60.88), ft(2, 63.9), "The strategy to control supply and demand", 1),
    (ft(2, 63.9), ft(2, 67.6), "through the RKAB for nickel: do it.", 1),
    (ft(1, 44.84), ft(1, 47.2), "The key is working together.", 1),
    (72.75, 75.4, "Indonesia holds the metal of the future.", 0),
    (75.5, 78.5, "Now, it must decide how to use it.", 0),
]
for a, b, txt, iv in SUB:
    i = nid("sb")
    col_ = "#FFE2B0" if iv else INK
    H.append(f'<div class="clip" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="9" style="position:absolute;left:0;right:0;bottom:96px;text-align:center">'
             f'<span id="{i}" style="display:inline-block;padding:8px 22px;background:rgba(0,0,0,.6);font-weight:600;font-size:40px;color:{col_};text-shadow:0 2px 8px rgba(0,0,0,.6)">{E(txt)}</span></div>')
json.dump(SUB, open(f"{D}/subs.json", "w"))

doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="assets/vendor/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ margin:0; width:1920px; height:1080px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1920px; height:1080px; overflow:hidden; font-family:Inter, sans-serif; color:{INK}; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080" data-fps="30">
{chr(10).join(H)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(J)}
tl.set({{}}, {{}}, {TOTAL});
window.__timelines["main"] = tl;
</script>
</body>
</html>'''
open(f"{P}/index.html", "w").write(doc)
print("ok elements", n[0])
