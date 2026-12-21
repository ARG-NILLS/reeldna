"""ReelDNA run-02: 'engraving' reel in light mode, built from repo brand assets + CC0 Met engravings.

Grammar borrowed from the reference (structure only): white ground, B&W engravings with a painted accent,
a dot/ring through-line, morphing words, grids, measurement marks, a drawn line over an image sequence,
a black flash, then the mark and the lockup. Design, words, images, palette and type are ReelDNA's own.
"""
import os, re, math, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skills/reeldna/scripts"))
from timeline import build, check, frame
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
C = os.path.join(HERE, "motion", "composition" if LANG == "en" else "composition_" + LANG)
TXT = {"en": {"q_old": "copy?", "q_new": "decode.", "q_size": 230, "s_old": "style", "a1": "Any", "a_old": "style.", "a_new": "agent.",
              "a_size": 200, "tag": "any style. any agent."},
       "es": {"q_old": "¿copiar?", "q_new": "descifrar.", "q_size": 165, "s_old": "estilo", "a1": "Cualquier", "a_old": "estilo.", "a_new": "agente.",
              "a_size": 150, "tag": "cualquier estilo. cualquier agente."}}
T = TXT[LANG]
W, H, FPS = 1080, 1920, 60
INK, PAPER, P, P2, LINE, ULTRA, FOG = "#0B0D12", "#F2F4F8", "#10BA7E", "#14E39A", "#0D9163", "#8B6CFF", "#8F98AD"
MARK_SRC = open(os.path.join(HERE, "mark.svg.html"), encoding="utf-8").read().replace('pathLength="1" stroke-dasharray="1 1"', 'pathLength="1000" stroke-dasharray="1000 1000"')

def mark(mid, extra_style=""):
    s = MARK_SRC.replace('id="s8-mark"', f'id="{mid}" style="{extra_style}"').replace("s8g", f"{mid}g")
    return s

FONTS = """
    @font-face { font-family: "Bricolage"; src: url("assets/fonts/BricolageGrotesque-Bold.ttf"); font-weight: 700; }
    @font-face { font-family: "Instrument"; src: url("assets/fonts/InstrumentSans-Regular.ttf"); }
    @font-face { font-family: "Geist Mono"; src: url("assets/fonts/GeistMono-Regular.ttf"); }
"""
BASE = FONTS + """
    #root { position: absolute; inset: 0; background: @PAPER@; overflow: hidden; }
    .img { position: absolute; display: block; }
    .print { mix-blend-mode: multiply; }
    .word { position: absolute; left: 0; right: 0; text-align: center; font-family: "Bricolage"; font-weight: 700; color: @INK@; letter-spacing: -0.035em; line-height: 1; white-space: nowrap; }
    .word .l { display: inline-block; position: relative; }
    .word .swap { position: absolute; left: 0; top: 0; }
    .dot { position: absolute; border-radius: 50%; background: @P@; }
    .mono { position: absolute; font-family: "Geist Mono"; font-size: 24px; letter-spacing: 0.08em; color: @LINE@; }
"""

def tok(s):
    return (s.replace("@PAPER@", PAPER).replace("@INK@", INK).replace("@P2@", P2).replace("@P@", P)
             .replace("@LINE@", LINE).replace("@ULTRA@", ULTRA).replace("@FOG@", FOG))

def scene(sid, body, script, css="", bg=None):
    bgcss = f"\n    #root {{ background: {bg}; }}" if bg else ""
    return tok(f"""<template>
  <style>{BASE}{bgcss}{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{script}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
""")

def img(iid, src, x, y, w, h=None, cls="", fit="cover", pos="50% 50%", extra=""):
    hh = f"height:{h}px;" if h else ""
    return (f'    <img id="{iid}" class="img {cls}" src="assets/img/{src}" '
            f'style="left:{x}px;top:{y}px;width:{w}px;{hh}object-fit:{fit};object-position:{pos};{extra}" alt="">')

def letters(word, wid, size, top, swaps=None, period_color=None):
    swaps = swaps or {}
    out = []
    for i, ch in enumerate(word):
        color = f' style="color:{period_color}"' if (period_color and ch == ".") else ""
        if i in swaps:
            out.append(f'<span class="l" id="{wid}-l{i}"><span id="{wid}-a{i}">{ch}</span>'
                       f'<span class="swap" id="{wid}-b{i}" style="opacity:0">{swaps[i]}</span></span>')
        else:
            out.append(f'<span class="l" id="{wid}-l{i}"{color}>{ch}</span>')
    return f'    <div id="{wid}" class="word" style="top:{top}px;font-size:{size}px">{"".join(out)}</div>'

def morph(wid, old, new, size, top, t, extra_new=None, period=None):
    """Two whole words layered in the same spot; old letters fold out, new letters unfold in (cascade)."""
    def row(word, idp, hidden):
        out = []
        for i, ch in enumerate(word):
            inner = (extra_new or {}).get(i, ch) if hidden else ch
            col = f' style="color:{period}"' if (period and ch in ".?¿") else ""
            out.append(f'<span class="l" id="{idp}{i}"{col}>{inner}</span>')
        return "".join(out)
    body = (f'    <div id="{wid}-o" class="word" data-layout-allow-overlap style="top:{top}px;font-size:{size}px">{row(old, wid + "-o", False)}</div>\n'
            f'    <div id="{wid}-n" class="word" data-layout-allow-overlap style="top:{top}px;font-size:{size}px">{row(new, wid + "-n", True)}</div>')
    js = (f'    tl.set("#{wid}-n .l", {{ scaleY: 0, opacity: 0 }}, 0);\n'
          f'    tl.to("#{wid}-o .l", {{ scaleY: 0, opacity: 0, duration: 0.13, ease: "power2.in", stagger: 0.03 }}, {t});\n'
          f'    tl.to("#{wid}-n .l", {{ scaleY: 1, opacity: 1, duration: 0.2, ease: "expo.out", stagger: 0.03 }}, {round(t + 0.09, 3)});\n')
    return body, js

def flip(wid, i, t, d=0.14):
    return (f'    tl.to("#{wid}-a{i}", {{ scaleY: 0, opacity: 0, duration: {d}, ease: "power2.in" }}, {t});\n'
            f'    tl.fromTo("#{wid}-b{i}", {{ scaleY: 0, opacity: 0 }}, {{ scaleY: 1, opacity: 1, duration: {d + 0.06}, ease: "expo.out" }}, {t + d});\n')

def show(sel, t):
    return f'    tl.set("{sel}", {{ opacity: 1 }}, {t});\n'

def hide(sel, t):
    return f'    tl.set("{sel}", {{ opacity: 0 }}, {t});\n'

def draw(sel, t, d, ease="power2.inOut", stagger=0):
    st = f", stagger: {stagger}" if stagger else ""
    return f'    tl.fromTo("{sel}", {{ strokeDashoffset: 1000 }}, {{ strokeDashoffset: 0, duration: {d}, ease: "{ease}"{st} }}, {t});\n'

S = []  # (id, start, duration, html)

# ---------- s01 open: lockup on light -> collapses into the painted dot ----------
b = (f'    <div id="s01-lock" style="position:absolute;left:0;right:0;top:860px;display:flex;justify-content:center;align-items:center;gap:26px">'
     + mark("s01-mark", "width:170px;height:170px") +
     f'<div id="s01-word" style="font-family:Bricolage;font-weight:700;font-size:118px;letter-spacing:-0.03em;color:{INK}">Reel<span style="color:{LINE}">DNA</span></div></div>\n'
     '    <div id="s01-dot" class="dot" style="left:527px;top:947px;width:26px;height:26px;opacity:0"></div>')
s = ('    tl.set(".m-ring, .m-rail", { strokeDashoffset: 0 }, 0);\n'
     '    tl.to("#s01-word", { clipPath: "inset(0% 100% 0% 0%)", duration: 0.2, ease: "power3.in" }, 0.24);\n'
     '    tl.to("#s01-lock", { x: 110, duration: 0.2, ease: "power3.in" }, 0.24);\n'
     '    tl.to("#s01-mark", { scale: 0.05, rotation: 90, duration: 0.18, ease: "power3.in" }, 0.36);\n'
     '    tl.fromTo("#s01-dot", { scale: 0, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.12, ease: "back.out(2)" }, 0.48);\n')
S.append(("s01", 0.0, 0.6, scene("s01", b, s, css="\n    #s01-word { clip-path: inset(0% 0% 0% 0%); }")))

# ---------- s02 ring: the dot opens into the mark's ring framing three images ----------
R = 860
b = (f'    <div id="s02-mask" style="position:absolute;left:{540 - R // 2}px;top:{960 - R // 2}px;width:{R}px;height:{R}px;border-radius:50%;overflow:hidden">\n'
     + img("s02-i0", "eye.jpg", -260, 0, 1980, R, "print", pos="0% 50%", extra="opacity:0") + "\n"
     + img("s02-i1", "bust_b.png", 120, -40, 620, 940, fit="contain", extra="opacity:0") + "\n"
     + img("s02-i2", "durer_skull.jpg", -400, -1250, 1650, None, "print", extra="opacity:0") + "\n"
     + img("s02-i3", "head_chalk.jpg", -40, -60, 940, 1000, "print", pos="50% 30%", extra="opacity:0") + "\n"
     + img("s02-i4", "moon.jpg", 0, -80, 860, 1020, "print", pos="50% 50%", extra="opacity:0") + "\n"
     + img("s02-i5", "lantern_proj.jpg", -260, -160, 1380, 1180, "print", pos="30% 40%", extra="opacity:0") + "\n"
     '    </div>\n'
     f'    <div id="s02-ring" style="position:absolute;left:{540 - R // 2 - 10}px;top:{960 - R // 2 - 10}px;width:{R + 20}px;height:{R + 20}px;border-radius:50%;border:10px solid {INK};box-sizing:border-box"></div>\n'
     '    <div id="s02-d0" class="dot" style="left:212px;top:930px;width:40px;height:40px;opacity:0"></div>\n'
     '    <div id="s02-d1" class="dot" style="left:600px;top:790px;width:30px;height:30px;opacity:0"></div>\n'
     '    <div id="s02-d2" class="dot" style="left:470px;top:1060px;width:34px;height:34px;opacity:0"></div>\n'
     '    <div id="s02-d3" class="dot" style="left:610px;top:860px;width:30px;height:30px;opacity:0"></div>\n'
     '    <div id="s02-d4" class="dot" style="left:340px;top:980px;width:30px;height:30px;opacity:0"></div>\n'
     '    <div id="s02-d5" class="dot" style="left:430px;top:830px;width:30px;height:30px;opacity:0"></div>\n'
     '    <div id="s02-seed" class="dot" style="left:527px;top:947px;width:26px;height:26px"></div>')
s = ('    tl.fromTo("#s02-ring", { scale: 0.05 }, { scale: 1, duration: 0.26, ease: "expo.out" }, 0);\n'
     '    tl.fromTo("#s02-mask", { scale: 0.05 }, { scale: 1, duration: 0.26, ease: "expo.out" }, 0);\n'
     '    tl.to("#s02-seed", { scale: 0, duration: 0.1 }, 0.02);\n')
for k, (t0, t1) in enumerate([(0.08, 0.24), (0.24, 0.4), (0.4, 0.58), (0.58, 0.74), (0.74, 0.9), (0.9, 1.1)]):
    s += show(f"#s02-i{k}", t0) + f'    tl.fromTo("#s02-i{k}", {{ scale: 1.22 }}, {{ scale: 1, duration: 0.32, ease: "power2.out" }}, {t0});\n'
    s += f'    tl.fromTo("#s02-d{k}", {{ scale: 0, opacity: 1 }}, {{ scale: 1, opacity: 1, duration: 0.14, ease: "back.out(2.4)" }}, {t0 + 0.08});\n'
    if t1 < 1.1:
        s += hide(f"#s02-i{k}", t1) + hide(f"#s02-d{k}", t1)
s += '    tl.set(["#s02-ring", "#s02-mask"], { scale: 2.6 }, 0.4);\n'
s += '    tl.to(["#s02-ring", "#s02-mask"], { scale: 1, duration: 0.16, ease: "expo.out" }, 0.55);\n'
s += '    tl.to(["#s02-ring", "#s02-mask", "#s02-d5"], { scale: 3.4, duration: 0.17, ease: "power3.in" }, 0.93);\n'
S.append(("s02", 0.6, 1.1, scene("s02", b, s)))

# ---------- s03 question -> answer morph, six images pop around ----------
mb, mj = morph("s03-w", T["q_old"], T["q_new"], T["q_size"], 830, 0.62, period=P)
uw = int(0.52 * T["q_size"] * len(T["q_new"]))
pops = [("s03-g", "geometria.jpg", 650, 220, 300, None, "print", "50% 50%"), ("s03-h", "durer_horse.jpg", 110, 1160, 340, 470, "print", "50% 45%"),
        ("s03-k", "bust_a.png", 90, 160, 330, 440, "", "50% 50%"), ("s03-e", "eye.jpg", 560, 1250, 440, 220, "print", "0% 50%"),
        ("s03-c", "clockwork.jpg", 60, 590, 300, 220, "print", "50% 50%"), ("s03-r", "runner.jpg", 760, 520, 260, 320, "print", "50% 40%")]
b = "".join(img(i, src, x, y, w, h, cls, fit=("contain" if not cls else "cover"), pos=pos, extra="opacity:0") + "\n" for i, src, x, y, w, h, cls, pos in pops)
b += mb + "\n" + f'    <div id="s03-u" style="position:absolute;left:{540 - uw // 2}px;top:{830 + int(T["q_size"] * 1.08)}px;width:{uw}px;height:16px;border-radius:8px;background:{P};transform-origin:0 50%"></div>'
s = '    tl.fromTo("#s03-w-o .l", { y: 90, opacity: 0 }, { y: 0, opacity: 1, duration: 0.3, ease: "expo.out", stagger: 0.03 }, 0);\n'
s += "".join(f'    tl.fromTo("#{i}", {{ scale: 0.5, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.2, ease: "back.out(1.8)" }}, {round(0.1 + n * 0.09, 2)});\n'
             for n, (i, *_) in enumerate(pops))
s += '    tl.to("#s03-g", { scale: 1.35, x: -60, y: 40, duration: 0.5, ease: "power2.inOut" }, 0.5);\n' + mj
s += '    tl.fromTo("#s03-u", { scaleX: 0 }, { scaleX: 1, duration: 0.22, ease: "expo.out" }, 0.9);\n'
s += '    tl.to([' + ", ".join(f'"#{i}"' for i, *_ in pops) + '], { scale: 0, opacity: 0, duration: 0.14, ease: "power3.in", stagger: 0.025 }, 1.0);\n'
S.append(("s03", 1.7, 1.2, scene("s03", b, s)))

# ---------- s04 a drawing hand paints the accent stroke that becomes a giant arc ----------
b = (img("s04-h", "hands_pen.jpg", 200, 260, 1100, 1560, "print", pos="60% 50%", extra="clip-path:inset(6% 6% 6% 6%)") + "\n"
     f'    <svg class="draw" id="s04-s" viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:1080px;height:1920px">'
     f'<path pathLength="1000" stroke-dasharray="1000 1000" d="M 610 640 C 420 760, 160 820, 120 1080 C 80 1400, 420 1700, 760 1640 C 1120 1580, 1260 1100, 1000 800 C 820 600, 520 560, 300 700" '
     f'fill="none" stroke="{P}" stroke-width="34" stroke-linecap="round"/></svg>')
s = ('    tl.fromTo("#s04-h", { x: 380, opacity: 0 }, { x: 0, opacity: 1, duration: 0.22, ease: "expo.out" }, 0);\n'
     + draw("#s04-s path", 0.16, 0.5) +
     '    tl.to("#s04-h", { x: -120, opacity: 0, duration: 0.2, ease: "power2.in" }, 0.5);\n'
     '    tl.to("#s04-s", { scale: 2.6, rotation: 20, duration: 0.14, ease: "power3.in" }, 0.66);\n')
S.append(("s04", 2.9, 0.8, scene("s04", b, s)))

# ---------- s05 contact sheet grid -> one tile zooms through ----------
tiles = [("eye.jpg", "0% 50%", 1), ("bust_a.png", "50% 30%", 0), ("durer_horse.jpg", "40% 40%", 1), ("moon.jpg", "50% 50%", 1),
         ("head_chalk.jpg", "50% 35%", 1), ("clockwork.jpg", "40% 45%", 1), ("lantern_proj.jpg", "30% 40%", 1), ("durer_adam.jpg", "50% 30%", 1),
         ("hand_plaster_b.png", "50% 50%", 0), ("time.jpg", "40% 45%", 1), ("eyes_study.jpg", "60% 30%", 1), ("durer_skull.jpg", "50% 80%", 1)]
TW, TH, GX, GY = 290, 360, 40, 40
x0, y0 = (W - (3 * TW + 2 * GX)) // 2, (H - (4 * TH + 3 * GY)) // 2
b = ""
order = [4, 0, 7, 10, 2, 5, 9, 1, 11, 6, 3, 8]
for k, (src, pos, pr) in enumerate(tiles):
    cx, cy = x0 + (k % 3) * (TW + GX), y0 + (k // 3) * (TH + GY)
    fit = "cover" if pr else "contain"
    b += (f'    <div id="s05-t{k}" style="position:absolute;left:{cx}px;top:{cy}px;width:{TW}px;height:{TH}px;overflow:hidden;background:#FFFFFF;opacity:0">'
          f'<img class="img{" print" if pr else ""}" src="assets/img/{src}" style="left:0;top:0;width:{TW}px;height:{TH}px;object-fit:{fit};object-position:{pos}" alt=""></div>\n')
b += f'    <div id="s05-d" class="dot" style="left:{x0 + TW + GX + TW // 2 - 14}px;top:{y0 + TH + GY + 120}px;width:28px;height:28px;opacity:0"></div>'
s = "".join(f'    tl.fromTo("#s05-t{k}", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.2, ease: "back.out(1.6)" }}, {round(0.02 * n, 2)});\n'
            for n, k in enumerate(order))
s += '    tl.fromTo("#s05-d", { scale: 0, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.14, ease: "back.out(2.4)" }, 0.3);\n'
s += "".join(f'    tl.to("#s05-t{k}", {{ opacity: 0, scale: 0.85, duration: 0.12, ease: "power2.in" }}, 0.46);\n' for k in range(12) if k != 4)
s += '    tl.to(["#s05-t4", "#s05-d"], { scale: 3.6, duration: 0.3, ease: "power3.in" }, 0.5);\n'
S.append(("s05", 3.7, 0.8, scene("s05", b, s)))

# ---------- s06 measurement over three shots ----------
LINES = "".join(f'<line x1="0" y1="{y}" x2="1080" y2="{y}" stroke="{INK}" stroke-opacity="0.16" stroke-width="2"/>' for y in range(560, 1500, 150))
b = (img("s06-a", "durer_horse.jpg", -40, 300, 1160, 1320, "print", pos="45% 45%") + "\n"
     f'    <svg class="draw" id="s06-am" viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:1080px;height:1920px">'
     f'<path pathLength="1000" stroke-dasharray="1000 1000" d="M 170 1560 L 900 1560 M 170 1530 L 170 1590 M 900 1530 L 900 1590 M 535 1540 L 535 1580" fill="none" stroke="{P}" stroke-width="10" stroke-linecap="round"/></svg>\n'
     + img("s06-b", "anat.jpg", 60, 260, 960, 1400, "print", extra="opacity:0") + "\n"
     f'    <div id="s06-bd" class="dot" style="left:600px;top:930px;width:30px;height:30px;opacity:0"></div>\n'
     f'    <svg class="draw" id="s06-bl" viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:1080px;height:1920px;opacity:0"><path pathLength="1000" stroke-dasharray="1000 1000" d="M 615 945 L 820 780 L 1000 780" fill="none" stroke="{P}" stroke-width="6"/></svg>\n'
     f'    <div id="s06-bt" class="mono" style="left:830px;top:740px;opacity:0">0.60 / s</div>\n'
     f'    <svg id="s06-cl" viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:1080px;height:1920px;opacity:0">{LINES}</svg>\n'
     + img("s06-c", "bust_a.png", 190, 520, 700, 940, fit="contain", extra="opacity:0") + "\n"
     + img("s06-e", "head_old.jpg", 0, 120, 1080, 1680, "print", pos="45% 40%", extra="opacity:0;z-index:4") + "\n"
     f'    <div id="s06-cd" class="dot" style="left:560px;top:760px;width:24px;height:24px;opacity:0"></div>\n'
     f'    <svg class="draw" id="s06-ca" viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:1080px;height:1920px;opacity:0"><path pathLength="1000" stroke-dasharray="1000 1000" d="M 520 720 A 90 90 0 1 1 700 760" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/></svg>')
s = ('    tl.fromTo("#s06-a", { scale: 1.12 }, { scale: 1, duration: 0.34, ease: "power2.out" }, 0);\n'
     + draw("#s06-am path", 0.06, 0.24, "expo.out") +
     hide("#s06-a", 0.33) + hide("#s06-am", 0.33) + show("#s06-b", 0.33) + show("#s06-bl", 0.33) +
     '    tl.fromTo("#s06-b", { scale: 1.15 }, { scale: 1, duration: 0.34, ease: "power2.out" }, 0.33);\n'
     '    tl.fromTo("#s06-bd", { scale: 0, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.12, ease: "back.out(2.4)" }, 0.38);\n'
     + draw("#s06-bl path", 0.42, 0.16, "expo.out") +
     '    tl.fromTo("#s06-bt", { opacity: 0, x: -10 }, { opacity: 1, x: 0, duration: 0.1 }, 0.52);\n'
     + "".join(hide(x, 0.66) for x in ("#s06-b", "#s06-bd", "#s06-bl", "#s06-bt")) +
     show("#s06-cl", 0.66) + show("#s06-c", 0.66) + show("#s06-ca", 0.66) +
     '    tl.fromTo("#s06-c", { scale: 1.1, y: 30 }, { scale: 1, y: 0, duration: 0.34, ease: "power2.out" }, 0.66);\n'
     '    tl.fromTo("#s06-cd", { scale: 0, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.12, ease: "back.out(2.4)" }, 0.72);\n'
     + draw("#s06-ca path", 0.74, 0.18, "power2.out") + show("#s06-e", 0.92) +
     '    tl.fromTo("#s06-e", { scale: 1.18 }, { scale: 1.06, duration: 0.08, ease: "power2.out" }, 0.92);\n')
S.append(("s06", 4.5, 1.0, scene("s06", b, s)))

# ---------- s07 style -> skill on ruled lines ----------
mb, mj = morph("s07-w", T["s_old"], "skıll", 250, 760, 0.42,
               extra_new={2: 'ı<span id="s07-d" class="dot" style="left:50%;top:0.02em;width:0.16em;height:0.16em;margin-left:-0.08em;opacity:0"></span>'})
b = f'    <svg viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:1080px;height:1920px">{LINES}</svg>\n' + mb
s = ('    tl.fromTo("#s07-w-o .l", { y: 80, opacity: 0 }, { y: 0, opacity: 1, duration: 0.28, ease: "expo.out", stagger: 0.03 }, 0);\n' + mj +
     '    tl.fromTo("#s07-d", { scale: 0, opacity: 1, y: -60 }, { scale: 1, opacity: 1, y: 0, duration: 0.22, ease: "back.out(2.6)" }, 0.68);\n'
     '    tl.to("#s07-w-n", { y: -40, opacity: 0, duration: 0.12, ease: "power2.in" }, 0.88);\n')
S.append(("s07", 5.5, 1.0, scene("s07", b, s)))

# ---------- s08 construction lines -> mark draws -> 3D extruded spin ----------
cons = (f'<circle pathLength="1000" stroke-dasharray="1000 1000" cx="540" cy="960" r="300" fill="none" stroke="{INK}" stroke-opacity="0.35" stroke-width="2"/>'
        f'<line pathLength="1000" stroke-dasharray="1000 1000" x1="200" y1="960" x2="880" y2="960" stroke="{INK}" stroke-opacity="0.35" stroke-width="2"/>'
        f'<line pathLength="1000" stroke-dasharray="1000 1000" x1="540" y1="620" x2="540" y2="1300" stroke="{INK}" stroke-opacity="0.35" stroke-width="2"/>'
        f'<line pathLength="1000" stroke-dasharray="1000 1000" x1="300" y1="720" x2="780" y2="1200" stroke="{P}" stroke-opacity="0.8" stroke-width="2"/>'
        f'<line pathLength="1000" stroke-dasharray="1000 1000" x1="780" y1="720" x2="300" y2="1200" stroke="{P}" stroke-opacity="0.8" stroke-width="2"/>')
layers = "".join(
    f'<div class="s08-layer" style="position:absolute;inset:0;transform:translateZ({-(10 - k) * 3.2}px)">'
    + mark(f"s08-x{k}", "width:600px;height:600px;position:absolute;left:0;top:0") + "</div>" for k in range(10))
b = (f'    <svg class="draw" id="s08-c" viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:1080px;height:1920px">{cons}</svg>\n'
     f'    <div id="s08-p" style="position:absolute;left:240px;top:660px;width:600px;height:600px;perspective:1400px">'
     f'<div id="s08-r" style="position:absolute;inset:0;transform-style:preserve-3d">{layers}</div></div>')
css = f"\n    .s08-layer:not(:last-child) path, .s08-layer:not(:last-child) polyline, .s08-layer:not(:last-child) line {{ stroke: {LINE} !important; }}"
s = (draw("#s08-c circle, #s08-c line", 0, 0.26, "power2.out", 0.03) +
     draw(".m-ring", 0.12, 0.3, "power2.inOut", 0.05) + draw(".m-rail", 0.2, 0.3, "power3.inOut", 0.02) +
     '    tl.fromTo(".m-rung", { scale: 0 }, { scale: 1, duration: 0.16, ease: "expo.out", stagger: 0.002 }, 0.38);\n'
     '    tl.to("#s08-c", { opacity: 0, duration: 0.12 }, 0.46);\n'
     '    tl.fromTo("#s08-r", { rotationY: 0, rotationX: 0, scale: 1 }, { rotationY: 360, rotationX: 18, scale: 1.12, duration: 0.42, ease: "power3.inOut" }, 0.46);\n'
     '    tl.to("#s08-r", { rotationX: 0, scale: 1, duration: 0.02 }, 0.88);\n')
S.append(("s08", 6.5, 0.9, scene("s08", b, s, css=css)))

# ---------- s09 plaster hands with painted marks ----------
b = (img("s09-a", "hand_plaster_a.png", -120, 700, 1300, 640, fit="contain") + "\n"
     f'    <div id="s09-ad" class="dot" style="left:885px;top:1045px;width:30px;height:30px;opacity:0"></div>\n'
     f'    <div id="s09-ar" style="position:absolute;left:845px;top:1005px;width:110px;height:110px;border-radius:50%;border:6px solid {INK};box-sizing:border-box;opacity:0"></div>\n'
     + img("s09-b", "hand_plaster_b.png", -80, 640, 1240, 760, fit="contain", extra="opacity:0") + "\n"
     f'    <div id="s09-bo" style="position:absolute;left:770px;top:900px;width:200px;height:130px;border-radius:50%;border:8px solid {P};box-sizing:border-box;opacity:0;transform:rotate(-16deg)"></div>\n'
     + img("s09-g", "gears.jpg", 0, 0, 1080, 1920, "print", pos="55% 50%", extra="opacity:0;z-index:6") + "\n"
     + img("s09-t", "time.jpg", 0, 0, 1080, 1920, "print", pos="45% 45%", extra="opacity:0;z-index:6") + "\n"
     + img("s09-c", "hand_plaster_c.png", -60, 620, 1200, 800, fit="contain", extra="opacity:0") + "\n"
     f'    <svg class="draw" id="s09-cm" viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:1080px;height:1920px;opacity:0">'
     f'<path pathLength="1000" stroke-dasharray="1000 1000" d="M 160 1380 L 980 1380 M 160 1350 L 160 1410 M 980 1350 L 980 1410" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/></svg>\n'
     f'    <div id="s09-cd" class="dot" style="left:700px;top:880px;width:28px;height:28px;opacity:0;background:{ULTRA}"></div>')
s = ('    tl.fromTo("#s09-a", { x: -90, scale: 1.06 }, { x: 0, scale: 1, duration: 0.4, ease: "power2.out" }, 0);\n'
     '    tl.fromTo("#s09-ad", { scale: 0, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.12, ease: "back.out(2.4)" }, 0.1);\n'
     '    tl.fromTo("#s09-ar", { scale: 0.3, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.2, ease: "expo.out" }, 0.16);\n'
     + "".join(hide(x, 0.4) for x in ("#s09-a", "#s09-ad", "#s09-ar")) + show("#s09-b", 0.4) +
     '    tl.fromTo("#s09-b", { x: 80, scale: 1.05 }, { x: 0, scale: 1, duration: 0.4, ease: "power2.out" }, 0.4);\n'
     '    tl.fromTo("#s09-bo", { scale: 0.4, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.2, ease: "expo.out" }, 0.5);\n'
     + show("#s09-g", 0.32) + hide("#s09-g", 0.42) + show("#s09-t", 0.72) + hide("#s09-t", 0.82) + hide("#s09-b", 0.8) + hide("#s09-bo", 0.8) + show("#s09-c", 0.8) + show("#s09-cm", 0.8) +
     '    tl.fromTo("#s09-c", { y: 40, scale: 1.05 }, { y: 0, scale: 1, duration: 0.4, ease: "power2.out" }, 0.8);\n'
     + draw("#s09-cm path", 0.84, 0.22, "expo.out") +
     '    tl.fromTo("#s09-cd", { scale: 0, opacity: 1 }, { scale: 1, opacity: 1, duration: 0.12, ease: "back.out(2.4)" }, 0.92);\n')
S.append(("s09", 7.4, 1.2, scene("s09", b, s)))

# ---------- s10 double helix drawn over a fast image sequence (dot travels the strand) ----------
def helix_path(phase):
    pts = []
    for k in range(0, 61):
        y = 180 + k * (1560 / 60)
        x = 540 + 300 * math.sin((y - 180) / 1560 * 2 * math.pi * 1.5 + phase)
        pts.append((round(x, 1), round(y, 1)))
    return "M " + " L ".join(f"{x} {y}" for x, y in pts), pts
pa, ptsa = helix_path(0)
pb, _ = helix_path(math.pi)
rungs = "".join(
    f'<line class="s10-rung" x1="{round(540 + 300 * math.sin(((180 + k * 1560 / 15) - 180) / 1560 * 3 * math.pi), 1)}" y1="{round(180 + k * 1560 / 15, 1)}" '
    f'x2="{round(540 - 300 * math.sin(((180 + k * 1560 / 15) - 180) / 1560 * 3 * math.pi), 1)}" y2="{round(180 + k * 1560 / 15, 1)}" stroke="{INK}" stroke-opacity="0.45" stroke-width="3"/>'
    for k in range(1, 15))
seq = [("head_chalk.jpg", "50% 35%", 1), ("eyes_study.jpg", "62% 35%", 1), ("durer_adam.jpg", "50% 25%", 1),
       ("bird.jpg", "45% 40%", 1), ("geometria.jpg", "50% 35%", 1), ("head_old.jpg", "50% 40%", 1),
       ("durer_skull.jpg", "50% 75%", 1), ("moon.jpg", "50% 50%", 1), ("lantern_girl.jpg", "50% 45%", 1), ("durer_erasmus.jpg", "75% 35%", 1)]
b = "".join(img(f"s10-i{k}", src, 90, 330, 900, 1260, "print", pos=pos, extra="opacity:0") + "\n" for k, (src, pos, _) in enumerate(seq))
b += (f'    <svg class="draw" id="s10-h" viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:1080px;height:1920px">'
      f'<path pathLength="1000" stroke-dasharray="1000 1000" d="{pa}" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
      f'<path pathLength="1000" stroke-dasharray="1000 1000" d="{pb}" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-opacity="0.55"/>{rungs}</svg>\n'
      f'    <div id="s10-d" class="dot" style="left:-17px;top:-17px;width:34px;height:34px"></div>')
s = "".join(show(f"#s10-i{k}", round(k * 0.16, 2)) + (hide(f"#s10-i{k}", round((k + 1) * 0.16, 2)) if k < 9 else "")
            + f'    tl.fromTo("#s10-i{k}", {{ scale: 1.12 }}, {{ scale: 1, duration: 0.16, ease: "power2.out" }}, {round(k * 0.16, 2)});\n'
            for k in range(10))
s += draw("#s10-h path", 0, 1.6, "none")
s += '    tl.fromTo(".s10-rung", { scaleX: 0, transformOrigin: "50% 50%" }, { scaleX: 1, duration: 0.12, ease: "expo.out", stagger: 0.1 }, 0.1);\n'
step = 1.6 / (len(ptsa) - 1)
s += f'    tl.set("#s10-d", {{ x: {ptsa[0][0]}, y: {ptsa[0][1]} }}, 0);\n'
s += "".join(f'    tl.to("#s10-d", {{ x: {x}, y: {y}, duration: {round(step, 4)}, ease: "none" }}, {round(k * step, 4)});\n'
             for k, (x, y) in enumerate(ptsa[1:]))
s += '    tl.to(["#s10-h", "#s10-d"], { scale: 0.2, opacity: 0, duration: 0.16, ease: "power3.in" }, 1.64);\n'
S.append(("s10", 8.6, 1.8, scene("s10", b, s)))

# ---------- s11 black flash with the mark ----------
b = mark("s11-mark", f"position:absolute;left:390px;top:810px;width:300px;height:300px")
s = ('    tl.set(".m-ring, .m-rail", { strokeDashoffset: 0 }, 0);\n'
     '    tl.fromTo("#s11-mark", { scale: 1.5, rotation: -40 }, { scale: 1, rotation: 0, duration: 0.2, ease: "expo.out" }, 0);\n')
S.append(("s11", 10.4, 0.2, scene("s11", b, s, bg=INK)))

# ---------- s12 Any style. -> Any agent. ----------
mb, mj = morph("s12-w", T["a_old"], T["a_new"], T["a_size"], 700 + T["a_size"] + 10, 0.72, period=P)
b = letters(T["a1"], "s12-a", T["a_size"], 700) + "\n" + mb
s = ('    tl.fromTo("#s12-a .l, #s12-w-o .l", { y: 90, opacity: 0 }, { y: 0, opacity: 1, duration: 0.3, ease: "expo.out", stagger: 0.025 }, 0);\n' + mj +
     '    tl.to(["#s12-a", "#s12-w-n"], { scale: 0.3, opacity: 0, duration: 0.2, ease: "power3.in" }, 1.48);\n')
S.append(("s12", 10.6, 1.7, scene("s12", b, s)))

# ---------- s13 the mark grows from the dot ----------
b = ('    <div id="s13-dot" class="dot" style="left:523px;top:943px;width:34px;height:34px"></div>\n'
     + mark("s13-mark", "position:absolute;left:290px;top:710px;width:500px;height:500px"))
s = ('    tl.to("#s13-dot", { scale: 0, duration: 0.12, ease: "power2.in" }, 0.05);\n'
     + draw("#s13-mark .m-ring", 0.05, 0.36, "power2.inOut", 0.06) + draw("#s13-mark .m-rail", 0.18, 0.36, "power3.inOut", 0.03) +
     '    tl.fromTo("#s13-mark .m-rung", { scale: 0 }, { scale: 1, duration: 0.2, ease: "expo.out", stagger: 0.004 }, 0.42);\n')
S.append(("s13", 12.3, 0.7, scene("s13", b, s)))

# ---------- s14 lockup on light ----------
b = (mark("s14-mark", "position:absolute;left:290px;top:710px;width:500px;height:500px") + "\n"
     f'    <div id="s14-word" style="position:absolute;left:385px;top:885px;font-family:Bricolage;font-weight:700;font-size:150px;line-height:1;letter-spacing:-0.03em;color:{INK};white-space:nowrap">Reel<span style="color:{LINE}">DNA</span></div>\n'
     f'    <div id="s14-t" style="position:absolute;left:0;right:0;top:1090px;text-align:center;font-family:Instrument;font-size:40px;color:#4A5263">{T["tag"]}</div>')
s = ('    tl.set("#s14-mark .m-ring, #s14-mark .m-rail", { strokeDashoffset: 0 }, 0);\n'
     '    tl.to("#s14-mark", { x: -285, scale: 0.4, duration: 0.42, ease: "expo.inOut" }, 0.02);\n'
     '    tl.fromTo("#s14-word", { clipPath: "inset(0% 100% 0% 0%)", x: -40 }, { clipPath: "inset(0% 0% 0% 0%)", x: 0, duration: 0.42, ease: "expo.out" }, 0.3);\n'
     '    tl.fromTo("#s14-t", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, 0.62);\n')
S.append(("s14", 13.0, 1.5, scene("s14", b, s)))

TOTAL = 14.5
os.makedirs(os.path.join(C, "compositions"), exist_ok=True)
for sid, _, _, html in S:
    open(os.path.join(C, "compositions", f"{sid}.html"), "w", encoding="utf-8", newline="\n").write(html)
hosts = "\n".join(
    f'      <div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du}" data-track-index="1" data-track-kind="graphics"></div>'
    for sid, st, du, _ in S)
SFX = [("a-pop1", "sfx_003", 0.6, 0.5), ("a-wh1", "sfx_001", 1.5, 0.55), ("a-pop2", "sfx_003", 1.92, 0.35), ("a-pop3", "sfx_003", 2.36, 0.45),
       ("a-wh2", "sfx_002", 2.92, 0.5), ("a-pop4", "sfx_003", 3.72, 0.4), ("a-wh3", "sfx_001", 4.18, 0.55), ("a-pop5", "sfx_003", 4.83, 0.3),
       ("a-pop6", "sfx_003", 5.98, 0.4), ("a-imp1", "sfx_004", 6.95, 0.45), ("a-wh4", "sfx_002", 7.38, 0.45), ("a-pop7", "sfx_003", 8.2, 0.3),
       ("a-wh5", "sfx_001", 8.6, 0.4), ("a-imp2", "sfx_004", 10.4, 0.55), ("a-pop8", "sfx_003", 11.36, 0.4), ("a-riser", "sfx_005", 2.97, 0.25),
       ("a-imp3", "sfx_004", 13.0, 0.7)]
BGM = '      <audio id="bgm" class="clip" src="assets/bgm/track.wav" data-start="0.15" data-duration="14.35" data-track-index="2" data-volume="0.62" data-fade-in="0.25" data-fade-out="0.9"></audio>'
# ---- official narration, audio-first: the cut is retimed to the voice ----
# Each narration line owns a group of scenes. A group lasts max(original length, line + breath); its scenes are
# time-stretched proportionally (scene timelines are played through a proxy tween, so motion slows, never freezes).
GROUPS = [("v1", ["s02"]), ("v2", ["s03"]), ("v3", ["s04", "s05"]), ("v4", ["s06"]), ("v5", ["s07"]),
          ("v6", ["s08"]), ("v7", ["s09", "s10"]), ("v8", ["s11", "s12"]), ("v9", ["s13", "s14"])]
LEAD, BREATH, HOLD_END = 0.10, 0.30, 1.30
vo_path = os.path.join(HERE, "motion", f"vo_{LANG}.json")
VO = ""
if os.path.exists(vo_path):
    import json as _json
    source = _json.loads(Path(vo_path).read_text(encoding="utf-8"))
    rows = source["lines"] if isinstance(source, dict) else source
    lines = {line["id"]: line for line in rows}
    for line in rows:
        file = Path(line["file"])
        if not file.is_absolute():
            candidates = [Path(vo_path).parent / file, Path(HERE).parent / file, file]
            line["file"] = str(next((p for p in candidates if p.is_file()), file).resolve())
    plan = dict(fps=FPS, lang=LANG, lead_s=LEAD, breath_s=BREATH, tail_s=HOLD_END,
                scenes=[dict(id=sid, start=st, duration=du) for sid, st, du, _ in S],
                lines=[dict(lines[vid], scenes=sids) for vid, sids in GROUPS],
                events=[dict(id=i, source_s=tt) for i, _, tt, _ in SFX])
    timeline_dir = Path(vo_path).parent
    timeline = build(plan, output_root=timeline_dir)
    if "--preview" not in sys.argv:
        check(timeline, delivery=True, root=timeline_dir)
    lines = {line["id"]: line for line in timeline["lines"]}
    mapped = {scene["id"]: scene for scene in timeline["scenes"]}
    # Map old absolute time -> new absolute time (piecewise linear over scene boundaries).
    for event in timeline["events"]:
        if event["id"] == "a-riser":
            event["frame"] = mapped["s13"]["start_frame"] + frame(0.1 - 10.03, FPS)
    check(timeline)
    effects = {event["id"]: event["frame"] / FPS for event in timeline["events"]}
    TOTAL = timeline["frames"] / FPS
    (timeline_dir / f"timeline.{LANG}.json").write_text(_json.dumps(timeline, indent=2), encoding="utf-8")

    S2 = []
    for sid, st, du, h in S:
        f = mapped[sid]["duration"] / du
        if f > 1.0:  # play the scene's own timeline through a proxy so every tween slows by f
            h = h.replace(f'    window.__timelines["{sid}"] = tl;',
                          f'    const __w = gsap.timeline({{ paused: true }});\n'
                          f'    __w.add(tl.tweenFromTo(0, tl.duration(), {{ duration: tl.duration() * {f:.4f}, ease: "none" }}), 0);\n'
                          f'    window.__timelines["{sid}"] = __w;')
            open(os.path.join(C, "compositions", f"{sid}.html"), "w", encoding="utf-8", newline="\n").write(h)
        S2.append((sid, mapped[sid]["start"], mapped[sid]["duration"], h))
    S = S2
    hosts = chr(10).join(
        f'      <div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du}" data-track-index="1" data-track-kind="graphics"></div>'
        for sid, st, du, _ in S)
    os.makedirs(os.path.join(C, "assets", "vo"), exist_ok=True)
    tags = []
    for n, (vid, _) in enumerate(GROUPS):
        ln = lines[vid]
        wav = timeline_dir / ln["file"]
        dest = Path(C) / "assets" / "vo" / f"{vid}.wav"
        if wav.resolve() != dest.resolve():
            shutil.copy(wav, dest)
        tags.append(f'      <audio id="vo-{vid}" class="clip" src="assets/vo/{vid}.wav" data-start="{ln["start"]}" data-track-index="{40 + n}" data-volume="1"></audio>')
    _json.dump(list(lines.values()), open(vo_path.replace(".json", ".placed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    VO = chr(10).join(tags)
    SFX = [(i, fl, effects[i], round(v * 0.6, 2)) for i, fl, tt, v in SFX]
    SFX = [x for x in SFX if x[2] >= 0]
    BGM = (f'      <audio id="bgm" class="clip" src="assets/bgm/track.wav" data-start="0.15" data-duration="{TOTAL - 0.15}" '
           f'data-track-index="2" data-volume="0.32" data-fade-in="0.25" data-fade-out="1.2"></audio>')
audio = BGM + "\n" + "\n".join(f'      <audio id="{i}" class="clip" src="assets/sfx/{f}.mp3" data-start="{t}" data-track-index="{n + 3}" data-volume="{v}"></audio>'
                  for n, (i, f, t, v) in enumerate(SFX))
index = f"""<!doctype html>
<html lang="{LANG}" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>ReelDNA run 02 — engraving reel</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {PAPER}; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-fps="{FPS}" data-width="{W}" data-height="{H}">
{hosts}
{audio}
{VO}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(os.path.join(C, "index.html"), "w", encoding="utf-8", newline="\n").write(index)
print("wrote", len(S), "scenes")
