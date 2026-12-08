#!/usr/bin/env python3
"""'THE GLOBAL VIEW' interlude: serious 1080p montage of the supplied nickel news clip,
inserted after section 03 (Ainin Sofiya). Navy/teal look of the film, chapter labels,
phrase subtitles, slow push, vignette, fade to the section 04 card navy."""
import json, html
R = "/tmp/claude-0/s/317471920685/scratchpad"
W, H, FPS = 1920, 1080, 30
NAVY = "rgb(2,10,24)"; TEAL = "#21C7D0"; INK = "#F3F6FA"; MUTED = "#9AA8BF"
E = html.escape
INTRO, FOOT, OUT = 3.0, 59.0, 0.7
TOTAL = INTRO + FOOT + OUT
LINES = [(0.00,2.35,"Indonesia is the world's largest nickel producer,"),(2.40,4.05,"and it's just going to extend that lead."),
 (4.18,5.55,"At the end of the decade, the share of nickel"),(5.58,7.40,"coming from Indonesia for EV batteries"),
 (7.42,9.00,"will be as high as 75%."),(15.18,17.50,"Nickel mining in Indonesia is concentrated"),
 (17.54,20.30,"on the resource-rich island of Sulawesi."),(20.90,22.85,"Indonesia's government sees nickel"),
 (22.88,25.15,"as a way for it to move up the value chain."),(25.20,27.70,"“We need the nickel supply for both national security"),
 (27.74,30.62,"and economic security purposes.”"),(31.14,32.80,"China controls most of Indonesia's"),
 (32.84,34.60,"nickel mines and processing plants."),(35.68,37.90,"China has poured over 65 billion dollars"),
 (37.92,39.80,"into Indonesia's nickel industry."),(40.40,42.70,"Musk has previously stated that nickel is his biggest concern"),
 (42.76,45.90,"when it comes to scaling up lithium-ion battery production."),(46.40,48.60,"“Companies out there, please mine more nickel."),
 (49.20,53.00,"Tesla will give you a giant contract for a long period of time"),(53.04,56.50,"if you mine nickel efficiently"),
 (56.58,59.00,"and in an environmentally sensitive way.”")]
CHAP = [(0.2,"THE LEAD"),(15.0,"THE ISLAND"),(20.7,"THE AMBITION"),(31.0,"THE INVESTOR"),(40.2,"THE BUYER")]
hp, js = [], []
def a(s): js.append(s)
def q(t): return round(round(t * FPS) / FPS, 4)

# footage
hp.append(f'<div id="vw" style="position:absolute;inset:0;overflow:hidden;background:#000"><div id="mv" style="position:absolute;inset:0;transform-origin:50% 45%">'
          f'<video id="fg" class="clip" data-start="{INTRO}" data-duration="{FOOT}" data-media-start="0" data-track-index="1" muted playsinline src="assets/video/fg.mp4" '
          f'style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;object-fit:fill"></video></div></div>')
a(f'tl.fromTo("#mv",{{scale:1.0}},{{scale:1.07,duration:{FOOT},ease:"none"}},{INTRO});')
hp.append('<div id="vig" style="position:absolute;inset:0;background:radial-gradient(110% 85% at 50% 45%,rgba(0,0,0,0) 50%,rgba(2,10,24,.75) 100%)"></div>')
hp.append(f'<div id="bsh" style="position:absolute;left:0;top:760px;width:{W}px;height:320px;background:linear-gradient(180deg,rgba(2,10,24,0),rgba(2,10,24,.85))"></div>')
# persistent tag + credit
hp.append(f'<div id="tagw" class="clip" data-start="{INTRO}" data-duration="5.0" data-track-index="2" style="position:absolute;left:80px;top:64px;display:flex;align-items:center;gap:16px">'
          f'<span style="width:6px;height:34px;background:{TEAL};display:inline-block"></span><span class="tag">INTERLUDE · THE GLOBAL VIEW</span></div>')
hp.append(f'<div id="cred" class="clip" data-start="{INTRO}" data-duration="{FOOT}" data-track-index="3" style="position:absolute;right:80px;bottom:36px;font-size:19px;font-weight:500;color:rgba(243,246,250,.55);letter-spacing:.04em">'
          f'Footage: Business Insider · CNBC (via TikTok @substox)</div>')
a(f'tl.fromTo("#tagw",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.6,ease:"power2.out"}},{INTRO + 0.4});')
# chapters
for i, (t, txt) in enumerate(CHAP):
    t0 = q(INTRO + t); nxt = INTRO + (CHAP[i + 1][0] if i + 1 < len(CHAP) else FOOT)
    d = q(min(2.8, nxt - t - 0.1)); c = f"ch{i}"
    hp.append(f'<div id="{c}" class="clip chap" data-start="{t0}" data-duration="{d}" data-track-index="4">'
              f'<div id="{c}l" class="chl"></div><div class="mask"><div id="{c}t" class="cht">{E(txt)}</div></div></div>')
    a(f'tl.fromTo("#{c}l",{{scaleX:0}},{{scaleX:1,duration:0.5,ease:"power3.out"}},{t0});')
    a(f'tl.fromTo("#{c}t",{{yPercent:110}},{{yPercent:0,duration:0.55,ease:"power3.out"}},{t0 + 0.1:.3f});')
    a(f'tl.to("#{c}",{{opacity:0,duration:0.35}},{t0 + d - 0.35:.3f});')
# subtitles
for i, (s, e, txt) in enumerate(LINES):
    cs, ce = q(INTRO + s), q(INTRO + min(e + 0.15, LINES[i + 1][0] - 0.03 if i + 1 < len(LINES) else e + 0.15))
    hp.append(f'<div id="sb{i}" class="clip sub" data-start="{cs}" data-duration="{q(ce - cs)}" data-track-index="5"><span>{E(txt)}</span></div>')
# intro card
hp.append(f'<div id="intro" class="clip" data-start="0" data-duration="{INTRO + 0.5}" data-track-index="6" style="position:absolute;inset:0;background:{NAVY}">'
          f'<div style="position:absolute;left:0;top:380px;width:{W}px;text-align:center">'
          f'<div id="i1" class="tag" style="font-size:30px">INTERLUDE · THE GLOBAL VIEW</div>'
          f'<div class="mask" style="margin-top:28px"><div id="i2" class="big">THE WORLD WANTS</div></div>'
          f'<div class="mask"><div id="i3" class="big" style="color:{TEAL}">INDONESIA\'S NICKEL</div></div>'
          f'<div id="i4" style="width:360px;height:4px;background:{TEAL};margin:40px auto 0"></div>'
          f'<div id="i5" style="font-size:30px;font-weight:500;color:{MUTED};margin-top:28px">What the global headlines say</div></div></div>')
a(f'tl.fromTo("#i1",{{opacity:0,y:-14}},{{opacity:1,y:0,duration:0.5}},0.15);')
a(f'tl.fromTo("#i2",{{yPercent:110}},{{yPercent:0,duration:0.6,ease:"power3.out"}},0.35);')
a(f'tl.fromTo("#i3",{{yPercent:110}},{{yPercent:0,duration:0.6,ease:"power3.out"}},0.6);')
a(f'tl.fromTo("#i4",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"power3.out"}},0.9);')
a(f'tl.fromTo("#i5",{{opacity:0}},{{opacity:1,duration:0.5}},1.2);')
a(f'tl.to("#intro",{{opacity:0,duration:0.5,ease:"power1.in"}},{INTRO});')
# outro fade to card navy
hp.append(f'<div id="outro" class="clip" data-start="{INTRO + FOOT - 0.6}" data-duration="{OUT + 0.6}" data-track-index="7" style="position:absolute;inset:0;background:{NAVY}"></div>')
a(f'tl.fromTo("#outro",{{opacity:0}},{{opacity:1,duration:0.75,ease:"power1.inOut"}},{INTRO + FOOT - 0.6:.3f});')

CSS = f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ margin:0; width:{W}px; height:{H}px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:{W}px; height:{H}px; overflow:hidden; font-family:Inter, sans-serif; color:{INK}; }}
.tag {{ font-weight:800; font-size:24px; letter-spacing:.2em; color:{INK}; text-shadow:0 2px 10px rgba(0,0,0,.6); }}
.big {{ font-weight:900; font-size:112px; line-height:1.04; letter-spacing:-.01em; color:{INK}; }}
.mask {{ overflow:hidden; }}
.chap {{ position:absolute; left:80px; top:800px; padding:14px 26px 16px 22px; background:rgba(2,10,24,.72); }}
.chl {{ width:120px; height:4px; background:{TEAL}; transform-origin:0 50%; }}
.cht {{ margin-top:10px; font-weight:900; font-size:48px; letter-spacing:.04em; color:{INK}; text-shadow:0 4px 24px rgba(0,0,0,.6); }}
.sub {{ position:absolute; left:160px; width:1600px; bottom:92px; text-align:center; }}
.sub span {{ display:inline-block; padding:8px 20px; background:rgba(2,10,24,.72); font-weight:600; font-size:40px; line-height:1.25; color:{INK}; }}
"""
doc = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<script src="assets/vendor/gsap.min.js"></script><style>{CSS}</style></head>
<body><div id="root" data-composition-id="mont" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{chr(10).join(hp)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["mont"] = tl;
</script></body></html>"""
open(f"{R}/hf/mont/index.html", "w").write(doc)
json.dump(dict(intro=INTRO, foot=FOOT, total=TOTAL, chapters=CHAP), open(f"{R}/mont/timing.json", "w"))
print("total", TOTAL)
