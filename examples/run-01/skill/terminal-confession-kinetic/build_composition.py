"""Builds a HyperFrames composition in the terminal-confession-kinetic style from <motion>/analysis/style_spec.json.

Edit the copy inside the `scenes` list for a new script; timing, palette, resolution and SFX cues come from here and the spec.
Needs the 5 SFX resolved into <motion>/composition/.media/audio/sfx (see the skill's SKILL.md)."""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Usage: python build_composition.py [path/to/motion]  (default: ./motion next to this script)
M = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "motion")
C = os.path.join(M, "composition")
spec = json.load(open(os.path.join(M, "analysis", "style_spec.json"), encoding="utf-8"))
P = spec["color_palette"]
BG, TX, AC, MU = P["background"], P["primary_text"], P["accent"], P["muted"]
W, H = (int(v) for v in spec["resolution"].split("x"))
DUR = spec["duration_sec"]

os.makedirs(os.path.join(C, "compositions"), exist_ok=True)
os.makedirs(os.path.join(C, "assets", "sfx"), exist_ok=True)
for f in os.listdir(os.path.join(C, ".media", "audio", "sfx")):
    shutil.copy(os.path.join(C, ".media", "audio", "sfx", f), os.path.join(C, "assets", "sfx", f))

BASE_CSS = f"""
    #root {{ position: absolute; inset: 0; background: {BG}; overflow: hidden; }}
    .stmt {{ position: absolute; left: 72px; right: 72px; text-align: center; font-family: "League Gothic"; text-transform: uppercase; line-height: 0.86; letter-spacing: 0.005em; color: {TX}; }}
    .stmt .ac {{ color: {AC}; }}
    .serif {{ position: absolute; left: 72px; right: 72px; text-align: center; font-family: "Playfair Display"; font-style: italic; color: {TX}; }}
    .mono {{ position: absolute; left: 72px; right: 72px; text-align: center; font-family: "JetBrains Mono"; color: {TX}; font-size: 34px; }}
    .typed {{ display: inline-block; overflow: hidden; white-space: nowrap; vertical-align: bottom; }}
    .cur {{ display: inline-block; width: 0.6em; height: 1.05em; background: {AC}; vertical-align: -0.15em; margin-left: 0.08em; }}
    .chap {{ position: absolute; right: 72px; bottom: 74px; font-family: "JetBrains Mono"; font-size: 20px; letter-spacing: 0.14em; color: {MU}; text-transform: uppercase; }}
    .g {{ mix-blend-mode: screen; opacity: 0; }}
"""

def scene(sid, chapter, body, script, extra_css=""):
    return f"""<template>
  <style>{BASE_CSS}{extra_css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{body}
    <div id="{sid}-chap" class="chap">{chapter}</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{script}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""

def typing(sel, n, start, end):
    return (f'    tl.fromTo("{sel} .typed", {{ width: "0ch" }}, {{ width: "{n}ch", duration: {end - start:.2f}, ease: "steps({n})" }}, {start});\n')

def blink(sel, start, count, period=0.26):
    out = ""
    for i in range(count):
        t = start + i * period * 2
        out += f'    tl.set("{sel} .cur", {{ opacity: 0 }}, {t + period:.2f}); tl.set("{sel} .cur", {{ opacity: 1 }}, {t + 2 * period:.2f});\n'
    return out

def slam(sel, t, d=0.18):
    return f'    tl.fromTo("{sel}", {{ scale: 1.12, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: {d}, ease: "expo.out" }}, {t});\n'

def glitch(sid, sel, t):
    return (f'    tl.set("#{sid}-gr", {{ opacity: 0.85, x: -16 }}, {t}); tl.set("#{sid}-gc", {{ opacity: 0.85, x: 16 }}, {t});\n'
            f'    tl.set("{sel}", {{ x: 10, skewX: -6 }}, {t + 0.04}); tl.set("{sel}", {{ x: -8, skewX: 4 }}, {t + 0.08});\n'
            f'    tl.set("#{sid}-gr", {{ x: 22 }}, {t + 0.06}); tl.set("#{sid}-gc", {{ x: -22 }}, {t + 0.06});\n')

def stmt(eid, l1, l2, size, top, extra=""):
    return f'    <div id="{eid}" class="stmt" style="top:{top}px;font-size:{size}px" {extra}>{l1}<br><span class="ac">{l2}</span></div>'

scenes = []

# s1 — hook: typed machine line
scenes.append(("s1", 0.0, 1.1, scene("s1", "01/08 hook",
    '    <div id="s1-t" class="mono" style="top:900px"><span class="typed">three reels.</span><span class="cur"></span></div>',
    typing("#s1-t", 12, 0.10, 0.95) + blink("#s1-t", 0.95, 1, 0.07))))

# s2 — slam + glitch exit
s2body = (stmt("s2-s", "I read", "their DNA.", 250, 640) + "\n"
          + f'    <div id="s2-gr" class="stmt g" data-layout-allow-overlap style="top:640px;font-size:250px;color:#ff2a2a">I read<br>their DNA.</div>\n'
          + f'    <div id="s2-gc" class="stmt g" data-layout-allow-overlap style="top:640px;font-size:250px;color:#00e5ff">I read<br>their DNA.</div>\n'
          + '    <div id="s2-m" class="mono" style="top:1180px;font-size:30px;color:' + MU + '">grammar, not content.</div>\n'
          + '    <div id="s2-top" class="mono" style="top:470px;font-size:30px;color:' + MU + '">three reels.</div>\n'
          + f'    <div id="s2-x" style="position:absolute;inset:0;background:{TX};opacity:0"></div>')
scenes.append(("s2", 1.1, 1.5, scene("s2", "02/08 decode", s2body,
    '    tl.set("#s2-x", { opacity: 1 }, 0); tl.set("#s2-x", { opacity: 0 }, 0.07);\n' + slam("#s2-s", 0.07) + '    tl.fromTo("#s2-m", { opacity: 0 }, { opacity: 1, duration: 0.2 }, 0.35);\n' + glitch("s2", "#s2-s", 1.36))))

# s3 — human counterpoint (serif)
s3body = ('    <div id="s3-a" class="serif" style="top:780px;font-size:104px">not their words.</div>\n'
          '    <div id="s3-b" class="serif" style="top:920px;font-size:104px;color:' + MU + '">not their faces.</div>\n'
          '    <div id="s3-c" class="mono" style="top:1110px;font-size:32px">just the rhythm.</div>')
scenes.append(("s3", 2.6, 2.0, scene("s3", "03/08 intent", s3body,
    '    tl.fromTo("#s3-a", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 0.1);\n'
    '    tl.fromTo("#s3-b", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 0.7);\n'
    '    tl.fromTo("#s3-c", { opacity: 0 }, { opacity: 1, duration: 0.2 }, 1.3);\n')))

# s4 — measured line + slam
s4body = ('    <div id="s4-t" class="mono" style="top:600px"><span class="typed">cut_density = 0.60/s</span><span class="cur"></span></div>\n'
          + f'    <div id="s4-p" style="position:absolute;inset:0;background:{TX};opacity:0"></div>\n'
          + stmt("s4-s", "the", "grammar.", 270, 760))
scenes.append(("s4", 4.6, 2.0, scene("s4", "04/08 measure", s4body,
    typing("#s4-t", 20, 0.05, 0.90) + f'    tl.set("#s4-p", {{ opacity: 1 }}, 1.0); tl.set("#s4-t", {{ opacity: 0 }}, 1.0); tl.set("#s4-s", {{ color: "{BG}" }}, 1.0); tl.set("#s4-chap", {{ color: "{BG}" }}, 1.0);\n' + slam("#s4-s", 1.0), extra_css="\n    #s4-s { z-index: 2; } #s4-chap { z-index: 2; }")))

# s5 — full-bleed accent flash
s5body = (f'    <div id="s5-f" style="position:absolute;inset:0;background:{AC}"></div>\n'
          f'    <div id="s5-s" class="stmt" style="top:760px;font-size:230px;color:{BG}">one<br>contract.</div>\n'
          f'    <div id="s5-m" class="mono" style="top:1200px;font-size:32px;color:{BG}">style_spec.json</div>')
scenes.append(("s5", 6.6, 0.5, scene("s5", "05/08 contract", s5body,
    slam("#s5-s", 0.0, 0.12), extra_css=f"\n    #s5-chap {{ color: {BG}; }}")))

# s6 — serif lead-in + slam + glitch exit
s6body = ('    <div id="s6-a" class="serif" style="top:560px;font-size:96px">then I wrote</div>\n'
          + stmt("s6-s", "a new", "reel.", 300, 720) + "\n"
          + '    <div id="s6-gr" class="stmt g" data-layout-allow-overlap style="top:720px;font-size:300px;color:#ff2a2a">a new<br>reel.</div>\n'
          + '    <div id="s6-gc" class="stmt g" data-layout-allow-overlap style="top:720px;font-size:300px;color:#00e5ff">a new<br>reel.</div>\n'
          + '    <div id="s6-m" class="mono" style="top:1300px;font-size:30px;color:' + MU + '">1080x1920 · 30 fps · 15 s</div>\n'
          + f'    <div id="s6-x" style="position:absolute;inset:0;background:{AC};opacity:0"></div>')
scenes.append(("s6", 7.1, 2.7, scene("s6", "06/08 render", s6body,
    '    tl.fromTo("#s6-a", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 0.1);\n'
    + '    tl.set("#s6-x", { opacity: 1 }, 0.7); tl.set("#s6-x", { opacity: 0 }, 0.77);\n' + slam("#s6-s", 0.77) + '    tl.fromTo("#s6-m", { opacity: 0 }, { opacity: 1, duration: 0.2 }, 1.4);\n' + glitch("s6", "#s6-s", 2.56))))

# s7 — install line typed
s7body = ('    <div id="s7-l" class="mono" style="top:760px;font-size:26px;letter-spacing:0.14em;color:' + MU + '">INSTALL IN ANY AGENT</div>\n'
          '    <div id="s7-t" class="mono" style="top:880px;font-size:36px"><span class="typed">$ npx skills add ARG-NILLS/reeldna</span><span class="cur"></span></div>\n'
          '    <div id="s7-a" class="serif" style="top:1010px;font-size:56px;color:' + MU + '">codex · cursor · gemini · claude</div>')
scenes.append(("s7", 9.8, 2.4, scene("s7", "07/08 install", s7body,
    '    tl.fromTo("#s7-l", { opacity: 0 }, { opacity: 1, duration: 0.2 }, 0.05);\n'
    + typing("#s7-t", 34, 0.2, 1.6) + blink("#s7-t", 1.6, 1, 0.12)
    + '    tl.fromTo("#s7-a", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }, 1.8);\n')))

# s8 — lockup
s8body = (stmt("s8-s", "reel", "DNA.", 360, 600) + "\n"
          '    <div id="s8-a" class="serif" style="top:1250px;font-size:84px">any style. any agent.</div>\n'
          '    <div id="s8-m" class="mono" style="top:1400px;font-size:28px;color:' + MU + '">github.com/ARG-NILLS/reeldna</div>\n'
          + f'    <div id="s8-x" style="position:absolute;inset:0;background:{AC};opacity:0"></div>')
scenes.append(("s8", 12.2, 2.8, scene("s8", "08/08 reeldna", s8body,
    '    tl.set("#s8-x", { opacity: 1 }, 0); tl.set("#s8-x", { opacity: 0 }, 0.1);\n' + slam("#s8-s", 0.1, 0.22)
    + '    tl.fromTo("#s8-a", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, 0.6);\n'
    + '    tl.fromTo("#s8-m", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 1.0);\n')))

for sid, _, _, html in scenes:
    open(os.path.join(C, "compositions", f"{sid}.html"), "w", encoding="utf-8", newline="\n").write(html)

# HUD overlay (whole film)
hud = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .hl {{ position: absolute; font-family: "JetBrains Mono"; font-size: 20px; letter-spacing: 0.14em; text-transform: uppercase; color: {MU}; }}
    #hud-dot {{ display: inline-block; width: 12px; height: 12px; border-radius: 6px; background: {AC}; margin-left: 10px; vertical-align: 1px; }}
    #hud-line {{ position: absolute; left: 72px; right: 72px; top: 118px; height: 2px; background: {MU}; opacity: 0.35; }}
    #hud-fill {{ position: absolute; left: 72px; width: 936px; top: 118px; height: 2px; background: {AC}; transform-origin: 0 50%; }}
  </style>
  <div id="root" data-composition-id="hud" data-width="{W}" data-height="{H}">
    <div id="hud-l" class="hl" style="left:72px;top:76px">reeldna · run 01</div>
    <div id="hud-r" class="hl" style="right:72px;top:76px">live<span id="hud-dot"></span></div>
    <div id="hud-line"></div>
    <div id="hud-fill"></div>
    <div id="hud-tc" class="hl" style="left:72px;bottom:74px">00:00:00</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#hud-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {DUR}, ease: "none" }}, 0);
    const clock = {{ f: 0 }};
    tl.to(clock, {{ f: {int(DUR * 30)}, duration: {DUR}, ease: "none", onUpdate: () => {{
      const f = Math.round(clock.f), s = Math.floor(f / 30), ff = f % 30;
      document.querySelector("#hud-tc").textContent = "00:" + String(s).padStart(2, "0") + ":" + String(ff).padStart(2, "0");
    }} }}, 0);
    for (let i = 0; i < 14; i++) {{ tl.set("#hud-dot", {{ opacity: 0.25 }}, i + 0.5); tl.set("#hud-dot", {{ opacity: 1 }}, i + 1); }}
    window.__timelines["hud"] = tl;
  </script>
</template>
"""
open(os.path.join(C, "compositions", "hud.html"), "w", encoding="utf-8", newline="\n").write(hud)

hosts = "\n".join(
    f'      <div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
    f'data-start="{start}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" style="z-index:1"></div>'
    for sid, start, dur, _ in scenes)

sfx = [  # id, file, start, volume
    ("a-type1", "sfx_001", 0.10, 0.55), ("a-hit1", "sfx_002", 1.10, 0.75), ("a-glitch1", "sfx_003", 2.46, 0.45),
    ("a-type2", "sfx_001", 4.65, 0.45), ("a-hit2", "sfx_002", 5.60, 0.70), ("a-whoosh", "sfx_005", 6.55, 0.60),
    ("a-hit3", "sfx_002", 7.80, 0.70), ("a-glitch2", "sfx_003", 9.66, 0.40), ("a-type3", "sfx_001", 10.0, 0.45),
    ("a-riser", "sfx_004", 2.27, 0.28), ("a-hit4", "sfx_002", 12.30, 0.85),
]
audio = "\n".join(
    f'      <audio id="{i}" class="clip" src="assets/sfx/{f}.mp3" data-start="{s}" data-track-index="{n + 3}" data-volume="{v}"></audio>'
    for n, (i, f, s, v) in enumerate(sfx))

index = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>ReelDNA run 01 — terminal-confession-kinetic</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {BG}; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
{hosts}
      <div id="hud" class="clip" data-composition-id="hud" data-composition-src="compositions/hud.html" data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="graphics" style="z-index:2"></div>
{audio}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(os.path.join(C, "index.html"), "w", encoding="utf-8", newline="\n").write(index)
print("wrote", len(scenes), "scenes + hud")
