#!/usr/bin/env python3
"""Generate the HyperFrames project for the Indonesia FDI documentary."""
import json, os, html, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from beats import SECTIONS, BEATS

ROOT = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(ROOT, "hf", "doc")
COMP = os.path.join(PROJ, "compositions")
os.makedirs(COMP, exist_ok=True)
MAP = json.load(open(os.path.join(ROOT, "hf", "map.json")))
CUES = json.load(open(os.path.join(ROOT, "build", "transcript_clean.json")))["cues"]

FPS = 30
OPEN_D = 16.0
CARD_D = 2.4
END_D = 26.0

def q(t):  # snap to frame
    return round(round(t * FPS) / FPS, 4)

# ---------- film timeline ----------
TL = []
SFX = []  # (film_time, kind)
t = OPEN_D
for s in SECTIONS:
    a, b = s["src"]
    s["card_start"] = q(t)
    s["start"] = q(t + CARD_D)
    s["dur"] = q(b - a)
    t = s["start"] + s["dur"]
END_START = q(t)
TOTAL = q(END_START + END_D)

E = html.escape

# ---------- shared CSS ----------
NAVY = "#0A1426"; NAVY2 = "#101F38"; CHAR = "#1B2231"; INK = "#F3F6FA"; MUTED = "#9AA8BF"; TEAL = "#21C7D0"; TEAL_D = "#138A93"

BASE_CSS = f"""
#root {{ position:absolute; inset:0; overflow:hidden; font-family:Inter, sans-serif; color:{INK}; }}
.ground {{ position:absolute; inset:0; background: radial-gradient(120% 90% at 75% 30%, {NAVY2} 0%, {NAVY} 55%, #070E1B 100%); }}
.tex {{ position:absolute; left:-200px; top:-120px; width:2400px; height:1350px; opacity:.07; }}
.tex path {{ fill:none; stroke:#7FB8D6; stroke-width:1.2; }}
.grain {{ position:absolute; inset:0; background-image: repeating-linear-gradient(0deg, rgba(255,255,255,.012) 0 1px, transparent 1px 3px); }}
.tag {{ font-weight:700; font-size:24px; letter-spacing:.16em; text-transform:uppercase; color:{TEAL}; }}
.h1 {{ font-weight:900; font-size:64px; line-height:1.05; letter-spacing:-.02em; color:{INK}; }}
.h2 {{ font-weight:700; font-size:40px; line-height:1.15; color:{INK}; }}
.body {{ font-weight:400; font-size:30px; line-height:1.3; color:{MUTED}; }}
.mask {{ overflow:hidden; display:block; }}
.mask > span {{ display:inline-block; }}
.hl {{ color:{TEAL}; }}
.zone {{ position:absolute; left:960px; top:110px; width:880px; height:760px; }}
.photo-box {{ position:absolute; overflow:hidden; background:#000; }}
.photo-box img {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; }}
.rule {{ height:4px; background:{TEAL}; transform-origin:0 50%; }}
"""

def tex_svg(view="indo", scale=1.25):
    d = MAP[view]["countries"]
    paths = "".join(f'<path d="{d[k]}"/>' for k in d)
    return f'<svg class="tex" viewBox="0 0 {MAP[view]["W"]} {MAP[view]["H"]}" preserveAspectRatio="xMidYMid slice">{paths}</svg>'

def map_svg(view, cls="", ids=None, extra=""):
    m = MAP[view]
    parts = []
    for k, d in m["countries"].items():
        if k == "Indonesia":
            parts.append(f'<path class="m-indo" d="{d}"/>')
        elif k == "Vietnam":
            parts.append(f'<path class="m-vn" d="{d}"/>')
        else:
            parts.append(f'<path class="m-other" d="{d}"/>')
    return f'<svg class="{cls}" viewBox="0 0 {m["W"]} {m["H"]}" width="{m["W"]}" height="{m["H"]}">{"".join(parts)}{extra}</svg>'

MAP_CSS = f"""
.m-indo {{ fill:rgba(33,199,208,.22); stroke:{TEAL}; stroke-width:1.4; }}
.m-vn {{ fill:rgba(255,255,255,.10); stroke:rgba(255,255,255,.45); stroke-width:1; }}
.m-other {{ fill:rgba(255,255,255,.05); stroke:rgba(255,255,255,.18); stroke-width:.8; }}
.mk-dot {{ fill:{INK}; }}
.mk-ring {{ fill:none; stroke:{TEAL}; stroke-width:3; }}
"""

# ---------- Speaker layouts ----------
VW, VH = 720, 1280   # native video box; #move scales it
FACES = [f for f in json.load(open(os.path.join(ROOT, "build", "faces.json"))) if f[1] is not None]
import statistics as st
def face_at(a, b, sec):
    s0, s1 = sec["src"]
    allf = [f for f in FACES if s0 <= f[0] < s1]
    med = [st.median(x[i] for x in allf) for i in (1, 2, 3)]
    w = [f for f in allf if a <= f[0] < b and abs(f[2]-med[1]) < 0.12 and abs(f[3]-med[2]) < 0.05]
    if len(w) < 2:  # widen window
        w = [f for f in allf if a-6 <= f[0] < b+6 and abs(f[2]-med[1]) < 0.12 and abs(f[3]-med[2]) < 0.05]
    if not w:
        return med
    return [st.median(x[i] for x in w) for i in (1, 2, 3)]
RECT = {"solo": (0, 0, 880, 1080), "punch": (0, 0, 880, 1080), "split": (0, 0, 640, 1080), "pip": (56, 440, 456, 940)}
CLIP = {"solo": "inset(0px 1040px 0px 0px round 0px)", "punch": "inset(0px 1040px 0px 0px round 0px)",
        "split": "inset(0px 1280px 0px 0px round 0px)", "pip": "inset(440px 1464px 140px 56px round 16px)"}
def frame_for(L, face, push=1.0):
    fx, fy, fh = face
    k = min(1.8, max(1.2, 185.0 / (fh * 1280)))
    tx, ty = {"solo": (440, 400), "punch": (440, 380), "split": (320, 400), "pip": (256, 610)}[L]
    if L == "punch": k *= 1.18
    if L == "pip": k *= 0.42
    k *= push
    x = tx - k * fx * VW; y = ty - k * fy * VH
    x0, y0, x1, y1 = RECT[L]
    x = min(x, x0); x = max(x, x1 - k * VW)   # no gaps at panel edges
    y = min(y, y0)
    return round(x, 1), round(y, 1), round(k, 4)

def layout_unused(L, cx):
    """returns (clip inset string, x, y, scale)"""
    pxc = cx * VW
    if L == "solo":
        return "inset(0px 1040px 0px 0px round 0px)", 440 - pxc, 0, 1.0
    if L == "punch":
        k = 1.2
        return "inset(0px 1040px 0px 0px round 0px)", 440 - k * pxc, -150, k
    if L == "split":
        return "inset(0px 1280px 0px 0px round 0px)", 320 - pxc, 0, 1.0
    if L == "pip":
        k = 0.5
        return "inset(520px 1464px 60px 56px round 16px)", 256 - k * pxc, 520, k
    raise ValueError(L)

# ---------- helpers emitting markup + gsap ----------
class Ctx:
    def __init__(self, pfx):
        self.pfx = pfx; self.html = []; self.js = []; self.n = 0
    def id(self, s=""):
        self.n += 1
        return f"{self.pfx}{s}_{self.n}"
    def a(self, line):
        self.js.append(line)

def mask_line(c, text, t, cls="h1", style="", dur=0.7, hl=False):
    i = c.id("m")
    c.html.append(f'<div class="mask {cls}" style="{style}"><span id="{i}" class="{"hl" if hl else ""}">{E(text)}</span></div>')
    c.a(f'tl.fromTo("#{i}",{{yPercent:110}},{{yPercent:0,duration:{dur},ease:"power3.out"}},{t:.3f});')
    return i

def fade_in(c, sel, t, y=16, dur=0.5):
    c.a(f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{dur},ease:"power2.out"}},{t:.3f});')

def rule(c, t, width=120, style=""):
    i = c.id("r")
    c.html.append(f'<div id="{i}" class="rule" style="width:{width}px;{style}"></div>')
    c.a(f'tl.fromTo("#{i}",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"power3.inOut"}},{t:.3f});')

def counter(c, el, a, b, t, dur, dec, prefix="", suffix=""):
    o = c.id("o")
    c.a(f'const {o}={{v:{a}}}; tl.fromTo({o},{{v:{a}}},{{v:{b},duration:{dur},ease:"power2.out",onUpdate:()=>{{document.querySelector("#{el}").textContent="{prefix}"+{o}.v.toFixed({dec})+"{suffix}";}}}},{t:.3f});')

# ---------- beat renderers (content, local times) ----------
def r_kw(c, b, t0):
    lines = b["lines"]; at = b.get("at", [t0 + 0.2 + 0.5 * i for i in range(len(lines))])
    size = 52 if b.get("small") else 72
    c.html.append(f'<div class="zone" style="display:flex;flex-direction:column;justify-content:center;gap:10px">')
    for i, ln in enumerate(lines):
        mask_line(c, ln, at[i], cls="h1", style=f"font-size:{size}px", hl=(i in b.get("hl", [])))
    c.html.append("</div>")

def r_strike(c, b, t0):
    c.html.append('<div class="zone" style="display:flex;flex-direction:column;justify-content:center;gap:24px">')
    for i, w in enumerate(b["items"]):
        last = i == len(b["items"]) - 1
        wi = c.id("s"); li = c.id("x")
        col = TEAL if last else INK
        size = 120 if last else 92
        c.html.append(f'<div style="position:relative;display:inline-block;align-self:flex-start"><div class="mask" style="font-weight:900;font-size:{size}px;letter-spacing:-.02em;color:{col}"><span id="{wi}">{E(w)}</span></div>'
                      + ("" if last else f'<div id="{li}" style="position:absolute;left:-8px;right:-8px;top:52%;height:8px;background:{TEAL};transform-origin:0 50%"></div>') + '</div>')
        c.a(f'tl.fromTo("#{wi}",{{yPercent:110}},{{yPercent:0,duration:0.55,ease:"power3.out"}},{b["at"][i]:.3f});')
        if not last:
            c.a(f'tl.fromTo("#{li}",{{scaleX:0}},{{scaleX:1,duration:0.35,ease:"power2.inOut"}},{b["at"][i]+0.55:.3f});')
            c.a(f'tl.to("#{wi}",{{opacity:.35,duration:0.3}},{b["at"][i]+0.7:.3f});')
    c.html.append("</div>")

def r_map(c, b, t0):
    view = b["view"]; m = MAP[view]
    g = c.id("mg")
    extra = ""; labels = ""; mk_js = []
    for (key, label) in b.get("markers", []):
        x, y = m["pts"][key]
        d = c.id("d"); r1 = c.id("rg"); lb = c.id("lb")
        extra += f'<circle id="{r1}" class="mk-ring" cx="{x}" cy="{y}" r="14"/><circle id="{d}" class="mk-dot" cx="{x}" cy="{y}" r="8"/>'
        lw = len(label) * 15 + 36
        if x + 28 + lw > 820:
            pos = f"left:{x-28-lw}px;width:{lw}px;text-align:right;border-right:4px solid {TEAL}"
        else:
            pos = f"left:{x+28}px;border-left:4px solid {TEAL}"
        labels += (f'<div id="{lb}" style="position:absolute;{pos};top:{y-26}px;font-weight:700;font-size:28px;white-space:nowrap;box-sizing:border-box;'
                   f'color:{INK};background:rgba(10,20,38,.82);padding:6px 14px">{E(label)}</div>')
        tm = t0 + 1.0
        mk_js.append(f'tl.fromTo("#{d}",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:0.4,ease:"back.out(2)"}},{tm:.3f});')
        mk_js.append(f'tl.fromTo("#{r1}",{{scale:0.6,opacity:1,transformOrigin:"50% 50%"}},{{scale:3.2,opacity:0,duration:1.3,ease:"power2.out",repeat:2}},{tm+0.1:.3f});')
        mk_js.append(f'tl.fromTo("#{lb}",{{opacity:0,x:-12}},{{opacity:1,x:0,duration:0.5,ease:"power2.out"}},{tm+0.3:.3f});')
    c.html.append('<div class="zone" style="top:80px;height:780px">')
    c.html.append(f'<div id="{g}" style="position:absolute;left:-80px;top:40px;width:{m["W"]}px;height:{m["H"]}px">{map_svg(view, extra=extra)}{labels}</div>')
    if b.get("title"):
        c.html.append('<div style="position:absolute;left:0;top:0">')
        mask_line(c, b["title"], b.get("at_title", t0 + 0.6), cls="tag", style="font-size:30px")
        c.html.append("</div>")
    if b.get("sub"):
        si = c.id("sub")
        c.html.append(f'<div id="{si}" class="h2" style="position:absolute;left:0;top:660px;width:900px;font-size:44px">{E(b["sub"])}</div>')
        fade_in(c, "#" + si, b.get("at_sub", t0 + 1.2))
    c.html.append("</div>")
    c.a(f'tl.fromTo("#{g}",{{opacity:0,clipPath:"inset(0% 100% 0% 0%)"}},{{opacity:1,clipPath:"inset(0% 0% 0% 0%)",duration:1.1,ease:"power3.inOut"}},{t0+0.1:.3f});')
    focus = b.get("markers")
    dur = b["t1"] - b["t0"]
    if focus:
        x, y = m["pts"][focus[0][0]]
        c.a(f'tl.fromTo("#{g}",{{scale:1,transformOrigin:"{x:.0f}px {y:.0f}px"}},{{scale:1.35,duration:{dur:.2f},ease:"power1.inOut"}},{t0:.3f});')
    else:
        c.a(f'tl.fromTo("#{g}",{{scale:0.94,x:20}},{{scale:1.06,x:-20,duration:{dur:.2f},ease:"none"}},{t0:.3f});')
    c.js.extend(mk_js)

def r_donut(c, b, t0):
    R = 170; C = 2 * 3.14159265 * R
    ci = c.id("arc"); ni = c.id("num"); ei = c.id("ex")
    c.html.append(f'''<div class="zone">
      <div style="position:absolute;left:0;top:40px;width:420px;height:420px">
        <svg width="420" height="420" viewBox="0 0 420 420"><circle cx="210" cy="210" r="{R}" fill="none" stroke="rgba(255,255,255,.10)" stroke-width="34"/>
        <circle id="{ci}" cx="210" cy="210" r="{R}" fill="none" stroke="{TEAL}" stroke-width="34" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}" transform="rotate(-90 210 210)"/></svg>
        <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><span id="{ni}" style="font-weight:900;font-size:110px;letter-spacing:-.03em">0%</span></div>
      </div>
      <div style="position:absolute;left:470px;top:90px;width:420px">''')
    mask_line(c, b["year"], b["at"] + 0.2, cls="tag", style="font-size:30px")
    c.html.append(f'<div class="h2" id="{c.pfx}dl{c.n}" style="margin-top:14px;font-size:42px">{E(b["label"])}</div>')
    dl = f"{c.pfx}dl{c.n}"
    c.html.append(f'</div><div id="{ei}" style="position:absolute;left:0;top:540px;width:880px"><div class="body">Production in 2023</div><div style="font-weight:900;font-size:76px;letter-spacing:-.02em">{E(b["extra"])}</div></div></div>')
    off = C * (1 - b["pct"] / 100)
    c.a(f'tl.fromTo("#{ci}",{{attr:{{"stroke-dashoffset":{C:.1f}}}}},{{attr:{{"stroke-dashoffset":{off:.1f}}},duration:1.6,ease:"power2.out"}},{b["at"]:.3f});')
    counter(c, ni, 0, b["pct"], b["at"], 1.6, 0, suffix="%")
    fade_in(c, "#" + dl, b["at"] + 0.5)
    fade_in(c, "#" + ei, b["at_extra"])

def r_roster(c, b, t0):
    c.html.append('<div class="zone" style="top:150px">')
    mask_line(c, b["title"], t0 + 0.3, cls="tag", style="font-size:28px;margin-bottom:26px")
    for i, (role, name) in enumerate(b["items"]):
        ri = c.id("ro")
        big = i == 0
        c.html.append(f'<div id="{ri}" style="display:flex;align-items:baseline;gap:22px;padding:20px 0;border-top:1px solid rgba(255,255,255,.14)">'
                      f'<div style="font-weight:900;font-size:{52 if big else 44}px;letter-spacing:-.01em">{E(name)}</div>'
                      f'<div class="body" style="font-size:28px">{E(role)}</div></div>')
        c.a(f'tl.fromTo("#{ri}",{{opacity:0,x:40}},{{opacity:1,x:0,duration:0.55,ease:"power3.out"}},{b["at"][i]:.3f});')
    c.html.append("</div>")

def r_motion(c, b, t0):
    c.html.append('<div class="zone" style="display:flex;flex-direction:column;justify-content:center">')
    mask_line(c, "THE MOTION", t0 + 0.2, cls="tag", style="font-size:28px")
    ti = c.id("mo")
    c.html.append(f'<div id="{ti}" style="margin-top:24px;font-weight:700;font-size:50px;line-height:1.2;border-left:6px solid {TEAL};padding-left:30px">{E(b["text"])}</div>')
    c.a(f'tl.fromTo("#{ti}",{{opacity:0,clipPath:"inset(0% 100% 0% 0%)"}},{{opacity:1,clipPath:"inset(0% 0% 0% 0%)",duration:1.0,ease:"power3.inOut"}},{t0+0.5:.3f});')
    vi = c.id("ve")
    c.html.append(f'<div id="{vi}" style="margin-top:40px;align-self:flex-start;font-weight:900;font-size:40px;letter-spacing:.06em;color:{NAVY};background:{TEAL};padding:12px 26px">{E(b["verdict"])}</div>')
    c.a(f'tl.fromTo("#{vi}",{{opacity:0,scale:0.9}},{{opacity:1,scale:1,duration:0.45,ease:"back.out(1.8)"}},{b["at_verdict"]:.3f});')
    c.html.append("</div>")

def r_four(c, b, t0):
    c.html.append('<div class="zone" style="display:flex;flex-direction:column;justify-content:center">')
    mask_line(c, b["title"], t0 + 0.2, cls="tag", style="font-size:28px;margin-bottom:22px")
    for i, w in enumerate(b["words"]):
        wi = c.id("fw"); ni = c.id("fn")
        c.html.append(f'<div style="display:flex;align-items:center;gap:28px;padding:8px 0"><div id="{ni}" style="font-weight:700;font-size:30px;color:{TEAL};width:60px">0{i+1}</div>'
                      f'<div class="mask" style="font-weight:900;font-size:84px;letter-spacing:-.02em;line-height:1"><span id="{wi}">{E(w)}</span></div></div>')
        c.a(f'tl.fromTo("#{wi}",{{yPercent:110}},{{yPercent:0,duration:0.5,ease:"power3.out"}},{b["at"][i]:.3f});')
        c.a(f'tl.fromTo("#{ni}",{{opacity:0}},{{opacity:1,duration:0.3}},{b["at"][i]:.3f});')
    c.html.append("</div>")

def r_term(c, b, t0):
    c.html.append('<div class="zone" style="display:flex;flex-direction:column;justify-content:center">')
    mask_line(c, "KEY TERM", t0 + 0.2, cls="tag", style="font-size:28px")
    c.html.append('<div style="height:18px"></div>')
    mask_line(c, b["term"], b.get("at_term", t0 + 0.4), cls="h1", style="font-size:80px")
    c.html.append('<div style="height:26px"></div>')
    rule(c, b.get("at_term", t0 + 0.4) + 0.3, 160)
    di = c.id("df")
    c.html.append(f'<div id="{di}" class="body" style="margin-top:26px;font-size:38px;color:{INK}">{E(b["defn"])}</div>')
    fade_in(c, "#" + di, b.get("at_term", t0 + 0.4) + 0.6)
    c.html.append("</div>")

def r_bars(c, b, t0):
    bars = b["bars"]; mx = max(v for _, v, _ in bars)
    H = 440
    c.html.append('<div class="zone">')
    mask_line(c, b["title"], t0 + 0.2, cls="tag", style="font-size:28px")
    ui = c.id("un")
    c.html.append(f'<div id="{ui}" class="body" style="margin-top:8px">{E(b["unit"])}</div>')
    fade_in(c, "#" + ui, t0 + 0.5)
    c.html.append(f'<div style="position:absolute;left:0;top:150px;width:880px;height:{H+80}px;border-bottom:2px solid rgba(255,255,255,.25)">')
    n = len(bars); bw = 220; gap = (880 - n * bw) / (n + 1)
    for i, (lab, v, txt) in enumerate(bars):
        h = H * v / mx; x = gap + i * (bw + gap)
        bi = c.id("bar"); vi = c.id("bv"); li = c.id("bl")
        col = TEAL if i == n - 1 else "rgba(255,255,255,.35)"
        if b.get("down"):
            col = "rgba(255,255,255,.35)" if i == n - 1 else TEAL
        c.html.append(f'<div id="{bi}" style="position:absolute;left:{x:.0f}px;bottom:0;width:{bw}px;height:{h:.0f}px;background:{col};transform-origin:50% 100%"></div>'
                      f'<div id="{vi}" style="position:absolute;left:{x:.0f}px;bottom:{h+14:.0f}px;width:{bw}px;text-align:center;font-weight:900;font-size:60px">{E(txt)}</div>'
                      f'<div id="{li}" style="position:absolute;left:{x:.0f}px;bottom:-56px;width:{bw}px;text-align:center;font-weight:700;font-size:32px;color:{MUTED}">{E(lab)}</div>')
        ta = b["at"][i]
        c.a(f'tl.fromTo("#{bi}",{{scaleY:0}},{{scaleY:1,duration:0.9,ease:"power3.out"}},{ta:.3f});')
        fade_in(c, "#" + vi, ta + 0.6, y=10, dur=0.4)
        fade_in(c, "#" + li, ta, y=0, dur=0.3)
    c.html.append("</div>")
    if b.get("badge"):
        gi = c.id("bd")
        c.html.append(f'<div id="{gi}" style="position:absolute;left:0;top:752px;font-weight:900;font-size:40px;color:{NAVY};background:{TEAL};padding:10px 22px">{E(b["badge"])}</div>')
        c.a(f'tl.fromTo("#{gi}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.5,ease:"power3.out"}},{b["at_badge"]:.3f});')
    c.html.append("</div>")

def r_bars2(c, b, t0):
    c.html.append('<div class="zone">')
    mask_line(c, b["title"], t0 + 0.2, cls="tag", style="font-size:28px")
    ui = c.id("un")
    c.html.append(f'<div id="{ui}" class="body" style="margin-top:8px">{E(b["unit"])}</div>')
    fade_in(c, "#" + ui, t0 + 0.5)
    k = 0
    for gi_, (gname, a, bb) in enumerate(b["groups"]):
        top = 140 + gi_ * 300
        mx = max(a[1], bb[1])
        gni = c.id("gn")
        c.html.append(f'<div id="{gni}" class="h2" style="position:absolute;left:0;top:{top}px;font-size:36px">{E(gname)}</div>')
        fade_in(c, "#" + gni, b["at"][k] - 0.4)
        for j, (lab, v, txt) in enumerate((a, bb)):
            w = 640 * v / mx
            bi = c.id("hb"); vi = c.id("hv")
            y = top + 62 + j * 92
            col = "rgba(255,255,255,.35)" if j == 0 else TEAL
            c.html.append(f'<div style="position:absolute;left:0;top:{y}px;width:110px;font-weight:700;font-size:28px;color:{MUTED};line-height:72px">{E(lab)}</div>'
                          f'<div id="{bi}" style="position:absolute;left:120px;top:{y}px;width:{max(w,6):.0f}px;height:72px;background:{col};transform-origin:0 50%"></div>'
                          f'<div id="{vi}" style="position:absolute;left:{120+max(w,6)+18:.0f}px;top:{y}px;line-height:72px;font-weight:900;font-size:48px">{E(txt)}</div>')
            ta = b["at"][k]; k += 1
            c.a(f'tl.fromTo("#{bi}",{{scaleX:0}},{{scaleX:1,duration:0.9,ease:"power3.out"}},{ta:.3f});')
            fade_in(c, "#" + vi, ta + 0.6, y=0, dur=0.4)
    c.html.append("</div>")

def r_quote(c, b, t0):
    c.html.append('<div class="zone" style="display:flex;flex-direction:column;justify-content:center">')
    if b.get("pre"):
        pi = c.id("pre")
        c.html.append(f'<div id="{pi}" class="h2" style="color:{MUTED};margin-bottom:40px">{E(b["pre"])}</div>')
        fade_in(c, "#" + pi, t0 + 0.3)
    qi = c.id("qm")
    c.html.append(f'<div id="{qi}" style="font-weight:900;font-size:140px;line-height:.6;color:{TEAL};height:70px">“</div>')
    tm = b.get("at_main", t0 + 0.3)
    fade_in(c, "#" + qi, tm, y=0)
    words = b["text"].strip("“”").split()
    # line-wrap into ~3 lines, reveal word by word
    wrap = c.id("qw")
    c.html.append(f'<div id="{wrap}" style="font-weight:900;font-size:62px;line-height:1.12;letter-spacing:-.015em">')
    for j, w in enumerate(words):
        wi = c.id("qx")
        c.html.append(f'<span id="{wi}" style="display:inline-block;margin-right:16px">{E(w)}</span>')
        c.a(f'tl.fromTo("#{wi}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:0.35,ease:"power2.out"}},{tm+0.15+j*0.08:.3f});')
    c.html.append("</div>")
    if b.get("who"):
        wi = c.id("who")
        c.html.append(f'<div id="{wi}" class="tag" style="margin-top:30px">— {E(b["who"])}</div>')
        fade_in(c, "#" + wi, tm + 0.8)
    c.html.append("</div>")

def r_tariff(c, b, t0):
    # firm -> trade barrier (blocked) ; firm -> builds inside
    a1, a2 = b["at"]
    c.html.append('<div class="zone">')
    mask_line(c, "TARIFF-JUMPING FDI", t0 + 0.2, cls="tag", style="font-size:28px")
    ids = {k: c.id(k) for k in ["firm", "wall", "arr1", "x", "arr2", "fac", "cap1", "cap2"]}
    c.html.append(f'''
      <div id="{ids['firm']}" style="position:absolute;left:0;top:250px;width:220px;height:120px;border:3px solid {INK};display:flex;align-items:center;justify-content:center;font-weight:700;font-size:30px">Foreign firm</div>
      <div id="{ids['wall']}" style="position:absolute;left:430px;top:150px;width:26px;height:420px;background:repeating-linear-gradient(0deg,{MUTED} 0 26px,{CHAR} 26px 30px);transform-origin:50% 100%"></div>
      <div id="{ids['cap1']}" style="position:absolute;left:330px;top:600px;width:230px;text-align:center;font-weight:700;font-size:26px;color:{MUTED}">Trade barrier<br>(raw-ore export ban)</div>
      <div id="{ids['arr1']}" style="position:absolute;left:230px;top:300px;width:190px;height:6px;background:{INK};transform-origin:0 50%"></div>
      <div id="{ids['x']}" style="position:absolute;left:350px;top:238px;font-weight:900;font-size:70px;color:#E86A5B">✕</div>
      <div id="{ids['arr2']}" style="position:absolute;left:110px;top:372px;width:6px;height:120px;background:{TEAL};transform-origin:50% 0"></div>
      <div id="{ids['fac']}" style="position:absolute;left:470px;top:440px;width:400px;height:130px;background:rgba(33,199,208,.16);border:3px solid {TEAL};display:flex;align-items:center;justify-content:center;font-weight:900;font-size:32px;text-align:center">Builds a plant<br>inside Indonesia</div>
      <div id="{ids['cap2']}" style="position:absolute;left:500px;top:720px;width:400px;font-weight:400;font-size:28px;color:{INK}">Firms invest inside a country to get around a trade barrier</div>
      <svg style="position:absolute;left:110px;top:480px" width="380" height="60"><path id="{ids['arr2']}p" d="M3 3 L3 30 L355 30" fill="none" stroke="{TEAL}" stroke-width="6" stroke-dasharray="420" stroke-dashoffset="420"/></svg>
    </div>''')
    c.a(f'tl.fromTo("#{ids["firm"]}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.5,ease:"power3.out"}},{t0+0.3:.3f});')
    c.a(f'tl.fromTo("#{ids["wall"]}",{{scaleY:0}},{{scaleY:1,duration:0.6,ease:"power3.out"}},{t0+0.5:.3f});')
    fade_in(c, "#" + ids["cap1"], t0 + 0.8, y=8)
    c.a(f'tl.fromTo("#{ids["arr1"]}",{{scaleX:0}},{{scaleX:1,duration:0.5,ease:"power2.in"}},{a1:.3f});')
    c.a(f'tl.fromTo("#{ids["x"]}",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.3,ease:"power2.out"}},{a1+0.5:.3f});')
    c.a(f'tl.set("#{ids["arr2"]}",{{opacity:0}},0);')
    c.a(f'tl.fromTo("#{ids["arr2"]}p",{{attr:{{"stroke-dashoffset":420}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.8,ease:"power2.inOut"}},{a2:.3f});')
    c.a(f'tl.fromTo("#{ids["fac"]}",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{a2+0.7:.3f});')
    fade_in(c, "#" + ids["cap2"], a2 + 1.0)

def r_list(c, b, t0):
    big = b.get("big")
    c.html.append('<div class="zone" style="display:flex;flex-direction:column;justify-content:center">')
    mask_line(c, b["title"], t0 + 0.2, cls="tag", style="font-size:28px;margin-bottom:24px")
    for i, it in enumerate(b["items"]):
        ii = c.id("li"); bi = c.id("lb")
        c.html.append(f'<div id="{ii}" style="display:flex;align-items:center;gap:26px;padding:{22 if big else 16}px 0;border-top:1px solid rgba(255,255,255,.14)">'
                      f'<div id="{bi}" style="width:18px;height:18px;background:{TEAL};flex:none"></div>'
                      f'<div style="font-weight:{900 if big else 700};font-size:{70 if big else 44}px;line-height:1.15">{E(it)}</div></div>')
        c.a(f'tl.fromTo("#{ii}",{{opacity:0,x:40}},{{opacity:1,x:0,duration:0.5,ease:"power3.out"}},{b["at"][i]:.3f});')
        c.a(f'tl.fromTo("#{bi}",{{scale:0}},{{scale:1,duration:0.35,ease:"back.out(2.5)"}},{b["at"][i]+0.15:.3f});')
    if b.get("footer"):
        fi = c.id("ft")
        c.html.append(f'<div id="{fi}" style="margin-top:34px;align-self:flex-start;font-weight:900;font-size:38px;color:{NAVY};background:{TEAL};padding:10px 22px">{E(b["footer"])}</div>')
        c.a(f'tl.fromTo("#{fi}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.5,ease:"power3.out"}},{b["at_footer"]:.3f});')
    c.html.append("</div>")

def r_oli(c, b, t0):
    c.html.append('<div class="zone" style="top:100px">')
    mask_line(c, b["title"], t0 + 0.2, cls="tag", style="font-size:28px")
    if b.get("sub"):
        si = c.id("os")
        c.html.append(f'<div id="{si}" class="h2" style="margin-top:14px;font-size:38px">{E(b["sub"])}</div>')
        fade_in(c, "#" + si, t0 + 0.6)
    top0 = 170 if b.get("sub") else 90
    for i, (L, name, desc) in enumerate(b["items"]):
        ii = c.id("ol"); li = c.id("oL")
        y = top0 + i * 200
        c.html.append(f'<div id="{ii}" style="position:absolute;left:0;top:{y}px;width:880px;height:176px;display:flex;gap:30px;align-items:center;background:rgba(255,255,255,.05);border-left:6px solid {TEAL};padding:0 30px">'
                      f'<div id="{li}" style="font-weight:900;font-size:110px;color:{TEAL};width:90px;line-height:1">{E(L)}</div>'
                      f'<div><div style="font-weight:900;font-size:40px">{E(name)}</div><div class="body" style="font-size:30px;color:{INK};opacity:.85">{E(desc)}</div></div></div>')
        c.a(f'tl.fromTo("#{ii}",{{opacity:0,clipPath:"inset(0% 100% 0% 0%)"}},{{opacity:1,clipPath:"inset(0% 0% 0% 0%)",duration:0.8,ease:"power3.inOut"}},{b["at"][i]-0.2:.3f});')
        c.a(f'tl.fromTo("#{li}",{{scale:1.5,opacity:0}},{{scale:1,opacity:1,duration:0.5,ease:"power3.out"}},{b["at"][i]:.3f});')
    c.html.append("</div>")

def r_line(c, b, t0):
    pts = b["pts"]; W, H = 760, 380; lo, hi = 15, 28
    xs = [60 + i * (W - 120) / (len(pts) - 1) for i in range(len(pts))]
    ys = [H - (v - lo) / (hi - lo) * H for _, v, _, _ in pts]
    c.html.append('<div class="zone">')
    mask_line(c, b["title"], t0 + 0.2, cls="tag", style="font-size:28px")
    ui = c.id("un")
    c.html.append(f'<div id="{ui}" class="body" style="margin-top:8px">{E(b["unit"])}</div>')
    fade_in(c, "#" + ui, t0 + 0.5)
    if b.get("note"):
        ni = c.id("nt")
        c.html.append(f'<div id="{ni}" class="body" style="position:absolute;left:0;top:690px;width:880px;font-size:30px;color:{INK}">{E(b["note"])}</div>')
        fade_in(c, "#" + ni, b["at_note"])
    seg = []
    for i in range(1, len(pts)):
        seg.append((xs[i - 1], ys[i - 1], xs[i], ys[i]))
    svg = [f'<svg style="position:absolute;left:40px;top:200px;overflow:visible" width="{W}" height="{H}">',
           f'<line x1="0" y1="{H}" x2="{W}" y2="{H}" stroke="rgba(255,255,255,.25)" stroke-width="2"/>']
    js = []
    for i, (x1, y1, x2, y2) in enumerate(seg):
        L = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        si = c.id("sg")
        svg.append(f'<line id="{si}" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{TEAL}" stroke-width="6" stroke-linecap="round" stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}"/>')
        js.append(f'tl.fromTo("#{si}",{{attr:{{"stroke-dashoffset":{L:.0f}}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.7,ease:"power2.inOut"}},{b["at"][i+1]-0.6:.3f});')
    for i, (lab, v, txt, note) in enumerate(pts):
        di = c.id("pd")
        svg.append(f'<circle id="{di}" cx="{xs[i]:.0f}" cy="{ys[i]:.0f}" r="12" fill="{INK}" stroke="{TEAL}" stroke-width="5"/>')
        js.append(f'tl.fromTo("#{di}",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:0.35,ease:"back.out(2.5)"}},{b["at"][i]:.3f});')
    svg.append("</svg>")
    c.html.append("".join(svg))
    for i, (lab, v, txt, note) in enumerate(pts):
        vi = c.id("pv"); li = c.id("pl")
        c.html.append(f'<div id="{vi}" style="position:absolute;left:{40+xs[i]-110:.0f}px;top:{200+ys[i]-96:.0f}px;width:220px;text-align:center;font-weight:900;font-size:50px">{E(txt)}</div>'
                      f'<div id="{li}" style="position:absolute;left:{40+xs[i]-110:.0f}px;top:{200+H+18}px;width:220px;text-align:center;font-weight:700;font-size:30px;color:{MUTED}">{E(lab)}{("<br><span style=color:"+TEAL+">"+E(note)+"</span>") if note else ""}</div>')
        js.append(f'tl.fromTo("#{vi}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.4}},{b["at"][i]+0.2:.3f});')
        js.append(f'tl.fromTo("#{li}",{{opacity:0}},{{opacity:1,duration:0.4}},{b["at"][i]:.3f});')
    c.js.extend(js)
    c.html.append("</div>")

def r_pie(c, b, t0):
    R = 150; C = 2 * 3.14159265 * R
    p1 = c.id("p1"); p2 = c.id("p2")
    c.html.append(f'''<div class="zone">
      <div style="position:absolute;left:0;top:70px">''')
    mask_line(c, b["title"].upper(), t0 + 0.2, cls="tag", style="font-size:28px")
    c.html.append(f'''</div>
      <svg style="position:absolute;left:40px;top:150px" width="420" height="420" viewBox="0 0 420 420">
        <circle cx="210" cy="210" r="{R}" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="{2*R-10}"/>
        <circle id="{p1}" cx="210" cy="210" r="{R/2}" fill="none" stroke="{TEAL}" stroke-width="{R}" stroke-dasharray="{C/2:.1f}" stroke-dashoffset="{C/2*0.85:.1f}" transform="rotate(-90 210 210)"/>
      </svg>
      <div id="{p2}" style="position:absolute;left:500px;top:220px;width:380px">
        <div class="h2" style="font-size:44px">Same-size cake.</div>
        <div class="h2 hl" style="font-size:44px;margin-top:12px">{E(b["sub"])}</div>
        <div class="body" style="margin-top:22px;font-size:24px">Illustration, not to scale</div>
      </div></div>''')
    c.a(f'tl.fromTo("#{p1}",{{attr:{{"stroke-dashoffset":{C/2*0.85:.1f}}}}},{{attr:{{"stroke-dashoffset":{C/2*0.55:.1f}}},duration:1.2,ease:"power2.inOut"}},{b["at_sub"]:.3f});')
    fade_in(c, "#" + p2, b["at_sub"] - 0.4)

def r_jv(c, b, t0):
    a1, a2, a3 = b["at"]
    ia = c.id("ja"); ib = c.id("jb"); ip = c.id("jp"); io = c.id("jo")
    box = f"width:400px;height:170px;border:3px solid {INK};display:flex;align-items:center;justify-content:center;text-align:center;font-weight:900;font-size:38px;line-height:1.1;padding:0 20px"
    c.html.append(f'''<div class="zone">
      <div id="{io}" class="tag" style="position:absolute;left:0;top:120px;font-size:28px">{E(b["origin"])}</div>
      <div id="{ia}" style="position:absolute;left:0;top:230px;{box}">{E(b["a"])}</div>
      <div id="{ip}" style="position:absolute;left:410px;top:270px;width:60px;text-align:center;font-weight:900;font-size:80px;color:{TEAL};line-height:1">+</div>
      <div id="{ib}" style="position:absolute;left:480px;top:230px;{box}">{E(b["b"])}</div>
    </div>''')
    c.a(f'tl.fromTo("#{ia}",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.55,ease:"power3.out"}},{a1:.3f});')
    c.a(f'tl.fromTo("#{ib}",{{opacity:0,x:40}},{{opacity:1,x:0,duration:0.55,ease:"power3.out"}},{a2:.3f});')
    c.a(f'tl.fromTo("#{ip}",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}},{a2+0.3:.3f});')
    fade_in(c, "#" + io, a3)

def r_stats(c, b, t0):
    c.html.append('<div class="zone" style="display:flex;flex-direction:column;justify-content:center;gap:6px">')
    for i, (big, lab) in enumerate(b["stats"]):
        si = c.id("st")
        c.html.append(f'<div id="{si}" style="padding:22px 0;border-top:1px solid rgba(255,255,255,.16)"><div style="font-weight:900;font-size:92px;letter-spacing:-.02em;line-height:1;color:{TEAL if i==0 else INK}">{E(big)}</div><div class="body" style="font-size:34px;margin-top:6px">{E(lab)}</div></div>')
        c.a(f'tl.fromTo("#{si}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.55,ease:"power3.out"}},{b["at"][i]:.3f});')
    c.html.append("</div>")

def r_badge(c, b, t0):
    i = c.id("bg"); r = c.id("br")
    c.html.append(f'''<div class="zone" style="display:flex;align-items:center">
      <div id="{i}" style="position:relative;padding:44px 48px;border:4px solid {TEAL};background:rgba(33,199,208,.10)">
        <div class="tag" style="font-size:28px">A REGIONAL FIRST</div>
        <div style="font-weight:900;font-size:60px;line-height:1.1;margin-top:16px">{E(b["text"])}</div>
      </div></div>''')
    c.a(f'tl.fromTo("#{i}",{{opacity:0,scale:0.92}},{{opacity:1,scale:1,duration:0.6,ease:"back.out(1.6)"}},{t0+0.2:.3f});')

def r_stat(c, b, t0):
    bi = c.id("sb"); li = c.id("sl"); si = c.id("ss")
    c.html.append(f'''<div class="zone" style="display:flex;flex-direction:column;justify-content:center">
      <div id="{bi}" style="font-weight:900;font-size:220px;letter-spacing:-.04em;line-height:.95;color:{TEAL}">{E(b["big"])}</div>
      <div id="{li}" class="h2" style="font-size:48px;margin-top:14px">{E(b["label"])}</div>
      <div id="{si}" style="margin-top:40px;align-self:flex-start;font-weight:700;font-size:36px;border-left:6px solid {INK};padding-left:22px">{E(b["sub"])}</div></div>''')
    c.a(f'tl.fromTo("#{bi}",{{opacity:0,scale:0.85,transformOrigin:"0% 50%"}},{{opacity:1,scale:1,duration:0.6,ease:"power3.out"}},{t0+0.25:.3f});')
    fade_in(c, "#" + li, t0 + 0.6)
    fade_in(c, "#" + si, b["at_sub"])

def r_compare(c, b, t0):
    c.html.append('<div class="zone" style="top:90px">')
    mask_line(c, b["title"], t0 + 0.2, cls="tag", style="font-size:28px")
    k = 0
    for ri, (rname, unit, a, bb) in enumerate(b["rows"]):
        top = 80 + ri * 340
        rn = c.id("cr")
        c.html.append(f'<div id="{rn}" style="position:absolute;left:0;top:{top}px"><span class="h2" style="font-size:38px">{E(rname)}</span><span class="body" style="font-size:28px;margin-left:14px">{E(unit)}</span></div>')
        fade_in(c, "#" + rn, b["at"][k] - 0.3)
        mx = max(a[1], bb[1])
        for j, (lab, v, txt) in enumerate((a, bb)):
            w = 560 * v / mx; y = top + 70 + j * 110
            bi = c.id("cb"); vi = c.id("cv")
            col = TEAL if lab == "Indonesia" else "rgba(255,255,255,.4)"
            c.html.append(f'<div style="position:absolute;left:0;top:{y}px;width:190px;font-weight:700;font-size:32px;line-height:84px">{E(lab)}</div>'
                          f'<div id="{bi}" style="position:absolute;left:200px;top:{y}px;width:{w:.0f}px;height:84px;background:{col};transform-origin:0 50%"></div>'
                          f'<div id="{vi}" style="position:absolute;left:{200+w+18:.0f}px;top:{y}px;line-height:84px;font-weight:900;font-size:52px">{E(txt)}</div>')
            ta = b["at"][k]; k += 1
            c.a(f'tl.fromTo("#{bi}",{{scaleX:0}},{{scaleX:1,duration:0.9,ease:"power3.out"}},{ta:.3f});')
            fade_in(c, "#" + vi, ta + 0.6, y=0, dur=0.4)
    c.html.append("</div>")

ZONE_SOLO = {"kw": r_kw, "strike": r_strike, "map": r_map, "donut": r_donut, "roster": r_roster, "motion": r_motion, "four": r_four,
             "term": r_term, "bars": r_bars, "bars2": r_bars2, "quote": r_quote, "tariff": r_tariff, "list": r_list, "oli": r_oli,
             "line": r_line, "pie": r_pie, "jv": r_jv, "stats": r_stats, "badge": r_badge, "stat": r_stat, "compare": r_compare}

def kb_tween(c, sel, kb, t0, dur):
    frm, to = {"in": ("scale:1.02,x:0", "scale:1.14,x:0"), "out": ("scale:1.16,x:0", "scale:1.03,x:0"),
               "left": ("scale:1.12,x:40", "scale:1.12,x:-40"), "right": ("scale:1.12,x:-40", "scale:1.12,x:40")}[kb or "in"]
    c.a(f'tl.fromTo("{sel}",{{{frm}}},{{{to},duration:{dur:.2f},ease:"none"}},{t0:.3f});')

def r_photo(c, b, t0, t1, img_ok):
    L = b["L"]; dur = t1 - t0
    if L == "split":
        bx, by, bw, bh = 700, 96, 1160, 652
        cap_top = 772
    else:  # pip: full frame
        bx, by, bw, bh = 0, 0, 1920, 1080
        cap_top = None
    pb = c.id("pb"); im = c.id("im")
    src = f"assets/img/{b['img']}.jpg"
    c.html.append(f'<div id="{pb}" class="photo-box" style="left:{bx}px;top:{by}px;width:{bw}px;height:{bh}px"><img id="{im}" src="{src}" alt=""/>'
                  + ('<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,12,24,.0) 20%,rgba(6,12,24,.35) 60%,rgba(6,12,24,.0)),linear-gradient(0deg,rgba(6,12,24,.92) 0%,rgba(6,12,24,.55) 30%,rgba(6,12,24,0) 60%)"></div>' if L == "pip" else
                     '<div style="position:absolute;inset:0;box-shadow:inset 0 0 0 1px rgba(255,255,255,.12)"></div>')
                  + '</div>')
    c.a(f'tl.fromTo("#{pb}",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:0.9,ease:"power3.inOut"}},{t0+0.05:.3f});')
    kb_tween(c, "#" + im, b.get("kb"), t0, dur + 0.2)
    # captions
    if L == "split":
        c.html.append(f'<div style="position:absolute;left:{bx}px;top:{cap_top}px;width:{bw}px">')
    else:
        c.html.append(f'<div style="position:absolute;left:520px;top:{410 if b.get("count") else 600}px;width:1300px">')
    if b.get("tag"):
        mask_line(c, b["tag"], t0 + 0.5, cls="tag", style="font-size:26px")
    if b.get("title"):
        mask_line(c, b["title"], b.get("at_title", t0 + 0.7), cls="h1", style=f"font-size:{52 if L=='split' else 66}px;margin-top:8px")
    if b.get("sub"):
        si = c.id("ps")
        c.html.append(f'<div id="{si}" class="body" style="margin-top:8px;color:{INK};font-size:{30 if L=="split" else 34}px">{E(b["sub"])}</div>')
        fade_in(c, "#" + si, b.get("at_sub", t0 + 1.2))
    c.html.append("</div>")
    # stats strip over the split photo
    if b.get("stats"):
        for i, (big, lab) in enumerate(b["stats"]):
            si = c.id("pst")
            x = bx + 30 + i * 380
            c.html.append(f'<div id="{si}" style="position:absolute;left:{x}px;top:{by+bh-170}px;width:360px;padding:18px 22px;background:rgba(8,16,30,.82);border-top:4px solid {TEAL}">'
                          f'<div style="font-weight:900;font-size:36px;line-height:1;white-space:nowrap">{E(big)}</div><div class="body" style="font-size:26px;margin-top:6px">{E(lab)}</div></div>')
            c.a(f'tl.fromTo("#{si}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{b["at_stats"][i]:.3f});')
    if b.get("steps"):
        n = len(b["steps"])
        if L == "split":
            sx, sy, sw = bx + 30, by + bh - 120, (bw - 60)
        else:
            sx, sy, sw = 520, 430, 1300
        cw = (sw - (n - 1) * 60) / n
        for i, s in enumerate(b["steps"]):
            si = c.id("stp")
            x = sx + i * (cw + 60)
            c.html.append(f'<div id="{si}" style="position:absolute;left:{x:.0f}px;top:{sy}px;width:{cw:.0f}px;height:88px;display:flex;align-items:center;justify-content:center;text-align:center;background:rgba(8,16,30,.85);border:2px solid {TEAL};font-weight:900;font-size:{28 if L=="split" else 36}px;letter-spacing:.04em">{E(s)}</div>')
            c.a(f'tl.fromTo("#{si}",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:0.4,ease:"power3.out"}},{b["at_steps"][i]:.3f});')
            if i < n - 1:
                ai = c.id("sa")
                c.html.append(f'<div id="{ai}" style="position:absolute;left:{x+cw+10:.0f}px;top:{sy+28}px;width:40px;height:32px;color:{TEAL};font-weight:900;font-size:34px;line-height:32px;text-align:center">→</div>')
                fade_in(c, "#" + ai, b["at_steps"][i] + 0.3, y=0, dur=0.3)
    if b.get("stamp"):
        si = c.id("stm")
        c.html.append(f'<div id="{si}" style="position:absolute;left:{bx+bw-430}px;top:{by+60}px;padding:14px 34px;border:8px solid #E86A5B;color:#E86A5B;font-weight:900;font-size:92px;letter-spacing:.08em;transform:rotate(-8deg)">{E(b["stamp"])}</div>')
        c.a(f'tl.fromTo("#{si}",{{opacity:0,scale:1.8,rotation:-8}},{{opacity:1,scale:1,rotation:-8,duration:0.35,ease:"power4.in"}},{b["at_stamp"]:.3f});')
    if b.get("count"):
        a, z = b["count"]
        ni = c.id("cn")
        c.html.append(f'<div style="position:absolute;left:520px;top:520px"><div id="{ni}" style="font-weight:900;font-size:230px;line-height:.9;letter-spacing:-.04em;color:{TEAL}">{a}</div>'
                      f'<div class="h2" style="font-size:48px">nickel smelters — up from {a}</div></div>')
        counter(c, ni, a, z, b["at_count"], 1.8, 0)
    return pb

def r_dual(c, b, t0, t1):
    dur = t1 - t0
    for i, (img, (tag, txt)) in enumerate(zip(b["imgs"], (b["left"], b["right"]))):
        x = 700 + i * 590
        pb = c.id("db"); im = c.id("di"); ti = c.id("dt")
        c.html.append(f'<div id="{pb}" class="photo-box" style="left:{x}px;top:96px;width:570px;height:520px"><img id="{im}" src="assets/img/{img}.jpg" alt=""/></div>'
                      f'<div id="{ti}" style="position:absolute;left:{x}px;top:640px;width:570px"><div class="tag" style="font-size:28px">{E(tag)}</div><div class="h2" style="font-size:38px;margin-top:8px">{E(txt)}</div></div>')
        ta = b["at"][i]
        c.a(f'tl.fromTo("#{pb}",{{clipPath:"inset(100% 0% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:0.8,ease:"power3.inOut"}},{ta-0.3:.3f});')
        kb_tween(c, "#" + im, "in" if i == 0 else "out", t0, dur)
        fade_in(c, "#" + ti, ta)
    fi = c.id("df")
    c.html.append(f'<div id="{fi}" style="position:absolute;left:700px;top:820px;font-weight:900;font-size:40px;color:{NAVY};background:{TEAL};padding:8px 22px">{E(b["footer"])}</div>')
    c.a(f'tl.fromTo("#{fi}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.5,ease:"power3.out"}},{b["at_footer"]:.3f});')

def r_cphoto(c, b, t0, t1):
    dur = t1 - t0
    pb = c.id("cp"); im = c.id("ci")
    c.html.append(f'<div id="{pb}" class="photo-box" style="left:700px;top:96px;width:1160px;height:330px"><img id="{im}" src="assets/img/{b["img"]}.jpg" alt=""/>'
                  f'<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,12,24,.85),rgba(6,12,24,.2) 60%)"></div>'
                  f'<div style="position:absolute;left:40px;top:70px"><div class="tag" style="font-size:28px">C{b["n"]} OF 3</div><div style="font-weight:900;font-size:110px;letter-spacing:-.02em;line-height:1">{E(b["name"])}</div></div></div>')
    c.a(f'tl.fromTo("#{pb}",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:0.9,ease:"power3.inOut"}},{t0+0.05:.3f});')
    kb_tween(c, "#" + im, "left", t0, dur)
    for i, p in enumerate(b["points"]):
        pi = c.id("cpt")
        c.html.append(f'<div id="{pi}" style="position:absolute;left:700px;top:{456+i*78}px;width:1160px;display:flex;gap:22px;align-items:center"><div style="width:16px;height:16px;background:{TEAL};flex:none"></div><div style="font-weight:700;font-size:38px">{E(p)}</div></div>')
        c.a(f'tl.fromTo("#{pi}",{{opacity:0,x:30}},{{opacity:1,x:0,duration:0.5,ease:"power3.out"}},{b["at"][i]:.3f});')
    ti = c.id("tr")
    c.html.append(f'<div id="{ti}" style="position:absolute;left:700px;top:{466+len(b["points"])*78}px;display:flex;gap:18px;align-items:baseline;padding:12px 22px;border:2px solid rgba(255,255,255,.35)"><span class="tag" style="font-size:24px;color:{MUTED}">TRADE-OFF</span><span style="font-weight:700;font-size:32px">{E(b["tradeoff"])}</span></div>')
    c.a(f'tl.fromTo("#{ti}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{b["at_trade"]:.3f});')

# ---------- subtitles ----------
def subtitles(c, a, b):
    out = []
    for k, cu in enumerate(CUES):
        if cu["end"] <= a or cu["start"] >= b:
            continue
        nxt = CUES[k + 1]["start"] if k + 1 < len(CUES) else 1e9
        s = max(cu["start"], a) - a; e = min(cu["end"] + 0.25, nxt - 0.02, b) - a
        if e - s < 0.3:
            continue
        i = c.id("cap")
        out.append(f'<div id="{i}w" class="clip cap" data-start="{q(s)}" data-duration="{q(e-s)}" data-track-index="3"><span id="{i}">{E(cu["text"])}</span></div>')
        c.a(f'tl.fromTo("#{i}",{{opacity:0,y:6}},{{opacity:1,y:0,duration:0.14,ease:"power1.out"}},{q(s):.3f});')
    return "\n".join(out)

CAP_CSS = f"""
.cap {{ position:absolute; left:940px; width:940px; bottom:42px; display:flex; justify-content:center; z-index:30; }}
.cap span {{ display:inline-block; max-width:940px; text-align:center; font-weight:700; font-size:34px; line-height:1.25; color:#fff; background:rgba(5,10,20,.78); padding:8px 20px 10px; border-radius:4px; }}
"""

# ---------- section composition ----------
def section_html(s):
    n = s["n"]; a, b = s["src"]; D = s["dur"]; cx = s["cx"]
    c = Ctx(f"s{n}")
    beats = BEATS[n]
    body = []
    # background
    body.append(f'<div class="ground"></div><div id="s{n}tex" style="position:absolute;inset:0">{tex_svg()}</div><div class="grain"></div>')
    # speaker stack
    f0 = face_at(beats[0]["t0"], beats[0]["t1"], s)
    x0, y0, k0 = frame_for(beats[0]["L"], f0)
    body.append(f'''<div id="s{n}clip" style="position:absolute;inset:0;z-index:10;clip-path:{CLIP[beats[0]["L"]]}">
      <div id="s{n}move" style="position:absolute;left:0;top:0;width:{VW}px;height:{VH}px;transform-origin:0 0">
          <video id="s{n}v" class="clip" data-start="0" data-duration="{D}" data-media-start="{a}" data-track-index="0" muted playsinline src="assets/video/speakers.mp4"
            style="position:absolute;left:0;top:0;width:{VW}px;height:{VH}px;object-fit:fill"></video>
          <div style="position:absolute;left:-40px;top:{0.655*VH:.0f}px;width:{VW+80}px;height:{0.345*VH+40:.0f}px;background:linear-gradient(180deg,rgba(9,18,34,0) 0%,rgba(9,18,34,.96) 15%,#09121F 30%)"></div>
      </div>
    </div>
    <div id="s{n}edge" style="position:absolute;left:0;top:0;width:4px;height:1080px;background:{TEAL};z-index:11;opacity:.9"></div>
    <div id="s{n}pip" style="position:absolute;left:52px;top:436px;width:408px;height:508px;border:2px solid {TEAL};border-radius:18px;z-index:11;opacity:0"></div>''')
    c.a(f'tl.set("#s{n}move",{{x:{x0},y:{y0},scale:{k0}}},0);')
    edge_x = {"solo": 880, "punch": 880, "split": 640, "pip": -10}
    c.a(f'tl.set("#s{n}edge",{{x:{edge_x[beats[0]["L"]]}}},0);')
    c.a(f'tl.fromTo("#s{n}tex",{{x:0}},{{x:-160,duration:{D},ease:"none"}},0);')
    prevL = beats[0]["L"]
    # cinematic push-in of the whole stage at section start
    c.a(f'tl.fromTo("#s{n}stage",{{x:220,opacity:0,scale:1.03}},{{x:0,opacity:1,scale:1,duration:0.6,ease:"power3.out"}},0);')
    drift_dir = 1
    for bi, bt in enumerate(beats):
        t0 = max(0.0, bt["t0"] - a); t1 = min(D, bt["t1"] - a)
        L = bt["L"]
        face = face_at(bt["t0"], bt["t1"], s)
        pa, pb_ = (1.0, 1.035) if drift_dir > 0 else (1.035, 1.0)
        drift_dir *= -1
        xa, ya, ka = frame_for(L, face, pa)
        xb, yb, kb = frame_for(L, face, pb_)
        tt = max(0.0, t0 - 0.15)
        if bi > 0:
            if L != prevL:
                c.a(f'tl.to("#s{n}clip",{{clipPath:"{CLIP[L]}",duration:0.75,ease:"power3.inOut"}},{tt:.3f});')
                c.a(f'tl.to("#s{n}edge",{{x:{edge_x[L]},opacity:{0 if L=="pip" else .9},duration:0.75,ease:"power3.inOut"}},{tt:.3f});')
                c.a(f'tl.to("#s{n}pip",{{opacity:{1 if L=="pip" else 0},duration:0.4}},{tt+(0.45 if L=="pip" else 0):.3f});')
            c.a(f'tl.to("#s{n}move",{{x:{xa},y:{ya},scale:{ka},duration:0.75,ease:"power3.inOut"}},{tt:.3f});')
            ds = tt + 0.75
        else:
            c.a(f'tl.set("#s{n}move",{{x:{xa},y:{ya},scale:{ka}}},0);')
            ds = 0.0
        if t1 - ds > 0.6:
            c.a(f'tl.to("#s{n}move",{{x:{xb},y:{yb},scale:{kb},duration:{t1-ds-0.16:.2f},ease:"sine.inOut"}},{ds:.3f});')
        if bi > 0 and (L != prevL or bt["kind"] in ("photo", "dual", "cphoto")):
            SFX.append((round(s["start"] + t0, 3), "swish"))
        if bt.get("stamp"):
            SFX.append((round(s["start"] + bt["at_stamp"] - a + 0.3, 3), "stamp"))
        prevL = L
        if not bt["kind"]:
            continue
        # beat content container
        bid = f"s{n}b{bi}"
        body.append(f'<div id="{bid}w" class="clip beat" data-start="{q(t0)}" data-duration="{q(t1-t0)}" data-track-index="2" style="position:absolute;inset:0;z-index:{5 if L=="pip" else 12}"><div id="{bid}" style="position:absolute;inset:0">')
        c.html = []
        lt0 = t0  # local times for renderer: convert all at[] from src-absolute to local
        bb = localize(bt, a)
        if bt["kind"] == "photo":
            r_photo(c, bb, lt0, t1, True)
        elif bt["kind"] == "dual":
            r_dual(c, bb, lt0, t1)
        elif bt["kind"] == "cphoto":
            r_cphoto(c, bb, lt0, t1)
        else:
            if bt["kind"] == "map":
                r_map(c, bb, lt0)
            else:
                ZONE_SOLO[bt["kind"]](c, bb, lt0)
        body.extend(c.html)
        body.append("</div></div>")
        # exit
        c.a(f'tl.to("#{bid}",{{opacity:0,duration:0.35,ease:"power2.in"}},{max(t0+0.5, t1-0.4):.3f});')
    # lower third
    lt = f"s{n}lt"
    body.append(f'''<div class="clip" data-start="0.6" data-duration="6.4" data-track-index="4" style="position:absolute;left:44px;top:792px;z-index:25">
      <div id="{lt}" style="position:relative;padding:18px 28px 20px 30px;background:rgba(7,14,27,.86)">
        <div id="{lt}bar" style="position:absolute;left:0;top:0;width:6px;height:100%;background:{TEAL};transform-origin:50% 100%"></div>
        <div class="mask tag" style="font-size:22px"><span id="{lt}t">Section 0{n} · {E(s["word"].title())}</span></div>
        <div class="mask" style="font-weight:900;font-size:52px;letter-spacing:.01em;line-height:1.1;margin-top:6px"><span id="{lt}n">{E(s["name"])}</span></div>
        <div class="mask" style="font-weight:400;font-size:28px;color:{MUTED};margin-top:2px"><span id="{lt}r">{E(s["role"])}</span></div>
      </div></div>''')
    c.a(f'tl.fromTo("#{lt}",{{clipPath:"inset(0% 100% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:0.7,ease:"power3.inOut"}},0.6);')
    c.a(f'tl.fromTo("#{lt}bar",{{scaleY:0}},{{scaleY:1,duration:0.5,ease:"power3.out"}},0.6);')
    for j, k in enumerate(["t", "n", "r"]):
        c.a(f'tl.fromTo("#{lt}{k}",{{yPercent:110}},{{yPercent:0,duration:0.6,ease:"power3.out"}},{0.9+j*0.12:.2f});')
    c.a(f'tl.to("#{lt}",{{clipPath:"inset(0% 0% 0% 100%)",duration:0.5,ease:"power3.in"}},6.4);')
    body.append(subtitles(c, a, b))
    js = "\n".join(c.js)
    return f'''<template>
<style>{BASE_CSS}{MAP_CSS}{CAP_CSS}</style>
<div id="root" data-composition-id="sec{n}" data-width="1920" data-height="1080" data-duration="{D}">
<div id="s{n}stage" style="position:absolute;inset:0">
{chr(10).join(body)}
</div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["sec{n}"] = tl;
</script>
</template>'''

TIME_KEYS = ("t0", "t1", "at_sub", "at_title", "at_extra", "at_verdict", "at_badge", "at_term", "at_stamp", "at_count", "at_note",
             "at_footer", "at_main", "at_trade")
def localize(bt, a):
    d = dict(bt)
    for k in TIME_KEYS:
        if k in d and isinstance(d[k], (int, float)):
            d[k] = d[k] - a
    for k in ("at", "at_stats", "at_steps"):
        if k in d and isinstance(d[k], list):
            d[k] = [x - a for x in d[k]]
        elif k in d and isinstance(d[k], (int, float)):
            d[k] = d[k] - a
    return d

# ---------- card ----------
def card_html(s):
    n = s["n"]; p = f"c{n}"
    return f'''<template>
<style>{BASE_CSS}</style>
<div id="root" data-composition-id="card{n}" data-width="1920" data-height="1080" data-duration="{CARD_D}">
  <div class="ground"></div><div id="{p}tex" style="position:absolute;inset:0">{tex_svg()}</div><div class="grain"></div>
  <div id="{p}all" style="position:absolute;inset:0">
    <div style="position:absolute;left:180px;top:300px">
      <div class="mask" style="font-weight:900;font-size:300px;line-height:.9;letter-spacing:-.04em;color:{TEAL}"><span id="{p}num">0{n}</span></div>
    </div>
    <div id="{p}rule" class="rule" style="position:absolute;left:180px;top:600px;width:1100px"></div>
    <div style="position:absolute;left:180px;top:630px">
      <div class="mask tag" style="font-size:30px"><span id="{p}sec">Section 0{n} of 04</span></div>
      <div class="mask" style="font-weight:900;font-size:120px;letter-spacing:-.02em;line-height:1.05;margin-top:6px"><span id="{p}word">{E(s["word"])}</span></div>
    </div>
    <div style="position:absolute;left:1000px;top:330px;width:740px;text-align:right">
      <div class="mask" style="font-weight:900;font-size:64px;line-height:1.05"><span id="{p}name">{E(s["name"])}</span></div>
      <div class="mask" style="font-weight:400;font-size:34px;color:{MUTED};margin-top:10px"><span id="{p}role">{E(s["role"])}</span></div>
    </div>
  </div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#{p}tex",{{x:0,scale:1.05}},{{x:-60,scale:1.1,duration:{CARD_D},ease:"none"}},0);
tl.fromTo("#{p}num",{{yPercent:110}},{{yPercent:0,duration:0.7,ease:"power4.out"}},0.05);
tl.fromTo("#{p}rule",{{scaleX:0}},{{scaleX:1,duration:0.8,ease:"power3.inOut"}},0.2);
tl.fromTo("#{p}sec",{{yPercent:110}},{{yPercent:0,duration:0.5,ease:"power3.out"}},0.4);
tl.fromTo("#{p}word",{{yPercent:110}},{{yPercent:0,duration:0.6,ease:"power3.out"}},0.5);
tl.fromTo("#{p}name",{{yPercent:110}},{{yPercent:0,duration:0.6,ease:"power3.out"}},0.7);
tl.fromTo("#{p}role",{{yPercent:110}},{{yPercent:0,duration:0.5,ease:"power3.out"}},0.85);
tl.to("#{p}all",{{x:-260,opacity:0,duration:0.45,ease:"power3.in"}},{CARD_D-0.45});
window.__timelines["card{n}"] = tl;
</script>
</template>'''

# ---------- opening ----------
def open_html():
    m = MAP["indo"]
    mk = ""
    for key in ("Jakarta", "Morowali"):
        x, y = m["pts"][key]
        mk += f'<circle id="om{key}r" class="mk-ring" cx="{x}" cy="{y}" r="16"/><circle id="om{key}" class="mk-dot" cx="{x}" cy="{y}" r="9"/>'
    shots = [
        ("space_indonesia", 0.0, 3.6, "in", "Inside every electric car battery…", "…there is nickel."),
        ("north_jakarta", 3.4, 7.0, "left", "And more than half of the world’s nickel", "comes from one country."),
    ]
    html_ = [f'<div class="ground"></div>']
    js = []
    for i, (img, a, b, kb, l1, l2) in enumerate(shots):
        html_.append(f'<div class="clip" data-start="{a}" data-duration="{b-a}" data-track-index="1" style="position:absolute;inset:0;z-index:{2+i}"><div id="os{i}" style="position:absolute;inset:0">'
                     f'<div class="photo-box" style="inset:0;left:0;top:0;width:1920px;height:1080px"><img id="osi{i}" src="assets/img/{img}.jpg" alt=""/></div>'
                     f'<div style="position:absolute;inset:0;background:linear-gradient(0deg,rgba(6,12,24,.85),rgba(6,12,24,.1) 55%),linear-gradient(90deg,rgba(6,12,24,.6),rgba(6,12,24,0) 60%)"></div>'
                     f'<div style="position:absolute;left:140px;top:720px"><div class="mask h1" style="font-size:66px"><span id="ost{i}a">{E(l1)}</span></div><div class="mask h1 hl" style="font-size:66px"><span id="ost{i}b">{E(l2)}</span></div></div>'
                     f'</div></div>')
        frm, to = {"in": ("scale:1.05", "scale:1.2"), "left": ("scale:1.15,x:60", "scale:1.15,x:-60")}[kb]
        js.append(f'tl.fromTo("#osi{i}",{{{frm}}},{{{to},duration:{b-a+0.4},ease:"none"}},{a});')
        js.append(f'tl.fromTo("#os{i}",{{opacity:0}},{{opacity:1,duration:{0.8 if i==0 else 0.5},ease:"power2.out"}},{a});')
        js.append(f'tl.fromTo("#ost{i}a",{{yPercent:110}},{{yPercent:0,duration:0.7,ease:"power3.out"}},{a+0.4});')
        js.append(f'tl.fromTo("#ost{i}b",{{yPercent:110}},{{yPercent:0,duration:0.7,ease:"power3.out"}},{a+1.4});')
    # map shot 6.8 - 10.8
    html_.append(f'''<div class="clip" data-start="6.8" data-duration="4.2" data-track-index="1" style="position:absolute;inset:0;z-index:5"><div id="omap" style="position:absolute;inset:0">
      <div class="ground"></div>
      <div id="omapg" style="position:absolute;left:0;top:0;width:1920px;height:1080px">{map_svg("indo", extra=mk)}</div>
      <div style="position:absolute;left:140px;top:150px"><div class="mask tag" style="font-size:30px"><span id="omt1">54% OF THE WORLD’S NICKEL, 2023</span></div>
      <div class="mask" style="font-weight:900;font-size:130px;letter-spacing:.04em;line-height:1"><span id="omt2">INDONESIA</span></div></div>
      <div id="omlJ" style="position:absolute;left:{m["pts"]["Jakarta"][0]+30}px;top:{m["pts"]["Jakarta"][1]+6}px;font-weight:700;font-size:28px;background:rgba(10,20,38,.82);padding:6px 14px;border-left:4px solid {TEAL}">Jakarta</div>
      <div id="omlM" style="position:absolute;left:{m["pts"]["Morowali"][0]+30}px;top:{m["pts"]["Morowali"][1]-30}px;font-weight:700;font-size:28px;background:rgba(10,20,38,.82);padding:6px 14px;border-left:4px solid {TEAL}">Morowali</div>
    </div></div>''')
    js += [
        'tl.fromTo("#omap",{opacity:0},{opacity:1,duration:0.5},6.8);',
        'tl.fromTo("#omapg",{clipPath:"inset(0% 100% 0% 0%)",scale:1.25,transformOrigin:"55% 55%"},{clipPath:"inset(0% 0% 0% 0%)",duration:1.2,ease:"power3.inOut"},6.8);',
        'tl.to("#omapg",{scale:1.02,duration:4.2,ease:"power2.out"},6.8);',
        'tl.fromTo("#omt2",{yPercent:110},{yPercent:0,duration:0.8,ease:"power4.out"},7.3);',
        'tl.fromTo("#omt1",{yPercent:110},{yPercent:0,duration:0.6,ease:"power3.out"},7.9);',
        'tl.fromTo("#omJakarta",{scale:0,transformOrigin:"50% 50%"},{scale:1,duration:0.4,ease:"back.out(2)"},8.4);',
        'tl.fromTo("#omJakartar",{scale:0.6,opacity:1,transformOrigin:"50% 50%"},{scale:3.4,opacity:0,duration:1.2,ease:"power2.out",repeat:1},8.5);',
        'tl.fromTo("#omlJ",{opacity:0,x:-12},{opacity:1,x:0,duration:0.4},8.6);',
        'tl.fromTo("#omMorowali",{scale:0,transformOrigin:"50% 50%"},{scale:1,duration:0.4,ease:"back.out(2)"},9.0);',
        'tl.fromTo("#omMorowalir",{scale:0.6,opacity:1,transformOrigin:"50% 50%"},{scale:3.4,opacity:0,duration:1.2,ease:"power2.out",repeat:1},9.1);',
        'tl.fromTo("#omlM",{opacity:0,x:-12},{opacity:1,x:0,duration:0.4},9.2);',
    ]
    # port + investment arrows 10.8 - 13.2
    arrows = ""
    for j, (x1, y1) in enumerate([(-100, 160), (-100, 520), (2020, 260), (2020, 760)]):
        arrows += f'<path id="oar{j}" d="M{x1} {y1} Q 960 {540 if j%2 else 300} 960 540" fill="none" stroke="{TEAL}" stroke-width="5" stroke-dasharray="1400" stroke-dashoffset="1400" opacity=".9"/>'
    html_.append(f'''<div class="clip" data-start="10.8" data-duration="2.6" data-track-index="1" style="position:absolute;inset:0;z-index:6"><div id="oport" style="position:absolute;inset:0">
      <div class="photo-box" style="left:0;top:0;width:1920px;height:1080px"><img id="oporti" src="assets/img/imip_port.jpg" alt=""/></div>
      <div style="position:absolute;inset:0;background:linear-gradient(0deg,rgba(6,12,24,.85),rgba(6,12,24,.15) 60%)"></div>
      <svg style="position:absolute;left:0;top:0" width="1920" height="1080">{arrows}</svg>
      <div style="position:absolute;left:140px;top:760px"><div class="mask h1" style="font-size:66px"><span id="opt1">In 2020, it made one bold decision.</span></div></div>
    </div></div>''')
    js += ['tl.fromTo("#oport",{opacity:0},{opacity:1,duration:0.35},10.8);',
           'tl.fromTo("#oporti",{scale:1.18,x:-40},{scale:1.08,x:40,duration:3,ease:"none"},10.8);',
           'tl.fromTo("#opt1",{yPercent:110},{yPercent:0,duration:0.7,ease:"power3.out"},11.1);']
    for j in range(4):
        js.append(f'tl.fromTo("#oar{j}",{{attr:{{"stroke-dashoffset":1400}}}},{{attr:{{"stroke-dashoffset":0}},duration:1.4,ease:"power2.inOut"}},{10.9+j*0.15:.2f});')
    # title 13.2 - 16
    html_.append(f'''<div class="clip" data-start="13.2" data-duration="2.8" data-track-index="1" style="position:absolute;inset:0;z-index:7"><div id="otitle" style="position:absolute;inset:0">
      <div class="ground"></div><div id="ottex" style="position:absolute;inset:0">{tex_svg()}</div>
      <div style="position:absolute;left:0;top:330px;width:1920px;text-align:center">
        <div class="mask" style="font-weight:900;font-size:200px;letter-spacing:.12em;line-height:1;padding-left:.12em"><span id="ot1">INDONESIA</span></div>
        <div id="otr" class="rule" style="width:760px;margin:34px auto 30px;transform-origin:50% 50%"></div>
        <div class="mask" style="font-weight:700;font-size:58px;letter-spacing:.34em;color:{TEAL};padding-left:.34em"><span id="ot2">FOREIGN DIRECT INVESTMENT</span></div>
        <div class="mask" style="font-weight:400;font-size:30px;letter-spacing:.2em;color:{MUTED};margin-top:40px"><span id="ot3">NICKEL · POLICY · POWER · FUTURE</span></div>
      </div></div></div>''')
    js += ['tl.fromTo("#otitle",{opacity:0},{opacity:1,duration:0.25},13.2);',
           'tl.fromTo("#ottex",{scale:1.0},{scale:1.08,duration:2.8,ease:"none"},13.2);',
           'tl.fromTo("#ot1",{yPercent:110,scale:1.12},{yPercent:0,scale:1,duration:1.1,ease:"power4.out"},13.25);',
           'tl.fromTo("#otr",{scaleX:0},{scaleX:1,duration:0.9,ease:"power3.inOut"},13.6);',
           'tl.fromTo("#ot2",{yPercent:110},{yPercent:0,duration:0.8,ease:"power3.out"},13.85);',
           'tl.fromTo("#ot3",{yPercent:110},{yPercent:0,duration:0.7,ease:"power3.out"},14.3);',
           'tl.to("#otitle",{opacity:0,duration:0.35,ease:"power2.in"},15.6);']
    return f'''<template>
<style>{BASE_CSS}{MAP_CSS}</style>
<div id="root" data-composition-id="open" data-width="1920" data-height="1080" data-duration="{OPEN_D}">
{chr(10).join(html_)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["open"] = tl;
</script>
</template>'''

# ---------- ending ----------
def end_html(credits):
    mont = [("north_jakarta", 0.0), ("imip2", 2.0), ("cells", 4.0), ("priok_ct", 6.0)]
    h = ['<div class="ground"></div>']
    js = []
    for i, (img, a) in enumerate(mont):
        h.append(f'<div class="clip" data-start="{a}" data-duration="{2.6 if i<3 else 3.2}" data-track-index="1" style="position:absolute;inset:0;z-index:{2+i}"><div id="em{i}" style="position:absolute;inset:0">'
                 f'<div class="photo-box" style="left:0;top:0;width:1920px;height:1080px"><img id="emi{i}" src="assets/img/{img}.jpg" alt=""/></div>'
                 f'<div style="position:absolute;inset:0;background:linear-gradient(0deg,rgba(6,12,24,.7),rgba(6,12,24,.1) 60%)"></div></div></div>')
        js.append(f'tl.fromTo("#em{i}",{{opacity:0}},{{opacity:1,duration:0.6,ease:"power1.inOut"}},{a});')
        js.append(f'tl.fromTo("#emi{i}",{{scale:1.04,x:{-30 if i%2 else 30}}},{{scale:1.14,x:{30 if i%2 else -30},duration:3.2,ease:"none"}},{a});')
    h.append(f'''<div class="clip" data-start="8.6" data-duration="7.0" data-track-index="1" style="position:absolute;inset:0;z-index:8"><div id="etk" style="position:absolute;inset:0">
      <div class="ground"></div><div style="position:absolute;inset:0">{tex_svg()}</div>
      <div style="position:absolute;left:200px;top:300px;width:1520px">
        <div class="mask tag" style="font-size:30px"><span id="etk0">THE TAKEAWAY</span></div>
        <div id="etk1" style="margin-top:30px;font-weight:900;font-size:84px;line-height:1.1;letter-spacing:-.02em">The gains from nickel must last <span class="hl">longer than the nickel itself.</span></div>
        <div id="etk2" class="body" style="margin-top:36px;font-size:34px">Worth it — if the bill is managed.</div>
      </div></div></div>''')
    js += ['tl.fromTo("#etk",{opacity:0},{opacity:1,duration:0.6},8.6);',
           'tl.fromTo("#etk0",{yPercent:110},{yPercent:0,duration:0.6,ease:"power3.out"},8.9);',
           'tl.fromTo("#etk1",{opacity:0,y:30},{opacity:1,y:0,duration:1.0,ease:"power3.out"},9.2);',
           'tl.fromTo("#etk2",{opacity:0,y:16},{opacity:1,y:0,duration:0.7,ease:"power2.out"},10.6);']
    h.append(f'''<div class="clip" data-start="15.6" data-duration="5.2" data-track-index="1" style="position:absolute;inset:0;z-index:9"><div id="eti" style="position:absolute;inset:0">
      <div class="ground"></div><div id="etitex" style="position:absolute;inset:0">{tex_svg()}</div>
      <div style="position:absolute;left:0;top:320px;width:1920px;text-align:center">
        <div class="mask" style="font-weight:900;font-size:150px;letter-spacing:.08em;line-height:1;padding-left:.08em"><span id="eti1">INDONESIA</span></div>
        <div class="mask" style="font-weight:700;font-size:54px;letter-spacing:.22em;color:{TEAL};margin-top:22px;padding-left:.22em"><span id="eti2">&amp; FOREIGN DIRECT INVESTMENT</span></div>
        <div id="etir" class="rule" style="width:640px;margin:40px auto 34px;transform-origin:50% 50%"></div>
        <div id="eti3" style="font-weight:700;font-size:34px;letter-spacing:.06em">Aiman Shafiq · Faris · Ainin Sofiya · Nur Iskandar</div>
      </div></div></div>''')
    js += ['tl.fromTo("#eti",{opacity:0},{opacity:1,duration:0.4},15.6);',
           'tl.fromTo("#etitex",{scale:1},{scale:1.08,duration:5.2,ease:"none"},15.6);',
           'tl.fromTo("#eti1",{yPercent:110},{yPercent:0,duration:1.0,ease:"power4.out"},15.7);',
           'tl.fromTo("#eti2",{yPercent:110},{yPercent:0,duration:0.8,ease:"power3.out"},16.1);',
           'tl.fromTo("#etir",{scaleX:0},{scaleX:1,duration:0.8,ease:"power3.inOut"},16.4);',
           'tl.fromTo("#eti3",{opacity:0,y:14},{opacity:1,y:0,duration:0.7},16.8);']
    cr = "".join(f'<div>{E(x)}</div>' for x in credits)
    h.append(f'''<div class="clip" data-start="20.8" data-duration="{END_D-20.8:.1f}" data-track-index="1" style="position:absolute;inset:0;z-index:10"><div id="ecr" style="position:absolute;inset:0">
      <div class="ground"></div>
      <div style="position:absolute;left:140px;top:90px;width:1640px">
        <div class="tag" style="font-size:24px">PHOTOGRAPHS — WIKIMEDIA COMMONS &amp; FLICKR (CREATIVE COMMONS)</div>
        <div style="margin-top:18px;columns:3;column-gap:50px;font-size:17px;line-height:1.45;color:{MUTED}">{cr}</div>
        <div style="margin-top:26px;font-size:18px;color:{MUTED}">Music &amp; sound effects: Epidemic Sound. Figures as stated by the speakers in their presentation.</div>
      </div></div></div>''')
    js += ['tl.fromTo("#ecr",{opacity:0},{opacity:1,duration:0.5},20.8);',
           f'tl.to("#ecr",{{opacity:0,duration:0.9}},{END_D-1.0:.1f});']
    return f'''<template>
<style>{BASE_CSS}</style>
<div id="root" data-composition-id="end" data-width="1920" data-height="1080" data-duration="{END_D}">
{chr(10).join(h)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["end"] = tl;
</script>
</template>'''

def index_html():
    hosts = [f'<div id="open" data-composition-id="open" data-composition-src="compositions/open.html" data-start="0" data-duration="{OPEN_D}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>']
    for s in SECTIONS:
        n = s["n"]
        hosts.append(f'<div id="card{n}" data-composition-id="card{n}" data-composition-src="compositions/card{n}.html" data-start="{s["card_start"]}" data-duration="{CARD_D}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
        hosts.append(f'<div id="sec{n}" data-composition-id="sec{n}" data-composition-src="compositions/sec{n}.html" data-start="{s["start"]}" data-duration="{s["dur"]}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
    hosts.append(f'<div id="end" data-composition-id="end" data-composition-src="compositions/end.html" data-start="{END_START}" data-duration="{END_D}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="assets/vendor/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ margin:0; width:1920px; height:1080px; overflow:hidden; background:#070E1B; }}
#root {{ position:relative; width:1920px; height:1080px; font-family:Inter, sans-serif; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080" data-fps="30">
<div id="bgfill" style="position:absolute;inset:0;background:#070E1B"></div>
{chr(10).join(hosts)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
window.__timelines["main"] = tl;
</script>
</body>
</html>'''

def main():
    meta = json.load(open(os.path.join(ROOT, "img", "meta.json")))
    os.makedirs(os.path.join(PROJ, "assets", "img"), exist_ok=True)
    os.makedirs(os.path.join(PROJ, "assets", "vendor"), exist_ok=True)
    shutil.copy(os.path.join(ROOT, "hf", "node_modules", "gsap", "dist", "gsap.min.js"), os.path.join(PROJ, "assets", "vendor", "gsap.min.js"))
    for k in meta:
        src = os.path.join(ROOT, "img", f"{k}.jpg")
        if os.path.exists(src):
            shutil.copy(src, os.path.join(PROJ, "assets", "img", f"{k}.jpg"))
    used = set()
    for n, bl in BEATS.items():
        for bt in bl:
            for k in ("img",):
                if bt.get(k): used.add(bt[k])
            for k in bt.get("imgs", []): used.add(k)
    used |= {"space_indonesia", "north_jakarta", "imip_port", "jakarta_skyline", "imip2", "cells", "priok_ct"}
    missing = sorted(u for u in used if u not in meta)
    if missing:
        print("MISSING IMAGES:", missing)
    credits = []
    for k in sorted(used):
        if k in meta:
            mm = meta[k]
            credits.append(f'{mm["title"].rsplit(".",1)[0]} — {mm["artist"] or "unknown"} ({mm["license"]})')
    open(os.path.join(PROJ, "index.html"), "w").write(index_html())
    open(os.path.join(COMP, "open.html"), "w").write(open_html())
    open(os.path.join(COMP, "end.html"), "w").write(end_html(credits))
    for s in SECTIONS:
        open(os.path.join(COMP, f"card{s['n']}.html"), "w").write(card_html(s))
        open(os.path.join(COMP, f"sec{s['n']}.html"), "w").write(section_html(s))
    timing = dict(sfx=SFX, open=OPEN_D, card=CARD_D, end_start=END_START, end=END_D, total=TOTAL,
                  sections=[dict(n=s["n"], src=s["src"], card_start=s["card_start"], start=s["start"], dur=s["dur"], bed=s["bed"]) for s in SECTIONS])
    json.dump(timing, open(os.path.join(ROOT, "build", "timing.json"), "w"), indent=1)
    json.dump({k: meta[k] for k in sorted(used) if k in meta}, open(os.path.join(ROOT, "build", "credits.json"), "w"), indent=1)
    print("total", TOTAL, "sections", [(s["start"], s["dur"]) for s in SECTIONS], "end", END_START)

if __name__ == "__main__":
    main()
