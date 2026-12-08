#!/usr/bin/env python3
"""35 s cartoon teaser for the Indonesia & FDI presentation (1920x1080). Flat cartoon look:
thick ink outlines, bouncy motion, comic type. Facts only from the presentation script."""
import json, os, shutil

R = "/tmp/claude-0/s/317471920685/scratchpad"
C = f"{R}/cart"
P = f"{R}/hf/cart"
os.makedirs(f"{P}/assets/vendor", exist_ok=True)
shutil.copy(f"{R}/hf/node_modules/gsap/dist/gsap.min.js", f"{P}/assets/vendor/gsap.min.js")
for f in ("hyperframes.json", "package.json"):
    shutil.copy(f"{R}/hf/teaser/{f}", f"{P}/{f}")
MAP = json.load(open(f"{R}/hf/map.json"))["indo_panel"]
TOTAL = 35.0
VO = {"v1": 0.6, "v2": 6.0, "v3": 9.3, "v4": 12.55, "v5": 15.0, "v6": 20.6, "v7": 25.1, "v8": 28.4, "v9": 32.2}
json.dump(VO, open(f"{C}/vo_times.json", "w"))
INK = "#1B1B2F"; YEL = "#FFD23F"; TEAL = "#21C7D0"; RED = "#FF4D4D"; GRN = "#4FD1A5"; WHT = "#FFFFFF"; BLU = "#3A86FF"; PUR = "#5B2A86"; ORG = "#FF8C42"
OL = f'stroke="{INK}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"'

H = []; J = []
def tl(s): J.append(s)
def pop(sel, t, d=0.55, ease="back.out(2.2)", fr="scale:0"):
    tl(f'tl.fromTo("{sel}",{{{fr},transformOrigin:"50% 50%"}},{{scale:1,rotation:0,opacity:1,y:0,x:0,duration:{d},ease:"{ease}"}},{t:.3f});')
def slam(sel, t):
    tl(f'tl.fromTo("{sel}",{{scale:3,opacity:0,rotation:-8,transformOrigin:"50% 50%"}},{{scale:1,opacity:1,rotation:-4,duration:0.28,ease:"power4.in"}},{t:.3f});')
def shake(sel, t, amt=14):
    tl(f'tl.fromTo("{sel}",{{x:0,y:0}},{{keyframes:[{{x:{amt},y:-{amt // 2}}},{{x:-{amt},y:{amt // 2}}},{{x:{amt // 2},y:{amt // 3}}},{{x:0,y:0}}],duration:0.32,ease:"none"}},{t:.3f});')
def wobble(sel, t, d, amt=4):
    tl(f'tl.fromTo("{sel}",{{rotation:-{amt}}},{{rotation:{amt},duration:0.45,ease:"sine.inOut",yoyo:true,repeat:{max(1, int(d / 0.45))},transformOrigin:"50% 90%"}},{t:.3f});')
def scene(i, t0, t1, bg, inner):
    H.append(f'<div id="sc{i}" class="clip" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="{i + 1}" style="position:absolute;inset:0">'
             f'<div id="sw{i}" style="position:absolute;inset:0;overflow:hidden;background:{bg}">'
             f'<div style="position:absolute;inset:0;background-image:radial-gradient(rgba(27,27,47,.13) 3px, transparent 3.5px);background-size:34px 34px"></div>'
             f'<div id="rays{i}" style="position:absolute;left:50%;top:50%;width:3000px;height:3000px;margin:-1500px 0 0 -1500px;'
             f'background:repeating-conic-gradient(rgba(255,255,255,.10) 0 9deg, transparent 9deg 18deg)"></div>'
             f'{inner}</div></div>')
    if i > 0:
        tl(f'tl.fromTo("#sw{i}",{{clipPath:"circle(0% at 50% 50%)"}},{{clipPath:"circle(75% at 50% 50%)",duration:0.45,ease:"power3.in"}},{t0:.3f});')
    tl(f'tl.fromTo("#rays{i}",{{rotation:0}},{{rotation:40,duration:{t1 - t0:.2f},ease:"none"}},{t0:.3f});')

def comic(text, size, color=WHT, extra=""):
    return (f'font-weight:900;font-size:{size}px;line-height:1;letter-spacing:.01em;color:{color};text-transform:uppercase;'
            f'-webkit-text-stroke:{max(6, size // 11)}px {INK};paint-order:stroke fill;text-shadow:{max(6, size // 12)}px {max(6, size // 12)}px 0 {INK};{extra}')

# ---------- reusable cartoon pieces ----------
def rock(eyes=True, w=300):
    face = (f'<ellipse cx="120" cy="120" rx="20" ry="26" fill="{WHT}" {OL.replace("8", "6")}/><circle cx="126" cy="126" r="10" fill="{INK}"/>'
            f'<ellipse cx="185" cy="118" rx="20" ry="26" fill="{WHT}" {OL.replace("8", "6")}/><circle cx="191" cy="124" r="10" fill="{INK}"/>'
            f'<path d="M122 175 Q155 205 190 172" fill="none" {OL}/>') if eyes else ""
    return (f'<svg width="{w}" height="{w * 0.85:.0f}" viewBox="0 0 300 255">'
            f'<path d="M40 150 L70 60 L150 25 L240 55 L275 140 L230 225 L95 235 Z" fill="{GRN}" {OL}/>'
            f'<path d="M80 90 L120 70 M210 80 L245 120 M90 200 L130 215" stroke="#2E9C78" stroke-width="10" stroke-linecap="round"/>{face}</svg>')

def car(w=520, col=TEAL):
    return (f'<svg width="{w}" height="{w * 0.42:.0f}" viewBox="0 0 520 220">'
            f'<path d="M30 150 L40 105 Q60 95 120 90 L170 45 Q190 35 260 35 L330 38 Q360 40 390 85 L470 98 Q500 104 500 135 L500 155 Q500 165 488 165 L42 165 Q30 165 30 150 Z" fill="{col}" {OL}/>'
            f'<path d="M185 55 L255 52 L255 90 L150 92 Z M275 52 L325 54 Q345 58 365 90 L275 90 Z" fill="#BFF4F7" {OL}/>'
            f'<circle cx="130" cy="165" r="38" fill="{INK}"/><circle cx="130" cy="165" r="15" fill="#ddd"/>'
            f'<circle cx="400" cy="165" r="38" fill="{INK}"/><circle cx="400" cy="165" r="15" fill="#ddd"/>'
            f'<path d="M470 118 L495 122" stroke="{YEL}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M205 105 L235 105 L222 125 L240 125 L210 155 L218 132 L200 132 Z" fill="{YEL}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/></svg>')

def ship(w=760):
    piles = "".join(f'<path d="M{x} 120 Q{x + 45} {70 - (i % 2) * 14} {x + 90} 120 Z" fill="{GRN}" {OL}/>' for i, x in enumerate((150, 250, 350, 450)))
    return (f'<svg width="{w}" height="{w * 0.4:.0f}" viewBox="0 0 760 300">{piles}'
            f'<path d="M60 120 L700 120 L640 230 L120 230 Z" fill="{RED}" {OL}/>'
            f'<path d="M90 160 L670 160" stroke="{WHT}" stroke-width="10"/>'
            f'<rect x="560" y="40" width="90" height="80" fill="{WHT}" {OL}/><rect x="580" y="60" width="22" height="22" fill="{TEAL}" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="612" y="60" width="22" height="22" fill="{TEAL}" stroke="{INK}" stroke-width="5"/><rect x="595" y="5" width="26" height="40" fill="{INK}"/></svg>')

def factory(w=200, col=ORG):
    return (f'<svg width="{w}" height="{w}" viewBox="0 0 200 200">'
            f'<rect x="120" y="20" width="34" height="90" fill="{WHT}" {OL}/><path d="M120 40 L154 40" stroke="{RED}" stroke-width="10"/>'
            f'<path d="M20 190 L20 100 L70 70 L70 100 L120 70 L120 100 L180 70 L180 190 Z" fill="{col}" {OL}/>'
            f'<rect x="45" y="135" width="30" height="30" fill="{YEL}" stroke="{INK}" stroke-width="6"/><rect x="110" y="135" width="30" height="30" fill="{YEL}" stroke="{INK}" stroke-width="6"/></svg>')

# ---------- S0: 2020, the richest man asks for a rock ----------
s0 = (f'<div id="y20" style="position:absolute;left:120px;top:110px;{comic("", 200, YEL)}">2020</div>'
      f'<div id="tyc" style="position:absolute;left:130px;top:345px;width:860px;{comic("", 56, WHT)}">The richest man on Earth asks the world for&hellip;</div>'
      f'<div id="fig" style="position:absolute;left:1120px;top:300px">'
      f'<svg width="560" height="700" viewBox="0 0 560 700">'
      f'<path d="M150 700 L170 470 Q180 420 280 410 Q380 420 390 470 L410 700 Z" fill="#33415C" {OL}/>'
      f'<path d="M250 415 L280 470 L310 415 Z" fill="{WHT}" {OL}/><path d="M270 440 L280 520 L290 440 Z" fill="{RED}" stroke="{INK}" stroke-width="5"/>'
      f'<circle cx="280" cy="320" r="95" fill="#F2C29B" {OL}/>'
      f'<path d="M190 300 Q190 215 280 215 Q370 215 372 300 Q340 255 280 262 Q220 255 190 300 Z" fill="{INK}"/>'
      f'<circle cx="248" cy="320" r="11" fill="{INK}"/><circle cx="312" cy="320" r="11" fill="{INK}"/>'
      f'<ellipse id="mouth" cx="280" cy="365" rx="26" ry="18" fill="{INK}"/>'
      f'<path d="M420 700 L420 470" stroke="{INK}" stroke-width="12"/><rect x="396" y="430" width="48" height="70" rx="20" fill="#555" {OL}/></svg></div>'
      f'<div id="bub" style="position:absolute;left:1020px;top:90px;width:540px;padding:34px 40px;background:{WHT};border:8px solid {INK};border-radius:46px;{comic("", 50, INK, "-webkit-text-stroke:0;text-shadow:none;")}">'
      f'Please mine more nickel!<div style="position:absolute;right:250px;bottom:-62px;width:0;height:0;border-left:30px solid transparent;border-right:30px solid transparent;border-top:60px solid {INK}"></div></div>'
      f'<div id="rk0" style="position:absolute;left:140px;top:560px">{rock(w=340)}</div>'
      f'<div id="arock" style="position:absolute;left:520px;top:660px;{comic("", 128, GRN)}">a ROCK?!</div>')
scene(0, 0, 5.3, YEL.replace("FFD23F", "FFC93C"), s0)
pop("#y20", 0.3, 0.6, fr="scale:0,rotation:-25")
pop("#tyc", VO["v1"] + 0.45, 0.5, fr="scale:.6,opacity:0,y:30")
pop("#fig", 0.5, 0.7, ease="back.out(1.6)", fr="y:500,scale:1")
tl(f'tl.fromTo("#mouth",{{attr:{{ry:6}}}},{{attr:{{ry:20}},duration:0.12,yoyo:true,repeat:24,ease:"none"}},{VO["v1"] + 0.4:.3f});')
pop("#bub", VO["v1"] + 1.7, 0.5, fr="scale:0,rotation:8")
tl(f'tl.fromTo("#rk0",{{y:-900,rotation:-40}},{{y:0,rotation:0,duration:0.55,ease:"bounce.out"}},{VO["v1"] + 3.0:.3f});')
slam("#arock", VO["v1"] + 3.3)
shake("#sw0", VO["v1"] + 3.55)

# ---------- S1: no nickel, no EV ----------
s1 = (f'<div id="noev" style="position:absolute;left:0;right:0;top:120px;text-align:center;{comic("", 150, WHT)}">No nickel = No EV</div>'
      f'<div id="rk1" style="position:absolute;left:260px;top:390px">{rock(w=300)}</div>'
      f'<div id="bat" style="position:absolute;left:1180px;top:380px;width:420px;height:230px;border:10px solid {INK};border-radius:30px;background:{WHT};overflow:hidden">'
      f'<div id="batf" style="position:absolute;left:0;top:0;bottom:0;width:100%;background:{GRN};transform-origin:0 50%"></div>'
      f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;{comic("", 80, WHT)}">&#9889;</div></div>'
      f'<div style="position:absolute;left:1600px;top:450px;width:40px;height:90px;background:{INK};border-radius:0 12px 12px 0"></div>'
      f'<div id="car" style="position:absolute;left:-700px;top:720px">{car(600)}</div>'
      f'<div id="spd" style="position:absolute;left:0;top:790px;width:1920px;height:120px;background:repeating-linear-gradient(90deg,transparent 0 60px,rgba(27,27,47,.35) 60px 160px);opacity:0"></div>')
scene(1, 5.2, 9.1, "#7FD8BE", s1)
pop("#rk1", 5.5, 0.5, fr="y:-300,scale:.5")
pop("#bat", 5.7, 0.5)
slam("#noev", VO["v2"])
tl(f'tl.to("#rk1",{{keyframes:[{{x:350,y:-220,rotation:200,duration:0.35}},{{x:880,y:-10,rotation:360,scale:.4,duration:0.35}}],ease:"power1.inOut"}},{VO["v2"] + 0.4:.3f});')
tl(f'tl.fromTo("#batf",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"power2.out"}},{VO["v2"] + 1.1:.3f});')
tl(f'tl.fromTo("#car",{{x:0}},{{x:2700,duration:1.3,ease:"power2.in"}},{VO["v2"] + 1.6:.3f});')
tl(f'tl.fromTo("#spd",{{opacity:0}},{{opacity:1,duration:0.2,yoyo:true,repeat:1}},{VO["v2"] + 2.0:.3f});')

# ---------- S2: 54%, from one country: INDONESIA ----------
paths = "".join(f'<path d="{d}" fill="{GRN if k == "Indonesia" else "rgba(255,255,255,.35)"}" stroke="{INK}" stroke-width="{4 if k == "Indonesia" else 2}" stroke-linejoin="round"/>' for k, d in MAP["countries"].items())
s2 = (f'<div id="map" style="position:absolute;left:820px;top:280px;width:{MAP["W"]}px;height:{MAP["H"]}px"><svg width="{MAP["W"]}" height="{MAP["H"]}" viewBox="0 0 {MAP["W"]} {MAP["H"]}">{paths}</svg></div>'
      f'<div id="burst" style="position:absolute;left:110px;top:190px;width:600px;height:600px">'
      f'<svg width="600" height="600" viewBox="0 0 600 600"><polygon points="{" ".join(f"{300 + (290 if k % 2 == 0 else 210) * __import__("math").cos(k * 3.14159 / 12):.0f},{300 + (290 if k % 2 == 0 else 210) * __import__("math").sin(k * 3.14159 / 12):.0f}" for k in range(24))}" fill="{YEL}" {OL}/></svg>'
      f'<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center">'
      f'<div id="pct" style="{comic("", 190, WHT)}">0%</div><div style="margin-top:10px;{comic("", 40, INK, "-webkit-text-stroke:0;text-shadow:none;")}">of the world&rsquo;s nickel</div>'
      f'<div style="{comic("", 34, INK, "-webkit-text-stroke:0;text-shadow:none;font-weight:700;")}">in 2023</div></div></div>'
      f'<div id="one" style="position:absolute;left:880px;top:130px;{comic("", 64, WHT)}">from ONE country&hellip;</div>'
      f'<div id="indo" style="position:absolute;left:0;right:0;top:820px;text-align:center;{comic("", 170, RED)}">INDONESIA!</div>')
scene(2, 9.0, 14.7, BLU, s2)
pop("#map", 9.3, 0.7, ease="elastic.out(1,0.6)")
pop("#burst", VO["v3"] + 0.3, 0.6, fr="scale:0,rotation:-90")
tl(f'const o54={{v:0}}; tl.fromTo(o54,{{v:0}},{{v:54,duration:1.1,ease:"power2.out",onUpdate:()=>{{document.querySelector("#pct").textContent=Math.round(o54.v)+"%";}}}},{VO["v3"] + 0.45:.3f});')
tl(f'tl.fromTo("#burst",{{rotation:0}},{{rotation:12,duration:4,ease:"none"}},{VO["v3"] + 0.9:.3f});')
pop("#one", VO["v3"] + 1.8, 0.45, fr="scale:.4,opacity:0,y:40")
slam("#indo", VO["v4"])
shake("#sw2", VO["v4"] + 0.27, 18)
wobble("#map", VO["v4"] + 0.3, 1.6, 3)

# ---------- S3: 2020 export ban ----------
s3 = (f'<div id="sky" style="position:absolute;left:0;right:0;top:0;height:560px;background:#9ADCFF"></div>'
      f'<div style="position:absolute;left:0;right:0;top:560px;bottom:0;background:{BLU}"></div>'
      f'<div id="wv" style="position:absolute;left:-200px;top:520px;width:2400px;height:80px;background:radial-gradient(circle at 50px 80px, {BLU} 48px, transparent 50px);background-size:100px 80px"></div>'
      f'<div id="shp" style="position:absolute;left:-800px;top:330px">{ship(760)}</div>'
      f'<div id="tag3" style="position:absolute;left:110px;top:110px;{comic("", 64, WHT)}">2020: raw nickel ore exports&hellip;</div>'
      f'<div id="stamp" style="position:absolute;left:560px;top:620px;padding:20px 60px;border:16px solid {RED};border-radius:24px;background:rgba(255,255,255,.85);{comic("", 170, RED, "-webkit-text-stroke:0;text-shadow:none;")}">BANNED!</div>')
scene(3, 14.6, 20.1, "#9ADCFF", s3)
tl('tl.fromTo("#wv",{x:0},{x:-200,duration:5.4,ease:"none"},14.6);')
tl(f'tl.fromTo("#shp",{{x:0}},{{x:1300,duration:2.2,ease:"power1.out"}},{VO["v5"] - 0.2:.3f});')
wobble("#shp", VO["v5"], 4.6, 2)
pop("#tag3", VO["v5"] + 0.3, 0.5, fr="scale:.5,opacity:0,y:30")
slam("#stamp", VO["v5"] + 2.0)
shake("#sw3", VO["v5"] + 2.28, 20)
tl(f'tl.to("#shp",{{scaleX:-1,x:300,duration:1.4,ease:"power2.inOut"}},{VO["v5"] + 2.6:.3f});')

# ---------- S4: smelters 2 -> 43, FDI pours in ----------
facs = ""
pos = [(110 + c * 210, 640 + r * 0) for r in range(1) for c in range(8)] + [(215 + c * 210, 470) for c in range(7)]
for k, (x, y) in enumerate(pos):
    facs += f'<div id="f{k}" style="position:absolute;left:{x}px;top:{y}px">{factory(200, [ORG, TEAL, RED, YEL][k % 4])}</div>'
coins = "".join(f'<div id="cn{k}" style="position:absolute;left:{120 + k * 150}px;top:-160px;width:90px;height:90px;border-radius:50%;background:{YEL};border:7px solid {INK};'
                f'display:flex;align-items:center;justify-content:center;{comic("", 54, INK, "-webkit-text-stroke:0;text-shadow:none;")}">$</div>' for k in range(12))
s4 = (f'<div style="position:absolute;left:0;right:0;top:820px;bottom:0;background:#6BBF59;border-top:8px solid {INK}"></div>{facs}{coins}'
      f'<div id="smt" style="position:absolute;left:0;right:0;top:110px;text-align:center"><span style="{comic("", 70, WHT)}">Smelters</span>'
      f'<span id="smn" style="margin-left:40px;{comic("", 190, YEL)}">2</span></div>'
      f'<div id="fdi" style="position:absolute;right:90px;top:330px;padding:14px 30px;background:{RED};border:7px solid {INK};border-radius:18px;transform:rotate(4deg);{comic("", 50, WHT, "text-shadow:none;-webkit-text-stroke:0;")}">FOREIGN INVESTMENT POURS IN</div>')
scene(4, 20.0, 24.7, "#FFE8A3", s4)
pop("#smt", 20.15, 0.5)
pop("#f0", 20.3, 0.4, fr="scale:0,y:80"); pop("#f1", 20.45, 0.4, fr="scale:0,y:80")
for k in range(2, len(pos)):
    pop(f"#f{k}", VO["v6"] + 1.0 + (k - 2) * 0.07, 0.35, fr="scale:0,y:80")
tl(f'const o43={{v:2}}; tl.fromTo(o43,{{v:2}},{{v:43,duration:1.1,ease:"power2.out",onUpdate:()=>{{document.querySelector("#smn").textContent=Math.round(o43.v);}}}},{VO["v6"] + 1.0:.3f});')
for k in range(12):
    tl(f'tl.fromTo("#cn{k}",{{y:0,rotation:0}},{{y:{1150 + (k % 3) * 60},rotation:{360 * (1 if k % 2 else -1)},duration:{1.3 + (k % 4) * 0.2:.2f},ease:"power1.in"}},{22.3 + (k % 6) * 0.18:.3f});')
pop("#fdi", 22.4, 0.5, fr="scale:0,rotation:-20")

# ---------- S5: was it worth the cost? ----------
s5 = (f'<div id="q5" style="position:absolute;left:0;right:0;top:120px;text-align:center;{comic("", 120, YEL)}">Was it worth<br>the cost?</div>'
      f'<div id="scale" style="position:absolute;left:560px;top:470px"><svg width="800" height="470" viewBox="0 0 800 470">'
      f'<path d="M400 120 L400 430 M300 440 L500 440" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
      f'<g id="beam"><path d="M100 120 L700 120" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
      f'<path d="M100 120 L40 260 M100 120 L160 260 M700 120 L640 260 M700 120 L760 260" stroke="{INK}" stroke-width="6"/>'
      f'<path d="M20 260 Q100 320 180 260 Z" fill="{GRN}" {OL}/><path d="M620 260 Q700 320 780 260 Z" fill="{RED}" {OL}/>'
      f'<text x="100" y="240" text-anchor="middle" font-family="Inter" font-weight="900" font-size="40" fill="{WHT}" stroke="{INK}" stroke-width="8" paint-order="stroke">GAINS</text>'
      f'<text x="700" y="240" text-anchor="middle" font-family="Inter" font-weight="900" font-size="40" fill="{WHT}" stroke="{INK}" stroke-width="8" paint-order="stroke">COSTS</text></g>'
      f'<circle cx="400" cy="120" r="26" fill="{YEL}" {OL}/></svg></div>'
      f'<div id="qm" style="position:absolute;left:1480px;top:500px;{comic("", 260, WHT)}">?</div>'
      f'<div id="qm2" style="position:absolute;left:260px;top:560px;{comic("", 200, WHT)}">?</div>')
scene(5, 24.6, 28.1, PUR, s5)
slam("#q5", VO["v7"] - 0.1)
pop("#scale", 24.8, 0.5, fr="scale:0,y:100")
tl('tl.fromTo("#beam",{rotation:-12,svgOrigin:"400 120"},{rotation:12,svgOrigin:"400 120",duration:0.6,ease:"sine.inOut",yoyo:true,repeat:5},25.0);')
pop("#qm", VO["v7"] + 0.5, 0.5, fr="scale:0,rotation:40"); pop("#qm2", VO["v7"] + 0.8, 0.5, fr="scale:0,rotation:-40")
wobble("#qm", VO["v7"] + 1.0, 1.8, 10); wobble("#qm2", VO["v7"] + 1.3, 1.5, 10)

# ---------- S6: four speakers, one motion ----------
people = [("AIMAN SHAFIQ", "Prime Minister", TEAL), ("FARIS", "Deputy Prime Minister", ORG), ("AININ SOFIYA", "Minister", GRN), ("NUR ISKANDAR", "Government Whip", RED)]
cards = ""
for k, (nm, role, col) in enumerate(people):
    cards += (f'<div id="pc{k}" style="position:absolute;left:{95 + k * 440}px;top:330px;width:400px;height:430px;background:{WHT};border:8px solid {INK};border-radius:30px;box-shadow:12px 12px 0 {INK}">'
              f'<div style="position:absolute;left:0;right:0;top:0;height:170px;background:{col};border-radius:22px 22px 0 0;border-bottom:8px solid {INK};display:flex;align-items:center;justify-content:center">'
              f'<div style="{comic("", 120, WHT)}">0{k + 1}</div></div>'
              f'<div style="position:absolute;left:24px;right:24px;top:205px;text-align:center;font-weight:900;font-size:44px;line-height:1.05;color:{INK}">{nm}</div>'
              f'<div style="position:absolute;left:24px;right:24px;top:325px;text-align:center;font-weight:700;font-size:28px;line-height:1.2;color:#555">{role}</div></div>')
s6 = (f'<div id="h6" style="position:absolute;left:0;right:0;top:110px;text-align:center;{comic("", 110, YEL)}">4 speakers. 1 motion.</div>{cards}'
      f'<div id="mot" style="position:absolute;left:150px;right:150px;top:830px;text-align:center;padding:18px 30px;background:{INK};border-radius:20px;font-weight:800;font-size:34px;color:{WHT}">'
      f'&ldquo;This House believes that Indonesia&rsquo;s nickel export ban was worth the cost.&rdquo;</div>')
scene(6, 28.0, 31.9, TEAL, s6)
slam("#h6", VO["v8"] - 0.1)
for k in range(4):
    pop(f"#pc{k}", 28.6 + k * 0.22, 0.5, fr="scale:0,rotation:-12,y:200")
pop("#mot", 30.2, 0.45, fr="scale:.6,opacity:0,y:40")

# ---------- S7: watch the full presentation ----------
s7 = (f'<div id="play" style="position:absolute;left:810px;top:150px;width:300px;height:300px;border-radius:50%;background:{RED};border:12px solid {INK};box-shadow:14px 14px 0 {INK}">'
      f'<svg width="300" height="300" viewBox="0 0 300 300" style="position:absolute;left:-12px;top:-12px"><path d="M115 85 L225 150 L115 215 Z" fill="{WHT}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/></svg></div>'
      f'<div id="w1" style="position:absolute;left:0;right:0;top:530px;text-align:center;white-space:nowrap;{comic("", 96, WHT)}">Watch the full presentation</div>'
      f'<div id="w2" style="position:absolute;left:0;right:0;top:720px;text-align:center"><span style="display:inline-block;padding:16px 40px;background:{INK};border-radius:20px;font-weight:900;font-size:50px;letter-spacing:.04em;color:{YEL}">INDONESIA &amp; FOREIGN DIRECT INVESTMENT</span></div>')
scene(7, 31.8, TOTAL, YEL, s7)
pop("#play", 31.95, 0.6, ease="elastic.out(1,0.5)")
tl('tl.fromTo("#play",{scale:1},{scale:1.08,duration:0.35,yoyo:true,repeat:5,ease:"sine.inOut"},32.6);')
slam("#w1", VO["v9"])
pop("#w2", VO["v9"] + 0.6, 0.5, fr="scale:.4,opacity:0,y:40")

# fade to black
H.append(f'<div class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="20" style="position:absolute;inset:0;pointer-events:none"><div id="blk" style="position:absolute;inset:0;background:#000;opacity:0"></div></div>')
tl(f'tl.fromTo("#blk",{{opacity:0}},{{opacity:1,duration:0.5,ease:"power1.in",immediateRender:false}},{TOTAL - 0.5:.3f});')

# captions
CAP = [("v1", "2020. The richest man on Earth asks the world for... a rock."), ("v2", "No nickel? No EV."),
       ("v3", "And more than half the world's nickel comes from one country."), ("v4", "Indonesia!"),
       ("v5", "So Indonesia did something bold. It banned raw nickel exports."), ("v6", "Smelters went from 2... to 43!"),
       ("v7", "But was it worth the cost?"), ("v8", "Four speakers. One motion."), ("v9", "Watch the full presentation!")]
DUR = {"v1": 3.95, "v2": 1.32, "v3": 2.88, "v4": 0.85, "v5": 3.82, "v6": 2.26, "v7": 1.26, "v8": 1.54, "v9": 1.47}
for k, txt in CAP:
    a = VO[k]; b = a + DUR[k] + 0.15
    H.append(f'<div class="clip" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="19" style="position:absolute;left:0;right:0;bottom:40px;text-align:center">'
             f'<span style="display:inline-block;padding:8px 22px;background:rgba(27,27,47,.82);border-radius:14px;font-weight:700;font-size:34px;color:{WHT}">{txt}</span></div>')

doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="assets/vendor/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ margin:0; width:1920px; height:1080px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1920px; height:1080px; overflow:hidden; font-family:Inter, sans-serif; }}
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
print("ok")
