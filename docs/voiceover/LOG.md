# Voiceover integration log (local TTS)

Working log for adding a **local, high-quality narrator** to ReelDNA videos. Every step, decision, command and measured result goes here, so it can be folded into `SKILL.md` and the tooling afterwards. Machine-readable companion: [`pipeline.json`](pipeline.json).

## Goal

Add a narrator that reads the on-screen copy (Latin American Spanish first) to the ReelDNA videos, running fully locally, with natural quality and a license that allows commercial use.

## Decisions

| # | Decision | Why |
|---|---|---|
| D1 | Engine: **Chatterbox Multilingual** (Resemble AI), package `chatterbox-tts` 0.1.7 | Top-tier open model, Spanish supported, zero-shot voice cloning, **MIT** license (commercial use OK). Alternatives rejected for license: Fish Speech/OpenAudio S1-mini (CC BY-NC-SA weights), XTTS-v2 (non-commercial, unmaintained), F5-TTS (CC BY-NC base). Kokoro is MIT but has a single Spanish voice of lower naturalness. |
| D2 | Run locally on GPU (RTX 3080 Ti, 12 GB) in an isolated venv with Python 3.11 + CUDA torch | `chatterbox-tts` pins `torch==2.6.0` for Python < 3.14; default PyPI torch on Windows is CPU-only, so torch comes from the CUDA 12.4 index first. |
| D3 | Venv outside the repo at `~/.reeldna/tts/chatterbox` | Keeps the repo clean; short path avoids Windows MAX_PATH errors seen with deep folders (HyperFrames snapshot failed on a long path in run-01). |
| D4 | Accent comes from a **reference voice** (10–20 s clip) via cloning; only voices with consent | Without a reference the model uses its built-in voice (not Latin American). Never clone third-party voices without consent. |
| D5 | Audio-first: generate narration, measure word timings, then retime the animation | Same rule as `SKILL.md` Phase 4. |
| D6 | Outputs carry Chatterbox's built-in **Perth** imperceptible watermark | Ships with the package (`resemble-perth`); keeps generated speech identifiable. Left on. |

## Timeline

### 1. Environment check — 2026-11-30

- GPU: NVIDIA GeForce RTX 3080 Ti, 12 GB, driver 621.24.
- Python available: 3.13.5 (default), 3.11.9 (used for the venv).
- Disk: 47 GB free on D:, 94 GB on C:.
- `chatterbox-tts` latest: 0.1.7 (requires Python ≥ 3.10; pins torch/torchaudio 2.6.0, transformers 5.2.0).

### 2. Install — done

```bash
python3.11 -m venv ~/.reeldna/tts/chatterbox
~/.reeldna/tts/chatterbox/Scripts/python -m pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu124
~/.reeldna/tts/chatterbox/Scripts/python -m pip install chatterbox-tts==0.1.7
```

Verified: `torch 2.6.0+cu124`, `cuda True`, `NVIDIA GeForce RTX 3080 Ti`; `from chatterbox.mtl_tts import ChatterboxMultilingualTTS` imports. First generation downloads the model weights from Hugging Face (one time). Model load: ~15–16 s on GPU.

API used: `ChatterboxMultilingualTTS.generate(text, language_id, audio_prompt_path=None, exaggeration=0.5, cfg_weight=0.5, temperature=0.8, repetition_penalty=2.0, min_p=0.05, top_p=1.0)`; output sample rate `model.sr`.

### 3. First test — FAILED (runaway generation)

Default voice, `language_id="es"`, temperature 0.8, three lines. Verified by transcribing with Whisper large-v3 in Spanish (`npx hyperframes transcribe <wav> -e whisper -m large-v3 -l es`). **Note:** HyperFrames' default transcriber model is `small.en` (English only); it hallucinated English text on Spanish audio and must not be used for Spanish QA.

| Line | Expected | Got | Transcript |
|---|---|---|---|
| "Me pasaste tres reels. Leí su ADN." | ~3 s | 8.84 s | correct start, then invented babble after "ADN" |
| "No sus palabras, no sus caras. Solo el ritmo." | ~3 s | 4.48 s (2.74 s speech + silence) | exact |
| "Con un contrato de estilo, escribí un reel nuevo." | ~3.5 s | 11.72 s | correct start, then 10 s of invented phrases |

Finding: Chatterbox (autoregressive) can **fail to stop** and keep generating invented speech after the text, especially around acronyms. A duration check alone catches it; a transcript check confirms it.

### 4. Quality gate — PASSED

Changes in [`gen_voice.py`](gen_voice.py):

1. **Duration gate:** expected = words / 2.8 + 0.6 s; a take longer than 1.5× expected is rejected and regenerated with the next seed (up to 6 tries).
2. **Silence trim:** leading/trailing audio under −45 dBFS removed, 120 ms tail kept.
3. **Temperature 0.7** (was 0.8): fewer runaway takes.
4. **Acronyms spelled as Spanish letter names** in the spoken text (`say`), on-screen text unchanged.

| Line (spoken form) | Duration | Tries | Transcript (Whisper large-v3, es) |
|---|---|---|---|
| "Me pasaste tres reels. Yo leí su a de ene." | 2.74 s | 1 | "Me pasaste tres reels. Yo leí su ADN." ✅ |
| "No sus palabras, no sus caras. Solo el ritmo." | 2.85 s | 1 | exact ✅ |
| "Con un contrato de estilo, escribí un reel nuevo." | 4.13 s | 1 | exact ✅ |

Acronym experiment for "ADN": `"A, D, N"` → heard "Le hizo a DN" ❌; `"ADN"` → "adén, e haz" ❌; `"a de ene"` → "ADN" ✅; rewording to "código genético" ✅ but longer (4.5 s). **Rule: write acronyms as their spoken letter names** ("a de ene", "i a").

Speed: ~1.5–2.5 s of generation per second of audio on the RTX 3080 Ti after model load.

Demo of this round was superseded by step 5.

### 5. Naturalness round + English + transcript gate — PASSED

Request: more natural delivery, Latin American Spanish **and** English.

**Transcript gate built into the generator.** Every take is transcribed (Whisper large-v3, per language); coverage of the on-screen words must be ≥ 0.85, and any invented words after the last matched word are cut. Whisper sometimes glues an invented word onto a real one ("ritmo.¿Cientos?"), so glued tokens get proportional sub-spans before cutting. Verified: the final take ends exactly on "solo el ritmo."

**Pronunciation rules learned (spoken form ≠ on-screen text):**

| Language | Written | Problem heard | Spoken form | Result |
|---|---|---|---|---|
| es | ADN | "adén, e haz" | `a de ene` | ✅ "ADN" |
| es | reels | "VLs", "revs", "redes", "ris" | reword to **"videos"** | ✅ exact, more natural for Latin American audiences |
| en | DNA | "DA", "dia" | `D. N. A.` | ✅ "DNA" |

**Settings compared** (default voice, same text, all takes 100% coverage after the gate):

| Set | exaggeration | cfg_weight | temperature | es | en |
|---|---|---|---|---|---|
| A (balanced) | 0.5 | 0.5 | 0.7 | 5.10 s | 5.50 s |
| B (calm, slower) | 0.35 | 0.3 | 0.7 | 5.49 s (tail cut) | 5.84 s |
| C (expressive) | 0.7 | 0.3 | 0.8 | 6.80 s | 5.84 s |

Comparison file: [`comparativa_ES_EN.wav`](comparativa_ES_EN.wav) — order: ES A, ES B, ES C, then EN A, EN B, EN C (pauses between takes, −16 LUFS).

**Accent limit (important):** the built-in voice is not Latin American in Spanish. No open local model with commercial license ships natural Latin American preset voices; accent and timbre come from a **reference clip** (zero-shot cloning). English with the built-in voice is native.

### 6. Decision by ear (Nahuel, 2026-11-30)

| Language | Preset | exaggeration | cfg_weight | temperature |
|---|---|---|---|---|
| es (Latin American) | **B, calm** | 0.35 | 0.3 | 0.7 |
| en | **C, expressive** | 0.7 | 0.3 | 0.8 |

### 7. Full narration of run-01 (ES + EN) — DONE

**Scripts** ([es](run01_script.es.json), [en](run01_script.en.json)): 7 lines, one per scene group, said in full sentences (more natural prosody than fragments). The narration says the on-screen ideas, not the on-screen words verbatim.

**Generation issues found and fixed (all now in [`gen_voice.py`](gen_voice.py)):**

| Issue | Example | Fix |
|---|---|---|
| Mispronunciation passed at 0.85 coverage | ES "tres **lideos**" | min coverage raised to **0.95** |
| Short lines rejected 6/6 by the duration gate | EN "All in one contract." | transcript gate runs **first** (cuts invented tails), duration judged after, floor 2.5 s |
| Comma-separated spelling sounds like questions | ES "¿Real? ¿DNA? ¿Cualquier estilo?" | don't spell the brand in Spanish; the closing line drops it (it is on screen) |
| Tail cut removed a real word | EN "I read their **d-**" (Whisper wrote "DNAA") | cut only when the **whole** target text was heard |
| Invented tail survived | EN "…DNAA, **eight**" | **fuzzy word match** (≥ 0.75 similarity) maps "DNAA" → "DNA" before cutting |
| Regenerating one line overwrote the report | — | `--merge` updates `report.json` per line |

New field `check` in the script: the text the transcript must contain when the spoken form differs from the screen ("video nuevo" vs "reel nuevo").

**Retiming ([`make_voiced.py`](make_voiced.py)):** audio-first. Each scene starts with its line; the hook slam lands on the keyword's word timestamp ("leí" at +1.78 s / "read" at +1.61 s); 0.35 s between lines, 0.25 s lead, 1.6 s tail; minimum scene lengths keep every animation intact; glitch exits move with the new scene ends; SFX ducked to ~0.55× under the voice; riser re-aimed at the lockup. HUD labels switch to black while the accent card is held (contrast went from 1.08:1 to passing). Timings: [es](run01_timing.es.json), [en](run01_timing.en.json).

**Results** (`examples/run-01/final.{es,en}.voz.mp4`):

| | ES (preset B) | EN (preset C) |
|---|---|---|
| Duration | 24.7 s | 22.8 s |
| Format | 1080×1920, 30 fps | 1080×1920, 30 fps |
| `hyperframes check` | 0 errors, 0 warnings | 0 errors, 0 warnings |
| Loudness / peak | −16.6 LUFS / −1.5 dBFS | −16.1 LUFS / −1.6 dBFS |
| Hook cut density | 0.67/s ✅ | 0.67/s ✅ |
| Overall cut density | **0.36/s** ⚠️ (spec 0.60 ±25%) | **0.40/s** ⚠️ |
| Full-mix transcript | every line exact | every line exact |

**Cut-density trade-off:** the voice stretched the reel from 15 s to 22–25 s with the same 9 cuts, so overall density fell below the spec.

### 8. Keyword flashes — density restored (decision: Nahuel, "sumar flashes")

`make_voiced.py` now adds three full-frame, 3-frame (0.1 s) flashes on spoken keywords, alternating accent `#E8643A` and paper `#F4F1E8`, each placed on the keyword's word timestamp. They live in the HUD composition (top layer), so scenes are untouched. Each flash adds 2 cuts.

| | Keywords (time) | Cuts | Overall density | Hook | Loudness / peak |
|---|---|---|---|---|---|
| ES | gramática 6.86 s · nuevo 16.31 s · agente 19.30 s | 9 → **15** | 0.36 → **0.61/s** ✅ | 0.67/s ✅ | −16.6 LUFS / −1.5 dBFS |
| EN | grammar 8.48 s · new 14.62 s · agent 16.83 s | 9 → **15** | 0.40 → **0.66/s** ✅ | 0.67/s ✅ | −16.1 LUFS / −1.6 dBFS |

Both within spec (0.60 ±25%). `hyperframes check`: 0 errors, 0 warnings. Frames inspected: flashes read as intentional cuts, same grammar as the references.

**Rule for the system:** when narration lengthens a reel, keep overall cut density by adding full-frame flashes on spoken keywords (count = ceil((target_density × new_duration − current_cuts) / 2)).

### 9. Flashes rejected → typographic insert cards (decision: Nahuel, "más de alto estilo")

Plain color flashes read as cheap. Replaced with **typographic insert cards**, the gesture that makes the references feel premium ("BORN.", "INTENT."): for 0.4 s the spoken keyword fills the frame in League Gothic (230–300 px) with a mono caption, entering with a short punch-in (`scale 1.16 → 1`, `scaleX 1.24 → 1`, 0.32 s, `expo.out`), then a hard cut out. Still a full-frame change, so density is preserved.

| Card | ES | EN | Background / word |
|---|---|---|---|
| 1 | GRAMÁTICA. · *01 — cortes · tipografía · color* | GRAMMAR. · *01 — cuts · type · color* | accent / black |
| 2 | NUEVO. · *02 — 1080×1920 · 30 fps* | NEW. | paper / accent |
| 3 | AGENTE. · *03 — codex · cursor · gemini · claude* | AGENT. | accent / black |

Stills: [`insert_cards_es.jpg`](insert_cards_es.jpg).

Lint lessons: animating `letterSpacing` fails HyperFrames lint (`gsap_non_transform_motion`), so use `scaleX`. The opaque card triggers `content_overlap` against the scene text underneath, so mark it `data-layout-allow-overlap`.

| | Cuts | Density | Hook | check |
|---|---|---|---|---|
| ES | 15 | 0.61/s ✅ | 0.67/s ✅ | 0 errors, 0 warnings |
| EN | 14 | 0.61/s ✅ | 0.67/s ✅ | 0 errors, 0 warnings |

**Rule for the system:** to recover density in a narrated reel, prefer typographic insert cards of the spoken keyword over plain color flashes.

### 10. Next

- Listening review of both narrated videos (naturalness, pacing, mix).
- Reference voices (consented) for a Latin American Spanish accent.
- Fold the pipeline into `SKILL.md` (Phase 4) and ship `gen_voice.py` + `make_voiced.py` as tools.
