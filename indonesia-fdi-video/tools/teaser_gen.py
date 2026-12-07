#!/usr/bin/env python3
"""60 s vertical (1080x1920) TikTok teaser for the Indonesia FDI documentary.

Ten of the strongest spoken lines, cut back to back, each with a kinetic
graphic; word-by-word captions; ends on a title card. Speech is original audio.
"""
import json, os, html, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(ROOT, "hf", "teaser")
os.makedirs(PROJ, exist_ok=True)
if not os.path.exists(os.path.join(PROJ, "assets")):
    os.symlink(os.path.join(ROOT, "hf", "doc", "assets"), os.path.join(PROJ, "assets"))
MAP = json.load(open(os.path.join(ROOT, "hf", "map.json")))
FACES = [f for f in json.load(open(os.path.join(ROOT, "build", "faces.json"))) if f[1] is not None]
TR = json.load(open(os.path.join(ROOT, "transcript.json")))
WORDS = [w for s in (TR["segments"] if isinstance(TR, dict) else TR) for w in s["words"]]

W, H, FPS = 1080, 1920, 30
NAVY = "#0A1426"; INK = "#F3F6FA"; MUTED = "#9AA8BF"; TEAL = "#21C7D0"; RED = "#E86A5B"
E = html.escape
def q(t): return round(round(t * FPS) / FPS, 4)

FIX = {"nickels": "nickel", "a": "a"}

# (src_a, src_b, speaker, graphic)
CLIPS = [
    (0.00, 6.25, "AIMAN SHAFIQ", dict(k="hook")),
    (20.35, 27.45, "AIMAN SHAFIQ", dict(k="noev")),
    (32.60, 40.30, "AIMAN SHAFIQ", dict(k="map")),
    (153.90, 160.30, "FARIS", dict(k="ban")),
    (170.85, 173.40, "FARIS", dict(k="here")),
    (313.75, 320.10, "AININ SOFIYA", dict(k="jv")),
    (337.15, 340.55, "AININ SOFIYA", dict(k="first")),
    (396.85, 402.85, "AININ SOFIYA", dict(k="coal")),
    (422.45, 425.35, "AININ SOFIYA", dict(k="green")),
    (569.60, 576.35, "NUR ISKANDAR", dict(k="quote")),
]
END_D = 4.0

html_parts, js = [], []
def a(s): js.append(s)

uid = [0]
def nid(p):
    uid[0] += 1
    return f"{p}{uid[0]}"

def face(a_, b_):
    fs = [f for f in FACES if a_ - 0.5 <= f[0] <= b_ + 0.5]
    if not fs:
        return 0.5, 0.45
    fs.sort(key=lambda f: f[1]); fx = fs[len(fs) // 2][1]
    fs.sort(key=lambda f: f[2]); fy = fs[len(fs) // 2][2]
    return fx, fy

def words_in(a_, b_):
    out = []
    for w in WORDS:
        if w["s"] >= a_ - 0.05 and w["e"] <= b_ + 0.05:
            t = w["w"].strip()
            core = t.strip(".,?!:;").lower()
            if core in FIX:
                t = t.lower().replace(core, FIX[core])
            out.append([t, w["s"], w["e"]])
    # glue "54" + "%" and "1" + ".1" style splits
    j = []
    for w in out:
        if j and (w[0].startswith("%") or w[0].startswith(".") and w[0][1:2].isdigit() or w[0].startswith("-")):
            j[-1][0] += w[0]; j[-1][2] = w[2]
        else:
            j.append(w)
    return j

def chunks(ws, n=3):
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= n or w[0][-1:] in ".,?!":
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out

# ---------- graphics (top zone y 200..620, safe x 70..930) ----------
def g_text(lines, t, top=230, size=92, hl=()):
    html_parts.append(f'<div style="position:absolute;left:70px;top:{top}px;width:940px;display:flex;flex-direction:column;gap:{int(size*0.06)}px">')
    for i, ln in enumerate(lines):
        i_ = nid("gt")
        html_parts.append(f'<div class="mask"><span id="{i_}" class="big" style="font-size:{size}px;{"color:" + TEAL if i in hl else ""}">{E(ln)}</span></div>')
        a(f'tl.fromTo("#{i_}",{{yPercent:110}},{{yPercent:0,duration:0.5,ease:"power3.out"}},{t + i * 0.18:.3f});')
    html_parts.append('</div>')

def g_tag(text, t, top=200):
    i_ = nid("tg")
    html_parts.append(f'<div id="{i_}" class="tag" style="position:absolute;left:70px;top:{top}px">{E(text)}</div>')
    a(f'tl.fromTo("#{i_}",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.4,ease:"power2.out"}},{t:.3f});')

def g_photo(img, t, d, top=250, h=420, left=70, w=560, kb=1):
    b = nid("pb"); im = nid("pi")
    html_parts.append(f'<div id="{b}" class="pbox" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px"><img id="{im}" src="assets/img/{img}.jpg"/></div>')
    a(f'tl.fromTo("#{b}",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:0.6,ease:"power3.inOut"}},{t:.3f});')
    a(f'tl.fromTo("#{im}",{{scale:1.0+0.12*{kb if kb>0 else 0}}},{{scale:1.0+0.12*{0 if kb>0 else 1},duration:{d:.2f},ease:"none"}},{t:.3f});')

def g_stamp(text, t, top=520, left=380):
    i_ = nid("st")
    html_parts.append(f'<div id="{i_}" style="position:absolute;left:{left}px;top:{top}px;padding:10px 30px;border:8px solid {RED};color:{RED};font-weight:900;font-size:84px;letter-spacing:.08em;transform:rotate(-8deg)">{E(text)}</div>')
    a(f'tl.fromTo("#{i_}",{{opacity:0,scale:1.8,rotation:-8}},{{opacity:1,scale:1,rotation:-8,duration:0.3,ease:"power4.in"}},{t:.3f});')

def g_counter(val, suffix, t, top, size=220):
    i_ = nid("cn")
    html_parts.append(f'<div id="{i_}" class="big" style="position:absolute;left:70px;top:{top}px;font-size:{size}px;color:{TEAL};letter-spacing:-.04em">0{suffix}</div>')
    o = nid("o")
    a(f'const {o}={{v:0}}; tl.fromTo({o},{{v:0}},{{v:{val},duration:1.2,ease:"power2.out",onUpdate:()=>{{document.querySelector("#{i_}").textContent=Math.round({o}.v)+"{suffix}";}}}},{t:.3f});')
    a(f'tl.fromTo("#{i_}",{{opacity:0,scale:.8,transformOrigin:"0% 50%"}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}},{t:.3f});')

def g_map(t, d):
    m = MAP["indo"]
    sc = 900 / m["W"]
    g = nid("mp")
    paths = "".join(f'<path class="{"mi" if k == "Indonesia" else "mo"}" d="{p}"/>' for k, p in m["countries"].items())
    html_parts.append(f'<div id="{g}" style="position:absolute;left:90px;top:200px;width:900px;height:{m["H"]*sc:.0f}px;overflow:hidden;opacity:.9">'
                      f'<svg viewBox="0 0 {m["W"]} {m["H"]}" width="900" height="{m["H"]*sc:.0f}">{paths}</svg></div>')
    a(f'tl.fromTo("#{g}",{{opacity:0,scale:1.15}},{{opacity:1,scale:1,duration:1.0,ease:"power3.out"}},{t:.3f});')

def build_graphic(k, t0, d, ws):
    def at(word, default=0.4):
        for w in ws:
            if w[0].strip(".,?!").lower() == word.lower():
                return w[1] - CL_A + t0
        return t0 + default
    if k == "hook":
        g_tag("IN 2020, ELON MUSK ASKED…", t0 + 0.3)
        g_photo("musk", t0 + 0.2, d, top=260, h=400, w=600)
        g_text(["…FOR A ROCK."], at("rock") - 0.3, top=690, size=96, hl=(0,))
    elif k == "noev":
        g_photo("cells", t0 + 0.1, d, top=230, h=300, w=520)
        g_text(["NO NICKEL", "= NO EV"], at("no") , top=560, size=110, hl=(1,))
    elif k == "map":
        g_tag("INDONESIA · 2023", t0 + 0.1)
        g_map(t0 + 0.2, d)
        g_counter(54, "%", at("54"), 300, size=230)
        g_text(["of the world's nickel"], at("54") + 0.4, top=560, size=60)
    elif k == "ban":
        g_tag("ONE BOLD DECISION", t0 + 0.1)
        g_text(["1 JANUARY 2020"], at("1st") - 0.1, top=250, size=100, hl=(0,))
        g_text(["Raw nickel ore exports"], at("banned") - 0.3, top=380, size=60)
        g_stamp("BANNED", at("banned") + 0.4, top=470, left=480)
    elif k == "here":
        g_text(["WANT OUR NICKEL?", "PROCESS IT HERE."], t0 + 0.05, top=260, size=88, hl=(1,))
    elif k == "jv":
        g_tag("2021 · FROM SOUTH KOREA", t0 + 0.1)
        b1, b2, ar, nm = nid("bx"), nid("bx"), nid("ar"), nid("nm")
        html_parts.append(f'<div id="{b1}" class="box" style="left:70px;top:270px">Hyundai</div><div id="{ar}" class="big" style="position:absolute;left:455px;top:268px;font-size:90px;color:{TEAL}">+</div>'
                          f'<div id="{b2}" class="box" style="left:560px;top:270px">LG Energy</div>'
                          f'<div id="{nm}" class="big" style="position:absolute;left:70px;top:450px;font-size:96px">HLI <span style="color:{TEAL}">GREEN POWER</span></div>')
        for i_, tt in ((b1, t0 + 0.3), (ar, t0 + 0.5), (b2, t0 + 0.6)):
            a(f'tl.fromTo("#{i_}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},{tt:.3f});')
        a(f'tl.fromTo("#{nm}",{{opacity:0,scale:.9,transformOrigin:"0% 50%"}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(1.6)"}},{at("hli") - 0.2:.3f});')
    elif k == "first":
        b = nid("bd")
        html_parts.append(f'<div id="{b}" style="position:absolute;left:70px;top:270px;width:940px;padding:34px 40px;border:4px solid {TEAL};background:rgba(33,199,208,.12)">'
                          f'<div class="tag" style="font-size:30px">A REGIONAL FIRST</div><div class="big" style="font-size:78px;margin-top:10px">FIRST EV BATTERY CELL PLANT IN SOUTHEAST ASIA</div></div>')
        a(f'tl.fromTo("#{b}",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:0.6,ease:"power3.inOut"}},{t0 + 0.1:.3f});')
    elif k == "coal":
        g_text(["NO FREE LUNCH"], t0 + 0.2, top=230, size=100)
        g_photo("coal_paiton", at("most") - 0.3, d, top=380, h=330, w=600)
        g_tag("MOST SMELTERS RUN ON COAL", at("coal") - 0.2, top=730)
    elif k == "green":
        g_text(["A GREEN CAR", "BUILT ON COAL", "IS NOT FULLY GREEN."], t0 + 0.05, top=250, size=92, hl=(2,))
    elif k == "quote":
        g_tag("THE TAKEAWAY", t0 + 0.1)
        g_text(["The gains from nickel", "must last longer than", "the nickel itself."], at("gains") - 0.2, top=260, size=78, hl=(2,))

# ---------- timeline ----------
T = 0.0
clip_starts = []
for ci, (sa, sb, spk, g) in enumerate(CLIPS):
    d = q(sb - sa); t0 = q(T)
    clip_starts.append((t0, d, sa, spk))
    fx, fy = face(sa, sb)
    # punch: alternate wide / tight, slow push inside the clip
    s0 = 1.12 if ci % 2 == 0 else 1.3
    s1 = s0 + 0.05
    cid, mv = nid("vc"), nid("mv")
    ox, oy = fx * W, fy * H
    html_parts.append(
        f'<div id="{cid}" style="position:absolute;inset:0;overflow:hidden">'
        f'<div id="{mv}" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;transform-origin:{ox:.0f}px {oy:.0f}px">'
        f'<video id="{nid("v")}" class="clip" data-start="{t0}" data-duration="{d}" data-media-start="{sa}" data-track-index="1" muted playsinline src="assets/video/speakers.mp4" '
        f'style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;object-fit:fill"></video></div></div>')
    a(f'tl.fromTo("#{mv}",{{scale:{s0}}},{{scale:{s1},duration:{d},ease:"none"}},{t0:.3f});')
    T += d
END_T = q(T)
TOTAL = q(END_T + END_D)

# caption-mask band + graphics overlay (screen space, above video)
html_parts.append(f'<div id="band" style="position:absolute;left:0;top:{int(H*0.60)}px;width:{W}px;height:{H - int(H*0.60)}px;'
                  f'background:linear-gradient(180deg,rgba(10,20,38,0) 0%,rgba(10,20,38,.92) 9%,{NAVY} 16%,{NAVY} 100%)"></div>')
html_parts.append(f'<div id="topshade" style="position:absolute;left:0;top:0;width:{W}px;height:900px;background:linear-gradient(180deg,rgba(7,14,27,.78) 0%,rgba(7,14,27,.45) 55%,rgba(7,14,27,0) 100%)"></div>')

for ci, (t0, d, sa, spk) in enumerate(clip_starts):
    sb = sa + d
    gid = nid("gw")
    html_parts.append(f'<div id="{gid}" class="clip" data-start="{t0}" data-duration="{d}" data-track-index="2" style="position:absolute;inset:0">')
    ws = words_in(sa, sb)
    CL_A = sa
    build_graphic(CLIPS[ci][3]["k"], t0, d, ws)
    # speaker chip
    ch = nid("ch")
    html_parts.append(f'<div id="{ch}" class="chip">{E(spk)}</div>')
    a(f'tl.fromTo("#{ch}",{{opacity:0,x:-16}},{{opacity:1,x:0,duration:0.35}},{t0 + 0.15:.3f});')
    html_parts.append("</div>")
    # word-by-word captions
    chs = chunks(ws)
    for k_, cw in enumerate(chs):
        nxt = chs[k_ + 1][0][1] - sa + t0 - 0.04 if k_ + 1 < len(chs) else 1e9
        cs = q(cw[0][1] - sa + t0); ce = q(min(cw[-1][2] - sa + t0 + 0.15, t0 + d, nxt))
        if ce - cs < 0.2:
            continue
        cc = nid("cp")
        spans = "".join(f'<span id="{cc}w{j}" class="w">{E(w[0])}</span> ' for j, w in enumerate(cw))
        html_parts.append(f'<div id="{cc}" class="clip cap" data-start="{cs}" data-duration="{q(ce - cs)}" data-track-index="3"><div id="{cc}i" class="capi">{spans}</div></div>')
        a(f'tl.fromTo("#{cc}i",{{scale:.86,opacity:0}},{{scale:1,opacity:1,duration:0.12,ease:"back.out(2)"}},{cs:.3f});')
        for j, w in enumerate(cw):
            a(f'tl.set("#{cc}w{j}",{{color:"{TEAL}"}},{q(w[1] - sa + t0):.3f});')

# progress bar + brand tag
html_parts.append(f'<div id="brand" class="tag" style="position:absolute;left:70px;top:120px;font-size:26px;color:{INK};opacity:.85">INDONESIA <span style="color:{TEAL}">×</span> FDI</div>')
html_parts.append(f'<div style="position:absolute;left:0;top:0;width:{W}px;height:10px;background:rgba(255,255,255,.12)"><div id="prog" style="width:{W}px;height:10px;background:{TEAL};transform-origin:0 50%"></div></div>')
a(f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{TOTAL},ease:"none"}},0);')

# end card
html_parts.append(f'<div id="endw" class="clip" data-start="{END_T}" data-duration="{END_D}" data-track-index="4" style="position:absolute;inset:0">'
                  f'<div id="endbg" style="position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 35%,#101F38 0%,{NAVY} 60%,#070E1B 100%)"></div>'
                  f'<div style="position:absolute;left:0;top:640px;width:{W}px;text-align:center">'
                  f'<div id="e1" class="big" style="font-size:132px;letter-spacing:.06em">INDONESIA</div>'
                  f'<div id="e2" class="tag" style="font-size:40px;margin-top:20px">&amp; FOREIGN DIRECT INVESTMENT</div>'
                  f'<div id="e3" style="width:280px;height:5px;background:{TEAL};margin:44px auto 0"></div>'
                  f'<div id="e4" style="font-weight:700;font-size:40px;margin-top:44px;color:{INK}">Full documentary · 10 min</div>'
                  f'<div id="e5" style="font-weight:500;font-size:30px;margin-top:22px;color:{MUTED}">Aiman Shafiq · Faris · Ainin Sofiya · Nur Iskandar</div>'
                  f'</div></div>')
a(f'tl.fromTo("#endbg",{{opacity:0}},{{opacity:1,duration:0.4}},{END_T:.3f});')
for i_, dt in (("e1", 0.2), ("e2", 0.5), ("e3", 0.7), ("e4", 1.0), ("e5", 1.2)):
    a(f'tl.fromTo("#{i_}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.6,ease:"power3.out"}},{END_T + dt:.3f});')
a(f'tl.fromTo("#e1",{{scale:1.08}},{{scale:1,duration:{END_D:.2f},ease:"power1.out"}},{END_T:.3f});')

CSS = f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ margin:0; width:{W}px; height:{H}px; overflow:hidden; background:#070E1B; }}
#root {{ position:relative; width:{W}px; height:{H}px; overflow:hidden; font-family:Inter, sans-serif; color:{INK}; }}
.big {{ font-weight:900; line-height:1.02; letter-spacing:-.02em; color:{INK}; text-shadow:0 4px 24px rgba(0,0,0,.45); }}
.tag {{ font-weight:800; font-size:32px; letter-spacing:.14em; text-transform:uppercase; color:{TEAL}; text-shadow:0 2px 12px rgba(0,0,0,.5); }}
.mask {{ overflow:hidden; }} .mask > span {{ display:inline-block; }}
.pbox {{ position:absolute; overflow:hidden; background:#000; box-shadow:0 18px 50px rgba(0,0,0,.5); border:3px solid rgba(255,255,255,.85); }}
.pbox img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
.box {{ position:absolute; width:370px; height:130px; border:4px solid {INK}; background:rgba(10,20,38,.75); display:flex; align-items:center; justify-content:center; font-weight:900; font-size:50px; }}
.mi {{ fill:rgba(33,199,208,.35); stroke:{TEAL}; stroke-width:2; }} .mo {{ fill:rgba(255,255,255,.06); stroke:rgba(255,255,255,.25); stroke-width:1; }}
.chip {{ position:absolute; left:70px; top:1190px; padding:8px 18px; background:{TEAL}; color:{NAVY}; font-weight:900; font-size:28px; letter-spacing:.1em; }}
.cap {{ position:absolute; left:60px; width:960px; top:1270px; display:flex; justify-content:center; }}
.capi {{ text-align:center; font-weight:900; font-size:76px; line-height:1.08; color:{INK}; text-transform:uppercase; letter-spacing:-.01em; }}
.w {{ display:inline-block; }}
"""

doc = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<script src="assets/vendor/gsap.min.js"></script><style>{CSS}</style></head>
<body><div id="root" data-composition-id="teaser" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{chr(10).join(html_parts)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["teaser"] = tl;
</script></body></html>"""
open(os.path.join(PROJ, "index.html"), "w").write(doc)
for f in ("hyperframes.json", "package.json"):
    shutil.copy(os.path.join(ROOT, "hf", "doc", f), os.path.join(PROJ, f))
json.dump(dict(clips=[dict(t0=t0, d=d, src=sa) for t0, d, sa, _ in clip_starts], end=END_T, total=TOTAL),
          open(os.path.join(ROOT, "build", "teaser_timing.json"), "w"), indent=1)
print("teaser total", TOTAL, "end card at", END_T)
