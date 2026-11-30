"""Retime a run-01 style composition to narration and add the voice track.

Usage: python make_voiced.py <base_build.py> <motion_dir> <vo_dir> <lang> <keyword>
  base_build.py : build_composition.py (en) or build_es.py (es) from the run
  motion_dir    : workspace whose composition/ receives the voiced project
  vo_dir        : folder with l1..l7.wav + report.json from gen_voice.py
  keyword       : word in line 1 the hook slam must land on ("leí" / "read")

Audio-first: scene boundaries follow the voice; minimum scene lengths keep every animation intact.
Writes <motion_dir>/../build_voiced.py and <motion_dir>/../timing.json, then runs the build.
"""
import json, os, re, shutil, subprocess, sys, tempfile, unicodedata

base, M, VO, LANG, KEY = sys.argv[1:6]
M = os.path.abspath(M); VO = os.path.abspath(VO)
rep = json.load(open(os.path.join(VO, "report.json"), encoding="utf-8"))
d = {ln["id"]: ln["duration_s"] for ln in rep["lines"]}

def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c) and c.isalnum())

def word_time(wav, lang, key, line="l1"):
    tmp = tempfile.mkdtemp(prefix="rdk"); shutil.copy(wav, os.path.join(tmp, "a.wav"))
    subprocess.run(f"npx hyperframes transcribe a.wav -e whisper -m large-v3 -l {lang} --json", cwd=tmp, shell=True,
                   capture_output=True, timeout=600)
    j = json.load(open(os.path.join(tmp, "transcript.json"), encoding="utf-8"))
    w = j if isinstance(j, list) else (j.get("words") or j.get("segments") or [])
    for x in w:
        if norm(key) in norm(x["text"]):
            return float(x["start"])
    return d[line] * 0.55  # fallback: second half of the line

GAP, LEAD, TAIL = 0.35, 0.25, 1.6
MIN = {"s1": 0.9, "s2": 1.3, "s3": 2.0, "s4": 2.0, "s5": 0.8, "s6": 2.7, "s7": 2.4, "s8": 2.8}
start = {}
v = {}  # voice clip starts
v["l1"] = LEAD
k = word_time(os.path.join(VO, "l1.wav"), LANG, KEY)
start["s1"] = 0.0
start["s2"] = round(max(MIN["s1"], v["l1"] + k - 0.04), 2)
v["l2"] = max(v["l1"] + d["l1"] + GAP, start["s2"] + MIN["s2"])
start["s3"] = v["l2"]
order = [("l3", "s4", "s3"), ("l4", "s5", "s4"), ("l5", "s6", "s5"), ("l6", "s7", "s6"), ("l7", "s8", "s7")]
prev_line = "l2"
for line, scene, prev_scene in order:
    v[line] = max(v[prev_line] + d[prev_line] + GAP, start[prev_scene] + MIN[prev_scene])
    start[scene] = v[line]
    prev_line = line
total = round(max(v["l7"] + d["l7"] + TAIL, start["s8"] + MIN["s8"]), 2)
ids = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"]
dur = {s: round((start[ids[i + 1]] if i < 7 else total) - start[s], 2) for i, s in enumerate(ids)}
start = {s: round(t, 2) for s, t in start.items()}
v = {k2: round(t, 2) for k2, t in v.items()}

FLASH_WORDS = {"es": [("l3", "gramática"), ("l5", "nuevo"), ("l6", "agente")],
               "en": [("l3", "grammar"), ("l5", "new"), ("l6", "agent")]}
# Typographic insert cards (replaces plain color flashes): the spoken word, full frame, 0.4 s.
CARDS = {"es": [("GRAMÁTICA.", "01 — cortes · tipografía · color"), ("NUEVO.", "02 — 1080×1920 · 30 fps"), ("AGENTE.", "03 — codex · cursor · gemini · claude")],
         "en": [("GRAMMAR.", "01 — cuts · type · color"), ("NEW.", "02 — 1080×1920 · 30 fps"), ("AGENT.", "03 — codex · cursor · gemini · claude")]}
CARD_STYLE = [("AC", "BG"), ("TX", "AC"), ("AC", "BG")]  # (background, word colour)
CARD_LEN = 0.4
flashes = []  # full-frame 3-frame flashes on spoken keywords: restore cut density lost to the longer voiced reel
for i, (line, word) in enumerate(FLASH_WORDS.get(LANG, [])):
    t = round(v[line] + word_time(os.path.join(VO, f"{line}.wav"), LANG, word, line), 2)
    flashes.append({"line": line, "word": word, "t": t, "color": "AC" if i % 2 == 0 else "TX"})

src = open(base, encoding="utf-8").read()
for s in ids:
    src, n = re.subn(rf'scenes\.append\(\("{s}", [0-9.]+, [0-9.]+,', f'scenes.append(("{s}", {start[s]}, {dur[s]},', src)
    assert n == 1, s
src = src.replace('glitch("s2", "#s2-s", 1.36)', f'glitch("s2", "#s2-s", {round(dur["s2"] - 0.14, 2)})')
src = src.replace('glitch("s6", "#s6-s", 2.56)', f'glitch("s6", "#s6-s", {round(dur["s6"] - 0.14, 2)})')
src = src.replace('DUR = spec["duration_sec"]', f'DUR = {total}')
S = start
riser = round(S["s8"] + 0.1 - 10.03, 2)
cues = [("a-type1", "sfx_001", S["s1"] + 0.10, 0.30), ("a-hit1", "sfx_002", S["s2"], 0.45),
        ("a-glitch1", "sfx_003", S["s3"] - 0.14, 0.25), ("a-type2", "sfx_001", S["s4"] + 0.05, 0.25),
        ("a-hit2", "sfx_002", S["s4"] + 1.0, 0.40), ("a-whoosh", "sfx_005", S["s5"] - 0.05, 0.35),
        ("a-hit3", "sfx_002", S["s6"] + 0.7, 0.40), ("a-glitch2", "sfx_003", S["s7"] - 0.14, 0.22),
        ("a-type3", "sfx_001", S["s7"] + 0.2, 0.25), ("a-hit4", "sfx_002", S["s8"] + 0.1, 0.55)]
if riser >= 0:
    cues.append(("a-riser", "sfx_004", riser, 0.16))
cue_src = "sfx = [  # id, file, start, volume (ducked under the voice)\n" + "".join(
    f'    ("{i}", "{f}", {round(t, 2)}, {vol}),\n' for i, f, t, vol in cues) + "]\n"
src, n = re.subn(r"sfx = \[.*?\n\]\n", cue_src, src, flags=re.S)
assert n == 1
voice = "".join(
    f'      <audio id="vo-{ln}" class="clip" src="assets/vo/{ln}.wav" data-start="{v[ln]}" data-track-index="{30 + i}" data-volume="1"></audio>\\n'
    for i, ln in enumerate(["l1", "l2", "l3", "l4", "l5", "l6", "l7"]))
src = src.replace('index = f"""', f'audio += "\\n" + """{voice}""".rstrip()\nindex = f"""', 1)
hud_fix = f'    tl.set(".hl", {{{{ color: "{{BG}}" }}}}, {S["s5"]}); tl.set(".hl", {{{{ color: "{{MU}}" }}}}, {S["s6"]});\n'
src = src.replace('    window.__timelines["hud"] = tl;', hud_fix + '    window.__timelines["hud"] = tl;', 1)  # HUD readable on the held accent card
def card_div(i, f):
    word, label = CARDS[LANG][i]
    bg, fg = CARD_STYLE[i]
    size = 300 if len(word) <= 7 else 230
    return (f'    <div id="hud-f{i}" data-layout-allow-overlap style="position:absolute;inset:0;background:{{{bg}}};opacity:0">'
            f'<div id="hud-fw{i}" style="position:absolute;left:0;right:0;top:{round(960 - size * 0.55)}px;text-align:center;'
            f'font-family:&quot;League Gothic&quot;;font-size:{size}px;line-height:1;color:{{{fg}}}">{word}</div>'
            f'<div style="position:absolute;left:0;right:0;top:{round(960 + size * 0.52)}px;text-align:center;font-family:&quot;JetBrains Mono&quot;;'
            f'font-size:26px;letter-spacing:0.14em;color:{{{fg}}};opacity:0.8">{label}</div></div>')
def card_js(i, f):
    t, e = f["t"], round(f["t"] + CARD_LEN, 2)
    return (f'    tl.set("#hud-f{i}", {{{{ opacity: 1 }}}}, {t}); '
            f'tl.fromTo("#hud-fw{i}", {{{{ scale: 1.16, scaleX: 1.24 }}}}, {{{{ scale: 1, scaleX: 1, duration: 0.32, ease: "expo.out" }}}}, {t}); '
            f'tl.set("#hud-f{i}", {{{{ opacity: 0 }}}}, {e});')
flash_divs = "".join(card_div(i, f) + chr(92) + 'n' for i, f in enumerate(flashes))
flash_js = "".join(card_js(i, f) + chr(92) + 'n' for i, f in enumerate(flashes))
hud_tc = '    <div id="hud-tc" class="hl" style="left:72px;bottom:74px">00:00:00</div>'+chr(92)+'n'
assert hud_tc.replace(chr(92)+'n', chr(10)) in src or hud_tc in src
src = src.replace(hud_tc.replace(chr(92)+'n', chr(10)), hud_tc.replace(chr(92)+'n', chr(10)) + flash_divs.replace(chr(92)+'n', chr(10)), 1)
src = src.replace('    window.__timelines["hud"] = tl;', flash_js.replace(chr(92)+'n', chr(10)) + '    window.__timelines["hud"] = tl;', 1)
out = os.path.join(os.path.dirname(M), "build_voiced.py")
open(out, "w", encoding="utf-8", newline="\n").write(src)

os.makedirs(os.path.join(M, "composition", "assets", "vo"), exist_ok=True)
for i in range(1, 8):
    shutil.copy(os.path.join(VO, f"l{i}.wav"), os.path.join(M, "composition", "assets", "vo", f"l{i}.wav"))
timing = {"flashes": flashes, "lang": LANG, "total_s": total, "keyword": KEY, "keyword_offset_s": round(k, 2),
          "scenes": {s: {"start": start[s], "duration": dur[s]} for s in ids}, "voice": v,
          "voice_durations": d, "rules": {"gap_s": GAP, "lead_s": LEAD, "tail_s": TAIL, "min_scene_s": MIN}}
json.dump(timing, open(os.path.join(os.path.dirname(M), "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
subprocess.run([sys.executable, out, M], check=True)
print(json.dumps(timing, ensure_ascii=False))
