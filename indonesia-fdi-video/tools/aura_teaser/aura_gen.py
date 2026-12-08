#!/usr/bin/env python3
"""AURA sneak peek: vertical 1080x1920 teaser of the real presentation.
Each speaker gets a name slam, then their coolest lines in their own voice, dark cinematic grade,
word-by-word captions, flash cuts, and a 'watch the full presentation' end card."""
import json, os, html, shutil

R = "/tmp/claude-0/s/317471920685/scratchpad"
PROJ = f"{R}/hf/aura"
os.makedirs(PROJ, exist_ok=True)
if not os.path.exists(f"{PROJ}/assets"):
    os.symlink(f"{R}/hf/doc/assets", f"{PROJ}/assets")
FACES = [f for f in json.load(open(f"{R}/build/faces.json")) if f[1] is not None]
TR = json.load(open(f"{R}/transcript.json"))
WORDS = [w for s in TR for w in s["words"]]
W, H, FPS = 1080, 1920, 30
INK = "#F5F3EE"; GOLD = "#F2B544"; MUTED = "#A9A49A"
E = html.escape
def q(t): return round(round(t * FPS) / FPS, 4)
FIX = {"plan": "plant", "nickels": "nickel"}

SPK = {1: ("AIMAN SHAFIQ", "THE PRIME MINISTER"), 2: ("FARIS", "THE DEPUTY PRIME MINISTER"),
       3: ("AININ SOFIYA", "THE MINISTER"), 4: ("NUR ISKANDAR", "THE GOVERNMENT WHIP")}
HL = {"rock.", "rich", "decision,", "game.", "nickel,", "here.", "myself.", "imagination.", "green.", "coal",
      "now.", "not.", "case,", "nickel"}
# ("clip", spk, a, b, aura_word) | ("card", spk) | ("title",)
SEQ = [("clip", 1, 0.00, 6.25, None), ("title",),
       ("card", 1), ("clip", 1, 133.58, 137.22, None), ("clip", 1, 137.26, 141.25, "game."),
       ("card", 2), ("clip", 2, 170.86, 173.45, None), ("clip", 2, 272.00, 275.92, "myself."),
       ("card", 3), ("clip", 3, 306.45, 308.70, None), ("clip", 3, 422.40, 425.35, "green."),
       ("card", 4), ("clip", 4, 528.15, 534.05, None), ("clip", 4, 563.40, 569.20, "not."),
       ("clip", 4, 579.27, 581.30, None)]
CARD_D, TITLE_D, END_D = 1.0, 1.5, 5.0

hp, js = [], []
def a(s): js.append(s)
uid = [0]
def nid(p):
    uid[0] += 1; return f"{p}{uid[0]}"

def face(a_, b_):
    fs = [f for f in FACES if a_ - 0.5 <= f[0] <= b_ + 0.5]
    if not fs: return 0.5, 0.42
    fs.sort(key=lambda f: f[1]); fx = fs[len(fs) // 2][1]
    fs.sort(key=lambda f: f[2]); fy = fs[len(fs) // 2][2]
    return fx, fy

def words_in(a_, b_):
    out = []
    for w in WORDS:
        if w["s"] >= a_ - 0.05 and w["e"] <= b_ + 0.08:
            t = w["w"].strip(); core = t.strip(".,?!").lower()
            if core in FIX: t = t.lower().replace(core, FIX[core])
            out.append([t, w["s"], w["e"]])
    return out

def chunks(ws, n=4):
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= n or w[0][-1:] in ".,?!": out.append(cur); cur = []
    if cur: out.append(cur)
    # merge single-word chunks into the next one where it stays short
    m = []
    for c in out:
        if m and len(m[-1]) == 1 and len(m[-1]) + len(c) <= 4: m[-1] = m[-1] + c
        else: m.append(c)
    return m

T = 0.0; cuts = []; timing = []; ci = 0
for item in SEQ:
    t0 = q(T)
    if item[0] == "clip":
        _, spk, sa, sb, aura = item
        d = q(sb - sa); fx, fy = face(sa, sb)
        s0 = [1.10, 1.24][ci % 2]; ci += 1
        wrap, mv, pn = nid("vw"), nid("mv"), nid("pn")
        ox, oy = fx * W, fy * H
        hp.append(f'<div id="{wrap}" style="position:absolute;inset:0;overflow:hidden">'
                  f'<div id="{pn}" style="position:absolute;inset:0;transform-origin:{ox:.0f}px {oy:.0f}px">'
                  f'<div id="{mv}" class="grade" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;transform-origin:{ox:.0f}px {oy:.0f}px">'
                  f'<video id="{nid("v")}" class="clip" data-start="{t0}" data-duration="{d}" data-media-start="{sa}" data-track-index="1" muted playsinline '
                  f'src="assets/video/speakers.mp4" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;object-fit:fill"></video></div></div></div>')
        a(f'tl.fromTo("#{mv}",{{scale:{s0}}},{{scale:{s0 + 0.07:.2f},duration:{d},ease:"none"}},{t0:.3f});')
        ws = words_in(sa, sb)
        # captions
        chs = chunks(ws)
        for k, cw in enumerate(chs):
            nxt = chs[k + 1][0][1] - sa + t0 - 0.03 if k + 1 < len(chs) else 1e9
            cs = q(max(cw[0][1] - sa + t0 - 0.05, t0)); ce = q(min(cw[-1][2] - sa + t0 + 0.25, t0 + d, nxt))
            if ce - cs < 0.2: continue
            cc = nid("cp")
            spans = "".join(f'<span id="{cc}w{j}" class="w{" hl" if w[0].lower() in HL else ""}">{E(w[0].upper())}</span> ' for j, w in enumerate(cw))
            hp.append(f'<div id="{cc}" class="clip cap" data-start="{cs}" data-duration="{q(ce - cs)}" data-track-index="3"><div class="capi">{spans}</div></div>')
            for j, w in enumerate(cw):
                tw = max(q(w[1] - sa + t0 - 0.03), cs)
                a(f'tl.fromTo("#{cc}w{j}",{{opacity:0.0,y:26,scale:1.25}},{{opacity:1,y:0,scale:1,duration:0.16,ease:"power3.out"}},{tw:.3f});')
        # name strip (persistent while speaker talks)
        nm = nid("ns")
        hp.append(f'<div id="{nm}" class="clip nstrip" data-start="{t0}" data-duration="{d}" data-track-index="4">'
                  f'<span class="bar"></span>{E(SPK[spk][0])}<span class="role">{E(SPK[spk][1])}</span></div>')
        if aura:
            wd = next((w for w in ws if w[0].lower() == aura), ws[-1])
            ta = q(wd[1] - sa + t0)
            a(f'tl.fromTo("#{pn}",{{scale:1}},{{scale:1.09,duration:0.14,ease:"power4.out"}},{ta:.3f});')
            ar = nid("au")
            hp.append(f'<div id="{ar}" class="clip aura" data-start="{ta}" data-duration="{q(t0 + d - ta)}" data-track-index="5">+1000 AURA</div>')
            a(f'tl.fromTo("#{ar}",{{opacity:0,scale:2.2,rotation:-14}},{{opacity:1,scale:1,rotation:-6,duration:0.22,ease:"power4.in"}},{ta + 0.12:.3f});')
            cuts.append(("aura", ta))
        timing.append(dict(kind="clip", t0=t0, d=d, src=sa, spk=spk))
        cuts.append(("cut", t0)); T += d
    elif item[0] == "card":
        spk = item[1]; d = CARD_D; name, role = SPK[spk]
        c = nid("cd")
        hp.append(f'<div id="{c}" class="clip card" data-start="{t0}" data-duration="{d}" data-track-index="2">'
                  f'<div class="cnum" id="{c}n">0{spk}</div>'
                  f'<div class="cin"><div class="crole" id="{c}r">{E(role)}</div><div class="cname" id="{c}m">{E(name)}</div><div class="cline" id="{c}l"></div></div></div>')
        a(f'tl.fromTo("#{c}m",{{scale:1.35,opacity:0}},{{scale:1,opacity:1,duration:0.32,ease:"power4.out"}},{t0:.3f});')
        a(f'tl.fromTo("#{c}r",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.3}},{t0 + 0.18:.3f});')
        a(f'tl.fromTo("#{c}l",{{scaleX:0}},{{scaleX:1,duration:0.5,ease:"power3.out"}},{t0 + 0.1:.3f});')
        a(f'tl.fromTo("#{c}n",{{opacity:0,scale:1.2}},{{opacity:.10,scale:1,duration:{d},ease:"power1.out"}},{t0:.3f});')
        timing.append(dict(kind="card", t0=t0, d=d, spk=spk)); cuts.append(("card", t0)); T += d
    elif item[0] == "title":
        d = TITLE_D; c = nid("tt")
        hp.append(f'<div id="{c}" class="clip card" data-start="{t0}" data-duration="{d}" data-track-index="2">'
                  f'<div class="cin"><div class="tl1" id="{c}a">ONE ROCK.</div><div class="tl1 gold" id="{c}b">FOUR VOICES.</div>'
                  f'<div class="crole" id="{c}c" style="margin-top:34px">INDONESIA &amp; FOREIGN DIRECT INVESTMENT</div></div></div>')
        a(f'tl.fromTo("#{c}a",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:0.25,ease:"power4.out"}},{t0:.3f});')
        a(f'tl.fromTo("#{c}b",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:0.25,ease:"power4.out"}},{t0 + 0.55:.3f});')
        a(f'tl.fromTo("#{c}c",{{opacity:0}},{{opacity:1,duration:0.3}},{t0 + 0.8:.3f});')
        timing.append(dict(kind="title", t0=t0, d=d)); cuts.append(("title", t0)); cuts.append(("title2", t0 + 0.55)); T += d
END_T = q(T); TOTAL = q(END_T + END_D)

# overlays: vignette + top/bottom shade, sneak-peek tag, flash, grain-free letter accents
hp.append('<div id="vig" style="position:absolute;inset:0;pointer-events:none;background:radial-gradient(90% 60% at 50% 40%,rgba(0,0,0,0) 45%,rgba(0,0,0,.65) 100%)"></div>')
hp.append(f'<div id="bshade" style="position:absolute;left:0;top:1060px;width:{W}px;height:860px;background:linear-gradient(180deg,rgba(0,0,0,0) 0%,rgba(0,0,0,.88) 18%,#000 29%,#000 100%)"></div>')
hp.append(f'<div id="tshade" style="position:absolute;left:0;top:0;width:{W}px;height:360px;background:linear-gradient(180deg,rgba(0,0,0,.7),rgba(0,0,0,0))"></div>')
hp.append(f'<div id="peek" class="clip" data-start="0" data-duration="{END_T}" data-track-index="6" style="z-index:25;position:absolute;left:70px;top:130px;display:flex;align-items:center;gap:18px">'
          f'<span id="rec" style="width:22px;height:22px;border-radius:50%;background:#E5483B;display:inline-block"></span>'
          f'<span class="tag">SNEAK PEEK</span><span class="tag" style="color:{MUTED}">· THE PRESENTATION</span></div>')
a(f'tl.fromTo("#peek",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.4}},0.2);')
a(f'tl.fromTo("#rec",{{opacity:1}},{{opacity:0.15,duration:0.5,repeat:{int(END_T / 1.0)},yoyo:true,ease:"steps(1)"}},0);')
hp.append('<div id="flash" style="z-index:40;position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none"></div>')
for kind, t in cuts:
    if t <= 0.01: continue
    pk = 0.85 if kind in ("card", "title") else (0.5 if kind == "aura" else 0.35)
    a(f'tl.set("#flash",{{opacity:{pk}}},{t:.3f}); tl.to("#flash",{{opacity:0,duration:{0.22 if kind != "cut" else 0.12},ease:"power2.out"}},{t:.3f});')
# end card
hp.append(f'<div id="endw" class="clip" data-start="{END_T}" data-duration="{END_D}" data-track-index="7" style="z-index:30;position:absolute;inset:0;background:#050505">'
          f'<div id="eglow" style="position:absolute;left:-200px;top:300px;width:1480px;height:1100px;background:radial-gradient(closest-side,rgba(242,181,68,.20),rgba(242,181,68,0))"></div>'
          f'<div style="position:absolute;left:0;top:520px;width:{W}px;text-align:center">'
          f'<div id="e0" class="crole" style="font-size:28px;letter-spacing:.16em">WHO REALLY WINS FROM INDONESIA\'S NICKEL?</div>'
          f'<div id="e1" class="tl1" style="font-size:150px;margin-top:40px">INDONESIA</div>'
          f'<div id="e2" class="tl1 gold" style="font-size:50px;margin-top:14px;letter-spacing:.04em">&amp; FOREIGN DIRECT INVESTMENT</div>'
          f'<div id="e3" style="width:300px;height:5px;background:{GOLD};margin:50px auto 0"></div>'
          f'<div id="e4" class="watch">▶&nbsp; WATCH THE FULL PRESENTATION</div>'
          f'<div id="e5" style="font-weight:600;font-size:32px;margin-top:44px;color:{MUTED};letter-spacing:.04em">Aiman Shafiq · Faris · Ainin Sofiya · Nur Iskandar</div>'
          f'</div></div>')
for i_, dt in (("e0", 0.1), ("e1", 0.45), ("e2", 0.75), ("e3", 0.95), ("e5", 1.4)):
    a(f'tl.fromTo("#{i_}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.55,ease:"power3.out"}},{END_T + dt:.3f});')
a(f'tl.fromTo("#e4",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}},{END_T + 1.15:.3f});')
a(f'tl.to("#e4",{{scale:1.06,duration:0.45,repeat:5,yoyo:true,ease:"sine.inOut"}},{END_T + 1.6:.3f});')
a(f'tl.fromTo("#e1",{{scale:1.12}},{{scale:1,duration:{END_D},ease:"power1.out"}},{END_T:.3f});')
a(f'tl.fromTo("#eglow",{{opacity:.3}},{{opacity:1,duration:{END_D},ease:"sine.inOut"}},{END_T:.3f});')

CSS = f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ margin:0; width:{W}px; height:{H}px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:{W}px; height:{H}px; overflow:hidden; font-family:Inter, sans-serif; color:{INK}; background:#000; }}
.grade {{ filter: saturate(0.45) contrast(1.22) brightness(0.86) sepia(0.12); }}
.tag {{ font-weight:800; font-size:30px; letter-spacing:.22em; color:{INK}; text-shadow:0 2px 12px rgba(0,0,0,.6); }}
.cap {{ z-index:20; position:absolute; left:50px; width:980px; top:1390px; display:flex; justify-content:center; }}
.capi {{ text-align:center; font-weight:900; font-size:88px; line-height:1.06; letter-spacing:-.01em; color:{INK}; text-shadow:0 6px 30px rgba(0,0,0,.8); }}
.w {{ display:inline-block; }} .hl {{ color:{GOLD}; }}
.nstrip {{ z-index:20; position:absolute; left:70px; top:1250px; display:flex; align-items:center; gap:18px; font-weight:900; font-size:36px; letter-spacing:.14em; color:{INK}; text-shadow:0 2px 12px rgba(0,0,0,.7); white-space:nowrap; }}
.nstrip .bar {{ width:8px; height:44px; background:{GOLD}; display:inline-block; }}
.nstrip .role {{ font-weight:600; font-size:24px; letter-spacing:.2em; color:{GOLD}; }}
.aura {{ z-index:20; position:absolute; right:60px; top:260px; padding:14px 26px; border:6px solid {GOLD}; color:{GOLD}; font-weight:900; font-size:54px; letter-spacing:.06em; background:rgba(0,0,0,.45); white-space:nowrap; }}
.card {{ z-index:15; position:absolute; inset:0; background:#050505; display:flex; align-items:center; justify-content:center; overflow:hidden; }}
.cin {{ position:relative; text-align:center; width:{W}px; }}
.cnum {{ position:absolute; left:0; top:420px; width:{W}px; text-align:center; font-weight:900; font-size:700px; line-height:1; color:{GOLD}; letter-spacing:-.05em; }}
.crole {{ font-weight:700; font-size:32px; letter-spacing:.3em; color:{GOLD}; }}
.cname {{ font-weight:900; font-size:132px; line-height:1; margin-top:26px; color:{INK}; white-space:nowrap; }}
.cline {{ width:420px; height:6px; background:{GOLD}; margin:40px auto 0; transform-origin:50% 50%; }}
.tl1 {{ font-weight:900; font-size:140px; line-height:1.02; color:{INK}; white-space:nowrap; }}
.gold {{ color:{GOLD}; }}
.watch {{ display:inline-block; margin-top:70px; padding:26px 46px; background:{GOLD}; color:#0A0A0A; font-weight:900; font-size:46px; letter-spacing:.06em; white-space:nowrap; }}
"""
doc = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<script src="assets/vendor/gsap.min.js"></script><style>{CSS}</style></head>
<body><div id="root" data-composition-id="aura" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{chr(10).join(hp)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["aura"] = tl;
</script></body></html>"""
open(f"{PROJ}/index.html", "w").write(doc)
for f in ("hyperframes.json", "package.json"):
    shutil.copy(f"{R}/hf/doc/{f}", f"{PROJ}/{f}")
json.dump(dict(items=timing, cuts=cuts, end=END_T, total=TOTAL), open(f"{R}/aura/timing.json", "w"), indent=1)
print("total", TOTAL, "end", END_T)
