# Run 02 — an engraving reel, from one specific reference

<p align="center">
  <a href="final.en.mp4"><img src="render-sheet.png" alt="Frames from run-02: the ring framing an engraved eye, a full-bleed Dürer skull, word morphs, a contact sheet, measured engravings, the 3D mark, Rodin hands, a double helix over engravings, the ReelDNA lockup" width="100%"></a>
  <br><sub><a href="final.en.mp4">final.en.mp4</a> · <a href="final.es.mp4">final.es.mp4</a> · 1080×1920 · 60 fps · ~22 s narrated · light mode · narrator + music + SFX</sub>
</p>

**Brief:** make a ReelDNA reel by copying the *style* of one specific Prompt Motion piece, using the repo's own resources (mark, palette, type), in English and Spanish.

| | |
|---|---|
| Date | 2026-11-30 |
| Agent | Claude Code (Opus 5.5), following `skills/reeldna/SKILL.md` |
| Reference | [Engraving-style Claude ad](https://prompt-motion.com/lexnlin-038035) by lexnlin (1 reference, by request) |
| Production mode | 100% HTML motion graphics + public-domain images |
| Engine | HyperFrames v0.8.162, rendered at 60 fps like the reference |

## Phase 2 — What was measured in the reference

1080×1920, 60 fps, 14.5 s. Hard cuts (scene > 0.3): 9 → **0.62/s**, hook **0.67/s**. Motion changes (scene > 0.15): **3.72/s**: its pace comes from continuous motion and morphs more than from cuts.

Grammar read from a 5 fps contact sheet: white ground; B&W engravings and sculpture cut-outs with one painted accent (dot or stroke); a dot that travels between shots; circles framing images; lowercase word morphs with a coloured punctuation mark; ruled lines; a grid of many images; measurement marks; a line drawn over a fast image sequence; a black flash; the brand mark built from construction lines, spun in 3D, then the lockup.

## What we borrowed vs. what is ours

| Borrowed (structure) | Ours (design and content) |
|---|---|
| Light ground, engravings with a painted accent | ReelDNA paper `#F2F4F8`, ink `#0B0D12`, helix greens (`#10BA7E` paint, `#0D9163` lines), violet second accent |
| Dot/circle through-line | The **ring of the ReelDNA mark** and its helix dot |
| Word morphs with coloured punctuation | Bricolage Grotesque; our own words (below), cascading letter morphs |
| Line drawn over an image sequence | A **double helix** drawn over the images, the dot riding the strand |
| Construction lines → 3D mark → lockup | The ReelDNA mark, built and extruded in 3D, ending on the ReelDNA lockup |
| — | Our own images: 25 CC0 engravings, drawings and sculptures from The Met (none from the reference) |

No footage, frames, images, audio, copy or logo from the reference is used.

## Words

| Beat | English | Spanish |
|---|---|---|
| Question → answer | copy? → decode. | ¿copiar? → descifrar. |
| Style becomes a skill | style → skıll (accent dot on the i) | estilo → skıll |
| Close | Any style. → Any agent. | Cualquier estilo. → Cualquier agente. |
| Tagline | any style. any agent. | cualquier estilo. cualquier agente. |

## Iterations (parity audit + feedback)

| Version | Hard cuts | Hook | Motion changes | What changed |
|---|---|---|---|---|
| Reference | 0.62/s | 0.67/s | 3.72/s | — |
| v1 | 0.55/s | **0.00/s** ❌ | 0.90/s | first build |
| v2 | 0.62/s | 0.00/s ❌ | 1.17/s | larger ring, more images |
| v3 | 0.76/s ✅ | 0.67/s ✅ | 1.38/s | full-bleed burst in the ring; 4 measured shots |
| **v4 (final)** | **1.38/s** | **1.33/s** | **2.07/s** | feedback "more frantic": 6 images in the ring, 6 pops around the words, full-bleed engravings between the hands, 10 images under the helix; music; new engravings and text |

v4 deliberately trades cut parity for pace (requested), so it cuts harder than the reference. The reference's pace comes from continuous motion; closing the remaining motion gap (2.07 vs 3.72/s) would mean more zooms and morphs rather than more cuts.

## Bugs found and fixed on the way

- **Draw-on strokes popped instead of drawing.** GSAP rounds `strokeDashoffset` to whole pixels, so with `pathLength="1"` a stroke jumped from hidden to full at 50%. Fix: `pathLength="1000"` and offsets 1000 → 0. The same pattern exists in the original trailer (`demo/film`).
- **`vector-effect: non-scaling-stroke`** also broke `pathLength` dashing; removed (the SVG viewBox already matches the frame).
- **Letter-swap morphs garbled words of different widths** ("style." → "agerıt"). Fix: two complete words layered, old letters fold out and new letters unfold in.
- Lint lessons: declare `opacity` in the *to*-vars of anything revealed from hidden; never mix a CSS `transform` with a GSAP transform tween.

## Official narrator

Both versions are narrated with the official ReelDNA voice presets (local **Chatterbox Multilingual**, MIT): English preset **C (expressive)**, Spanish preset **B (calm)**. One clear line per part of the film:

| Part | English | Spanish |
|---|---|---|
| Ring of images | Every reel has a DNA. | Todo reel tiene un ADN. |
| copy? → decode. | Don't copy it. Decode it. | No lo copies. Descífralo. |
| Pen stroke + contact sheet | ReelDNA studies every frame, | ReelDNA estudia cada cuadro, |
| Measured shots | measures every cut, | mide cada corte, |
| style → skıll | and turns the style into a skill. | y convierte el estilo en una skill. |
| Construction + 3D mark | Build it once, | Lo creás una vez, |
| Hands + helix over engravings | reuse it in every new video. | y lo usás en cada video nuevo. |
| Black flash + Any agent | Any style. Any agent. | Cualquier estilo. Cualquier agente. |
| Mark + lockup | ReelDNA. | ReelDNA. |

**How the voice was chosen (no human listening in the loop):** 8–12 takes per line; each take scored with torchaudio's reference-free **SQUIM** estimator (PESQ + SI-SDR) and the best ones checked by a strict Whisper large-v3 transcript (every word, in order, nothing extra; invented tails cut). Chosen takes score PESQ 3.6–4.25. The brand is always the same English "Reel DNA" take (also spliced into the Spanish line), because Spanish synthesis mispronounced it ("Reeldona"). Tool: [`docs/voiceover/gen_voice_pro.py`](../../docs/voiceover/gen_voice_pro.py).

**Audio-first retiming:** nine natural lines need ~16 s of speech, more than the 14.5 s cut, so the film is retimed to the voice. Each line owns a group of scenes; a group lasts max(original length, line + breath) and its scenes are **time-stretched**, not frozen (each scene timeline plays through a proxy tween). SFX are remapped through the same time warp; the riser re-aims at the lockup. Result: every line starts with its scene, and the narrated cut runs 22.0 s (EN) / 21.8 s (ES). Placements: [`narration.en.json`](narration.en.json), [`narration.es.json`](narration.es.json).

**Verification:** every clip re-checked alone by transcript; the Spanish full mix transcribes word-perfect. The English full mix and voice-only stem show two stray syllables at line boundaries that do not exist in the clips themselves (each ends on its last word, no breath tail): a Whisper artefact on long sequences. Nobody has listened to the final mix yet.

## Audio

- **Music:** generated locally with **MusicGen medium** ([`tools/gen_music.py`](tools/gen_music.py)), 3 takes; take 1 chosen for the strongest pulse (121 BPM, measured with librosa). Placed at +0.15 s so beats land on the main cuts, including the logo hit at 13.0 s. **MusicGen weights are CC-BY-NC 4.0: fine for this repo and demos, not for paid advertising.** The `.wav` is not committed.
- **SFX:** HyperFrames' offline library (Pixabay Content License), not committed; restore as in [`demo/film/assets/sfx/CREDITS.md`](../../demo/film/assets/sfx/CREDITS.md).
- Final mix with narrator: −15.8 LUFS (EN) / −16.6 LUFS (ES), peak −1.6 / −1.5 dBFS. Music regenerated at 24 s (same prompt and seed) to cover the longer cut.

## Files

| Path | What |
|---|---|
| `final.en.mp4`, `final.es.mp4` | Narrated renders (H.264, CRF 25 for the repo) |
| `narration.en.json`, `narration.es.json` | Narration lines, files and start times |
| `composition/` | Editable HyperFrames project (EN) with the 25 images and fonts |
| `composition.es/` | Spanish project (shares `composition/assets`; see its `assets/README.md`) |
| `tools/build_run02.py` | Generator for both languages: `python build_run02.py en` / `es` (expects a `motion/` workspace next to it) |
| `tools/fetch_met.py` | CC0 image search and download (The Met Open Access API), with attribution ledger |
| `image_credits.json` | Full credits for every image |

## Image credits (all CC0, The Met Open Access)

| Name | Work | Artist | Date |
|---|---|---|---|
| `eye` | [Two eyes and two heads](https://www.metmuseum.org/art/collection/search/360713) | Wenceslaus Hollar | 1644–52 |
| `durer_skull` | [Coat of Arms with a Skull](https://www.metmuseum.org/art/collection/search/336220) | Albrecht Dürer | 1503 |
| `durer_adam` | [Adam and Eve](https://www.metmuseum.org/art/collection/search/336222) | Albrecht Dürer | 1504 |
| `durer_erasmus` | [Erasmus of Rotterdam](https://www.metmuseum.org/art/collection/search/336231) | Albrecht Dürer | 1526 |
| `durer_horse` | [The Great Horse](https://www.metmuseum.org/art/collection/search/391144) | Albrecht Dürer | 1505 |
| `geometria` | [Geometria, from "The Seven Liberal Arts"](https://www.metmuseum.org/art/collection/search/416157) | Sebald Beham |  |
| `head_chalk` | [Study of a Man's Head](https://www.metmuseum.org/art/collection/search/336571) | Jacopo da Pontormo (Jacopo Carucci) | 1520–25 |
| `head_old` | [Study of a Head](https://www.metmuseum.org/art/collection/search/337609) | Alphonse Legros | 1837–1911 |
| `hands_pen` | [Study of Two Hands](https://www.metmuseum.org/art/collection/search/785409) | Jacob de Wit | ca. 1720–50 |
| `anat` | [Anatomical Studies of a Leg (recto); Study of a Leg (verso)](https://www.metmuseum.org/art/collection/search/340787) | Michelangelo Buonarroti | 1475–1564 |
| `eyes_study` | [Studies of a Young Woman](https://www.metmuseum.org/art/collection/search/460057) | Adolph Menzel | 1870 or 1879 |
| `bust_a` | [Marble portrait bust of a man](https://www.metmuseum.org/art/collection/search/248118) | Unknown | mid–3rd century CE |
| `bust_b` | [Marble bust of a youth](https://www.metmuseum.org/art/collection/search/250675) | Unknown | ca. 140 CE |
| `hand_plaster_a` | [Study of a Hand](https://www.metmuseum.org/art/collection/search/191852) | Auguste Rodin | modeled ca. 1885, cast before 1912 |
| `hand_plaster_b` | [Study of a hand](https://www.metmuseum.org/art/collection/search/191861) | Auguste Rodin | last quarter 19th–early 20th century |
| `hand_plaster_c` | [Study of a hand](https://www.metmuseum.org/art/collection/search/191862) | Auguste Rodin | 20th century |
| `bird` | [Bird, Perhaps an Egret, Seen in Profile with One Wing Lifted](https://www.metmuseum.org/art/collection/search/338624) | Count Giorgio Durante (Duranti) | 1685–1755 |
| `clockwork` | [New Inventions of Modern Times [Nova Reperta], The Invention of the…](https://www.metmuseum.org/art/collection/search/659694) | Jan Collaert I | ca. 1600 |
| `gears` | [New Inventions of Modern Times [Nova Reperta], The Invention of the…](https://www.metmuseum.org/art/collection/search/659728) | Jan Collaert I | ca. 1600 |
| `moon` | [The Moon in its Final Quarter](https://www.metmuseum.org/art/collection/search/359769) | Claude Mellan | 1635 |
| `lantern_proj` | [A Magic Lantern](https://www.metmuseum.org/art/collection/search/739379) | Henri Merke | January 30, 1799 |
| `lantern_girl` | [The Magic Lantern](https://www.metmuseum.org/art/collection/search/398287) | Anne Claude Philippe de Tubières, comte de Caylus | 1737 |
| `time` | [Time](https://www.metmuseum.org/art/collection/search/370511) | Enea Vico | ca. 1545–50 |
| `telescope_man` | [Sidrophel Examining the Kite Through His Telescope (Seventeen Small…](https://www.metmuseum.org/art/collection/search/396555) | William Hogarth | 1721–26 |
| `runner` | [Male Figure Running (recto); Three Pen Studies of Male Heads (verso)](https://www.metmuseum.org/art/collection/search/338852) | Micco Spadaro (Domenico Gargiulo) | 1609/10–?1675 |

Responsible use: the reference was downloaded only for local analysis and is not in this repository.
