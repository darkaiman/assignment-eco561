#!/usr/bin/env python3
"""HyperFrames composition for the 'THE NICKEL RUSH' nature-documentary insert (1920x1080, 114 s)."""
import json, os, html, shutil

R = "/tmp/claude-0/s/317471920685/scratchpad"
P = f"{R}/hf/nk"
os.makedirs(f"{P}/assets/vendor", exist_ok=True)
os.makedirs(f"{P}/assets/video", exist_ok=True)
shutil.copy(f"{R}/hf/node_modules/gsap/dist/gsap.min.js", f"{P}/assets/vendor/gsap.min.js")
dst = f"{P}/assets/video/broll.mp4"
if os.path.exists(dst):
    os.remove(dst)
os.link(f"{R}/nk/broll.mp4", dst)
for f in ("hyperframes.json", "package.json"):
    shutil.copy(f"{R}/hf/teaser/{f}", f"{P}/{f}")
MAP = json.load(open(f"{R}/hf/map.json"))
W = json.load(open(f"{R}/nk/words.json"))
E = html.escape
TOTAL = 80.0
V = {"n2": 6.9, "n3": 11.8, "n4": 20.1, "n5": 28.4, "i1": 34.9, "n6": 42.2,
     "i2": 50.2, "n7": 59.6, "i3": 66.0, "n8": 73.4}
json.dump(V, open(f"{R}/nk/voice_times.json", "w"))

def wt(line, word_idx):  # film time of a word
    return V[line] + W[line][word_idx][1]

NAVY = "#0A1426"; INK = "#F3F6FA"; MUTED = "#B4C0D3"; TEAL = "#21C7D0"; AMBER = "#E8A33D"

H = []   # html
J = []   # js
n = [0]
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

def counter(el, a, b, t, d, dec, pre="", suf=""):
    o = nid("o")
    J.append(f'const {o}={{v:{a}}}; tl.fromTo({o},{{v:{a}}},{{v:{b},duration:{d},ease:"power2.out",onUpdate:()=>{{document.querySelector("#{el}").textContent="{pre}"+{o}.v.toFixed({dec})+"{suf}";}}}},{t:.3f});')

# ---------- base: b-roll, grade, letterbox ----------
H.append(f'<video id="broll" class="clip" data-start="0" data-duration="{TOTAL}" data-media-start="0" data-track-index="1" muted playsinline src="assets/video/broll.mp4" style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover"></video>')
clip(0, TOTAL, '<div id="vig" style="position:absolute;inset:0;background:radial-gradient(130% 100% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%)"></div>'
     '<div id="dim" style="position:absolute;inset:0;background:#050B16;opacity:0"></div>', 2)
clip(0, TOTAL, '<div style="position:absolute;left:0;right:0;top:0;height:64px;background:#000"></div><div style="position:absolute;left:0;right:0;bottom:0;height:64px;background:#000"></div>'
     '<div id="blk" style="position:absolute;inset:0;background:#000"></div>', 9)
J.append('tl.fromTo("#blk",{opacity:1},{opacity:0,duration:1.2,ease:"power1.out"},0.2);')
J.append(f'tl.to("#blk",{{opacity:1,duration:1.0,ease:"power1.in"}},{TOTAL - 1.0:.3f});')
# dim the footage under the data-heavy beats
for a, b, o in ((2.5, 6.9, .45), (20.0, 34.6, .72), (42.2, 49.9, .35), (59.5, 65.8, .5), (73.4, None, .6)):
    J.append(f'tl.to("#dim",{{opacity:{o},duration:0.8,ease:"power2.inOut"}},{a:.3f});')
    if b: J.append(f'tl.to("#dim",{{opacity:0,duration:0.8,ease:"power2.inOut"}},{b - 0.8:.3f});')

# ---------- channel ident ----------
logo = (f'<div style="position:absolute;left:0;right:0;top:430px;display:flex;flex-direction:column;align-items:center">'
        f'<div id="lg1" style="display:flex;align-items:center;gap:26px">'
        f'<div id="lgbox" style="width:74px;height:74px;border:6px solid {AMBER};border-radius:50%;position:relative">'
        f'<div style="position:absolute;left:12px;right:12px;top:28px;height:6px;background:{AMBER}"></div></div>'
        f'<div style="font-weight:900;font-size:76px;letter-spacing:.22em;color:{INK}">TERRA&nbsp;FILES</div></div>'
        f'<div id="lg2" style="margin-top:22px;font-weight:600;font-size:26px;letter-spacing:.5em;color:{MUTED}">PRESENTS</div></div>')
clip(0.2, 2.7, logo, 5)
fin("#lg1", 0.4, y=0, d=0.9)
J.append('tl.fromTo("#lgbox",{rotation:-90,scale:.6},{rotation:0,scale:1,duration:1.0,ease:"power3.out"},0.4);')
fin("#lg2", 0.9, y=10)
fout("#lg1, #lg2", 2.15, 0.4)

# ---------- title ----------
title = (f'<div style="position:absolute;left:0;right:0;top:380px;text-align:center">'
         f'<div id="tt0" style="font-weight:700;font-size:28px;letter-spacing:.45em;color:{AMBER}">A TERRA FILES SHORT</div>'
         f'<div style="overflow:hidden;margin-top:18px"><div id="tt1" style="font-weight:900;font-size:150px;letter-spacing:.04em;line-height:1;color:{INK}">THE NICKEL RUSH</div></div>'
         f'<div id="ttr" style="margin:28px auto 0;width:520px;height:4px;background:{AMBER};transform-origin:50% 50%"></div>'
         f'<div id="tt2" style="margin-top:26px;font-weight:500;font-size:36px;color:{MUTED}">How the &ldquo;devil&rsquo;s copper&rdquo; became Indonesia&rsquo;s fortune</div></div>')
clip(2.6, 6.8, title, 5)
fin("#tt0", 2.7, y=10)
wipe("#tt1", 2.8, 0.9)
J.append('tl.fromTo("#ttr",{scaleX:0},{scaleX:1,duration:0.8,ease:"power3.inOut"},3.3);')
fin("#tt2", 3.6)
fout("#tt0, #tt1, #ttr, #tt2", 6.25, 0.45)

# ---------- chapter tags ----------
for (a, b, k, txt) in ((6.7, 19.95, "01", "THE DISCOVERY"), (20.0, 41.95, "02", "THE RESERVE"),
                       (42.0, 59.45, "03", "THE BAN"), (59.5, 73.3, "04", "THE NEW RACE")):
    i = nid("ch")
    clip(a, b, f'<div id="{i}" style="position:absolute;left:80px;top:104px;display:flex;align-items:center;gap:16px;font-weight:800;font-size:22px;letter-spacing:.24em;color:{INK};text-shadow:0 2px 10px rgba(0,0,0,.6)">'
              f'<span style="color:{AMBER}">PART {k}</span><span style="width:40px;height:2px;background:{AMBER}"></span><span>{txt}</span></div>', 6)
    fin("#" + i, a + 0.2, y=0, x=-20)
    fout("#" + i, b - 0.5)

# ---------- side card helper ----------
def side_card(t0, t1, inner_html, ids, right=True):
    x = "right:90px" if right else "left:90px"
    box = nid("sc")
    clip(t0, t1, f'<div id="{box}" style="position:absolute;{x};top:230px;width:780px;padding:40px 44px;background:rgba(6,12,24,.72);border-left:6px solid {AMBER};backdrop-filter:blur(6px)">{inner_html}</div>', 5)
    J.append(f'tl.fromTo("#{box}",{{opacity:0,x:{40 if right else -40}}},{{opacity:1,x:0,duration:0.7,ease:"power3.out"}},{t0 + 0.05:.3f});')
    fout("#" + box, t1 - 0.45)

# n2: Kupfernickel
t = wt("n2", 5)
side_card(t - 0.3, V["n3"] - 0.1,
          f'<div style="font-weight:700;font-size:24px;letter-spacing:.3em;color:{AMBER}">GERMAN MINERS&rsquo; NAME</div>'
          f'<div style="overflow:hidden;margin-top:14px"><div id="kw1" style="font-weight:900;font-size:80px;letter-spacing:0;color:{INK}">KUPFERNICKEL</div></div>'
          f'<div id="kw2" style="margin-top:12px;font-weight:500;font-size:38px;color:{MUTED}">= &ldquo;the devil&rsquo;s copper&rdquo;</div>'
          f'<div id="kw3" style="margin-top:26px;font-weight:500;font-size:28px;line-height:1.35;color:{MUTED}">Looked like copper ore &mdash; but gave no copper.</div>', [], right=True)
wipe("#kw1", t - 0.1)
fin("#kw2", wt("n2", 9))
fin("#kw3", wt("n2", 10) + 0.4)

# n3: 1751 + element tile
t = wt("n3", 1)
side_card(t - 0.3, V["n3"] + 8.2,
          f'<div style="display:flex;gap:36px;align-items:flex-start">'
          f'<div id="el" style="flex:none;width:190px;height:220px;border:4px solid {INK};position:relative;background:rgba(232,163,61,.12)">'
          f'<div style="position:absolute;left:14px;top:10px;font-weight:700;font-size:30px">28</div>'
          f'<div style="position:absolute;left:0;right:0;top:52px;text-align:center;font-weight:900;font-size:96px;color:{AMBER}">Ni</div>'
          f'<div style="position:absolute;left:0;right:0;bottom:30px;text-align:center;font-weight:600;font-size:24px">Nickel</div>'
          f'<div style="position:absolute;left:0;right:0;bottom:6px;text-align:center;font-weight:400;font-size:18px;color:{MUTED}">58.693</div></div>'
          f'<div><div style="overflow:hidden"><div id="yr" style="font-weight:900;font-size:120px;line-height:1;color:{INK}">1751</div></div>'
          f'<div id="who" style="margin-top:16px;font-weight:800;font-size:40px;line-height:1.15">Axel Fredrik Cronstedt</div>'
          f'<div id="who2" style="margin-top:10px;font-weight:500;font-size:30px;line-height:1.3;color:{MUTED}">Swedish chemist &middot; isolates and names a new element</div></div></div>', [], right=True)
wipe("#yr", t)
fin("#who", wt("n3", 5))
fin("#who2", wt("n3", 8))
J.append(f'tl.fromTo("#el",{{opacity:0,rotationY:-80,transformPerspective:800}},{{opacity:1,rotationY:0,duration:0.9,ease:"power3.out"}},{wt("n3", 15) - 0.3:.3f});')

# ---------- map (n4) ----------
m = MAP["indo_panel"]
def mpaths():
    out = []
    for k, d in m["countries"].items():
        if k == "Indonesia":
            out.append(f'<path d="{d}" style="fill:rgba(232,163,61,.25);stroke:{AMBER};stroke-width:1.6"/>')
        else:
            out.append(f'<path d="{d}" style="fill:rgba(255,255,255,.05);stroke:rgba(255,255,255,.22);stroke-width:.8"/>')
    return "".join(out)
mx, my = m["pts"]["Morowali"]
kx, ky = m["pts"]["Karawang"]
mapg = (f'<div id="mapg" style="position:absolute;left:40px;top:170px;width:{m["W"]}px;height:{m["H"]}px">'
        f'<svg width="{m["W"]}" height="{m["H"]}" viewBox="0 0 {m["W"]} {m["H"]}">{mpaths()}'
        f'<circle id="mr" cx="{mx}" cy="{my}" r="16" style="fill:none;stroke:{AMBER};stroke-width:3"/><circle id="md" cx="{mx}" cy="{my}" r="9" style="fill:{INK}"/></svg>'
        f'<div id="ml" style="position:absolute;left:{mx + 30}px;top:{my - 26}px;padding:6px 14px;border-left:4px solid {AMBER};background:rgba(6,12,24,.85);font-weight:700;font-size:28px;white-space:nowrap">SULAWESI &middot; Morowali</div></div>')
stats = (f'<div style="position:absolute;left:1150px;top:250px;width:680px">'
         f'<div id="s0" style="font-weight:700;font-size:24px;letter-spacing:.3em;color:{AMBER}">INDONESIA&rsquo;S NICKEL RESERVES</div>'
         f'<div id="s1" style="margin-top:12px;font-weight:900;font-size:150px;line-height:1;letter-spacing:-.02em"><span id="s1n">0</span><span style="font-size:90px">%+</span></div>'
         f'<div id="s1l" style="font-weight:600;font-size:34px;color:{MUTED}">of the world&rsquo;s reserves</div>'
         f'<div id="s2" style="margin-top:44px;font-weight:900;font-size:88px;line-height:1">~<span id="s2n">0</span> million t</div>'
         f'<div id="s2l" style="margin-top:6px;font-weight:600;font-size:30px;color:{MUTED}">still under the ground</div></div>')
clip(V["n4"], V["n5"] - 0.1, mapg + stats, 5)
J.append(f'tl.fromTo("#mapg",{{opacity:0,clipPath:"inset(0% 100% 0% 0%)"}},{{opacity:1,clipPath:"inset(0% 0% 0% 0%)",duration:1.2,ease:"power3.inOut"}},{V["n4"] + 0.1:.3f});')
J.append(f'tl.fromTo("#mapg",{{scale:1,transformOrigin:"{mx:.0f}px {my:.0f}px"}},{{scale:1.18,duration:8.2,ease:"power1.inOut"}},{V["n4"]:.3f});')
J.append(f'tl.fromTo("#md",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:0.4,ease:"back.out(2)"}},{V["n4"] + 1.2:.3f});')
J.append(f'tl.fromTo("#mr",{{scale:.6,opacity:1,transformOrigin:"50% 50%"}},{{scale:3.2,opacity:0,duration:1.4,ease:"power2.out",repeat:4}},{V["n4"] + 1.3:.3f});')
fin("#ml", V["n4"] + 1.5, y=0, x=-14)
fin("#s0", wt("n4", 3) - 0.4, y=10)
fin("#s1", wt("n4", 3) - 0.2)
counter("s1n", 0, 40, wt("n4", 5), 1.2, 0)
fin("#s1l", wt("n4", 9) - 0.2)
fin("#s2", wt("n4", 12) - 0.2)
counter("s2n", 0, 50, wt("n4", 13), 1.0, 0)
fin("#s2l", wt("n4", 16))
fout("#mapg, #s0, #s1, #s1l, #s2, #s2l", V["n5"] - 0.6, 0.45)

# ---------- 54% (n5) ----------
RR = 190; C = 2 * 3.14159265 * RR
donut = (f'<div id="dn" style="position:absolute;left:300px;top:250px;width:460px;height:460px">'
         f'<svg width="460" height="460" viewBox="0 0 460 460"><circle cx="230" cy="230" r="{RR}" fill="none" stroke="rgba(255,255,255,.12)" stroke-width="40"/>'
         f'<circle id="arc" cx="230" cy="230" r="{RR}" fill="none" stroke="{AMBER}" stroke-width="40" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}" transform="rotate(-90 230 230)"/></svg>'
         f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><span id="dnn" style="font-weight:900;font-size:130px">0%</span></div></div>'
         f'<div style="position:absolute;left:880px;top:330px;width:900px">'
         f'<div id="d0" style="font-weight:700;font-size:26px;letter-spacing:.3em;color:{AMBER}">2023 &middot; WORLD NICKEL OUTPUT</div>'
         f'<div id="d1" style="margin-top:16px;font-weight:900;font-size:70px;line-height:1.08">More than half came<br>from one country</div>'
         f'<div id="d2" style="margin-top:26px;font-weight:600;font-size:36px;color:{MUTED}">Indonesia &middot; 2.03 million tons</div></div>')
clip(V["n5"], V["i1"] - 0.2, donut, 5)
t = wt("n5", 4)
fin("#dn", V["n5"] + 0.1, y=0)
J.append(f'tl.fromTo("#arc",{{attr:{{"stroke-dashoffset":{C:.1f}}}}},{{attr:{{"stroke-dashoffset":{C * 0.46:.1f}}},duration:1.6,ease:"power2.out"}},{t - 0.4:.3f});')
counter("dnn", 0, 54, t - 0.4, 1.6, 0, suf="%")
fin("#d0", V["n5"] + 0.4, y=10)
fin("#d1", V["n5"] + 0.8)
fin("#d2", t + 1.2)
fout("#dn, #d0, #d1, #d2", V["i1"] - 0.6, 0.4)

# ---------- interviews ----------
def interview(line, role, place, t1):
    t0 = V[line]
    box = nid("iv"); wv = nid("wv")
    bars = "".join(f'<div class="wb" style="width:6px;height:{14 + (k * 37) % 30}px;background:{AMBER};border-radius:3px"></div>' for k in range(14))
    clip(t0 - 0.4, t1, f'<div id="{box}" style="position:absolute;left:90px;top:640px;display:flex;align-items:stretch">'
         f'<div style="width:8px;background:{AMBER}"></div>'
         f'<div style="padding:18px 30px 20px;background:rgba(6,12,24,.86)">'
         f'<div style="display:flex;align-items:center;gap:14px;font-weight:800;font-size:20px;letter-spacing:.28em;color:{AMBER}">'
         f'<svg width="22" height="30" viewBox="0 0 22 30"><rect x="6" y="1" width="10" height="18" rx="5" fill="{AMBER}"/><path d="M2 14a9 9 0 0 0 18 0M11 23v6" stroke="{AMBER}" stroke-width="2.5" fill="none"/></svg>INTERVIEW</div>'
         f'<div style="margin-top:8px;font-weight:800;font-size:44px;color:{INK}">{E(role)}</div>'
         f'<div style="margin-top:2px;font-weight:500;font-size:26px;color:{MUTED}">{E(place)}</div></div>'
         f'<div id="{wv}" style="display:flex;align-items:center;gap:6px;padding:0 26px;background:rgba(6,12,24,.6)">{bars}</div></div>', 7)
    J.append(f'tl.fromTo("#{box}",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.6,ease:"power3.out"}},{t0 - 0.35:.3f});')
    J.append(f'tl.fromTo("#{wv} .wb",{{scaleY:.3}},{{scaleY:1.4,duration:0.22,ease:"sine.inOut",yoyo:true,repeat:{int((t1 - t0) / 0.22)},stagger:{{each:0.05,from:"center"}}}},{t0:.3f});')
    fout("#" + box, t1 - 0.4)

interview("i1", "Mining geologist", "On Indonesia's laterite nickel", V["i1"] + 7.2)
interview("i2", "Battery engineer", "On nickel in EV batteries", V["i2"] + 9.3)
interview("i3", "Energy economist", "On investment in Indonesia", V["i3"] + 7.4)

# i2 mini diagram: nickel -> cathode -> cell -> EV
steps = ["NICKEL", "CATHODE", "LI-ION CELL", "ELECTRIC CAR"]
dg = '<div style="position:absolute;right:90px;top:170px;display:flex;align-items:center;gap:14px">'
for k, s in enumerate(steps):
    dg += f'<div id="dg{k}" style="padding:14px 20px;background:rgba(6,12,24,.82);border:2px solid {AMBER if k == 0 else "rgba(255,255,255,.35)"};font-weight:800;font-size:24px;letter-spacing:.12em">{s}</div>'
    if k < 3:
        dg += f'<div id="da{k}" style="font-weight:900;font-size:30px;color:{AMBER}">&rarr;</div>'
dg += "</div>"
clip(V["i2"] + 0.6, V["i2"] + 9.3, dg, 6)
for k, wi in enumerate((0, 4, 8, 20)):
    fin(f"#dg{k}", wt("i2", wi) - 0.1, y=12, d=0.45)
    if k < 3:
        fin(f"#da{k}", wt("i2", wi) + 0.2, y=0, d=0.3)
fout(",".join(f"#dg{k}" for k in range(4)) + "," + ",".join(f"#da{k}" for k in range(3)), V["i2"] + 8.8)

# ---------- n6: export ban stamp + smelters ----------
stamp = (f'<div id="st" style="position:absolute;right:120px;top:210px;padding:26px 40px;border:8px solid {AMBER};transform:rotate(-6deg);background:rgba(6,12,24,.55)">'
         f'<div style="font-weight:900;font-size:110px;line-height:1;color:{AMBER}">2020</div>'
         f'<div style="font-weight:900;font-size:44px;letter-spacing:.06em;color:{INK}">RAW ORE EXPORT BAN</div></div>'
         f'<div id="sm" style="position:absolute;right:120px;top:600px;text-align:right">'
         f'<div style="font-weight:700;font-size:26px;letter-spacing:.3em;color:{AMBER}">NICKEL SMELTERS</div>'
         f'<div style="margin-top:6px;font-weight:900;font-size:130px;line-height:1"><span style="color:{MUTED}">2</span> <span style="font-size:80px;color:{AMBER}">&rarr;</span> <span id="smn">2</span></div></div>')
clip(V["n6"], V["n6"] + 7.9, stamp, 5)
J.append(f'tl.fromTo("#st",{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:0.35,ease:"power4.in"}},{wt("n6", 3) - 0.2:.3f});')
fin("#sm", wt("n6", 10) - 0.3)
counter("smn", 2, 43, wt("n6", 14), 0.9, 0)
fout("#st, #sm", V["n6"] + 7.5)

# ---------- n7: value added + Karawang ----------
va = (f'<div id="va" style="position:absolute;left:90px;top:220px">'
      f'<div style="font-weight:700;font-size:26px;letter-spacing:.3em;color:{AMBER}">NICKEL VALUE ADDED</div>'
      f'<div style="margin-top:10px;display:flex;align-items:baseline;gap:30px">'
      f'<div style="font-weight:800;font-size:74px;color:{MUTED}">$1.4B</div><div style="font-size:60px;color:{AMBER};font-weight:900">&rarr;</div>'
      f'<div id="van" style="font-weight:900;font-size:150px;line-height:1">$1.4B</div></div></div>')
kar = (f'<div id="kmap" style="position:absolute;left:820px;top:300px;width:{m["W"]}px;height:{m["H"]}px">'
       f'<svg width="{m["W"]}" height="{m["H"]}" viewBox="0 0 {m["W"]} {m["H"]}">{mpaths()}'
       f'<circle id="kr" cx="{kx}" cy="{ky}" r="16" style="fill:none;stroke:{AMBER};stroke-width:3"/><circle id="kd" cx="{kx}" cy="{ky}" r="9" style="fill:{INK}"/></svg></div>'
       f'<div id="kl" style="position:absolute;left:90px;top:560px;width:720px;padding:22px 30px;border-left:6px solid {AMBER};background:rgba(6,12,24,.82)">'
       f'<div style="font-weight:900;font-size:56px">KARAWANG</div>'
       f'<div style="margin-top:6px;font-weight:600;font-size:30px;line-height:1.3;color:{MUTED}">First EV battery cell plant in Southeast Asia</div></div>')
clip(V["n7"] - 0.2, V["n7"] + 6.3, kar, 5)
J.append(f'tl.fromTo("#kmap",{{opacity:0,scale:.94}},{{opacity:1,scale:1,duration:0.9,ease:"power3.out"}},{wt("n7", 1) - 0.6:.3f});')
J.append(f'tl.fromTo("#kd",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:0.4,ease:"back.out(2)"}},{wt("n7", 1):.3f});')
J.append(f'tl.fromTo("#kr",{{scale:.6,opacity:1,transformOrigin:"50% 50%"}},{{scale:3.2,opacity:0,duration:1.4,ease:"power2.out",repeat:3}},{wt("n7", 1) + 0.1:.3f});')
fin("#kl", wt("n7", 1) + 0.2, y=0, x=-20)
fout("#kmap, #kl", V["n7"] + 5.9)

# ---------- end slate ----------
endg = (f'<div style="position:absolute;left:0;right:0;top:380px;text-align:center">'
        f'<div style="overflow:hidden"><div id="e1" style="font-weight:900;font-size:120px;letter-spacing:.04em;line-height:1">THE NICKEL RUSH</div></div>'
        f'<div id="e2" style="margin:26px auto 0;width:420px;height:4px;background:{AMBER}"></div>'
        f'<div id="e3" style="margin-top:24px;display:inline-flex;align-items:center;gap:16px;font-weight:800;font-size:30px;letter-spacing:.3em;color:{INK}">'
        f'<span style="width:34px;height:34px;border:5px solid {AMBER};border-radius:50%;display:inline-block;box-sizing:border-box"></span>A TERRA FILES SHORT</div>'
        f'<div id="e4" style="margin-top:110px;font-weight:500;font-size:20px;letter-spacing:.08em;color:rgba(255,255,255,.55)">Interviews dramatised with AI voices &middot; Facts from the presentation script</div></div>')
clip(73.4, TOTAL, endg, 5)
wipe("#e1", 73.6, 0.9)
J.append('tl.fromTo("#e2",{scaleX:0},{scaleX:1,duration:0.8,ease:"power3.inOut"},74.1);')
fin("#e3", 74.5)
fin("#e4", 75.1, y=0)

# ---------- subtitles ----------
FIX = {"Kronstedt": "Cronstedt", "Frederick": "Fredrik", "ion": "-ion"}
def tokens(line):
    out = []
    ws = list(W[line]); k = 0
    while k < len(ws):
        w, s, e = ws[k]; k += 1
        if w == "cup" and k + 1 < len(ws):
            out.append(("Kupfernickel,", s, ws[k + 1][2])); k += 2; continue
        w = FIX.get(w, w)
        if out and (w.startswith(".") or w == "%" or w.startswith("-")):
            p = out[-1]; out[-1] = (p[0] + w, p[1], e); continue
        out.append((w, s, e))
    return out
cues = []
for line in V:
    tk = tokens(line); cur = []
    for k, (w, s, e) in enumerate(tk):
        cur.append((w, s, e))
        txt = " ".join(x[0] for x in cur)
        nxt = tk[k + 1][0] if k + 1 < len(tk) else None
        if nxt is None or len(txt + " " + nxt) > 44 or (w[-1] in ".,?" and len(txt) > 22):
            cues.append([V[line] + cur[0][1], V[line] + e, txt, line[0] == "i"])
            cur = []
for k, c in enumerate(cues):
    end = c[1] + 0.3
    if k + 1 < len(cues):
        end = min(end, cues[k + 1][0] - 0.03)
    c[1] = end
for a, b, txt, iv in cues:
    i = nid("sb")
    col = "#FFE2B0" if iv else INK
    H.append(f'<div class="clip" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="8" style="position:absolute;left:0;right:0;bottom:96px;text-align:center">'
             f'<span id="{i}" style="display:inline-block;padding:8px 22px;background:rgba(0,0,0,.55);font-weight:600;font-size:40px;color:{col};{"font-style:italic;" if iv else ""}text-shadow:0 2px 8px rgba(0,0,0,.6)">{E(txt)}</span></div>')
json.dump(cues, open(f"{R}/nk/cues.json", "w"), indent=0)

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
print("cues", len(cues), "elements", n[0])
