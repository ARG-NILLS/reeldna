---
name: terminal-confession-kinetic
description: Makes a 15-second vertical (1080x1920, 30 fps) kinetic-type reel in the "terminal confession" style from a new script — near-black frame, mono HUD, typed machine lines with a block cursor, slammed condensed statements with one warm accent, an italic serif counterpoint, and full-frame flash cuts. Use when the user asks for a reel "in the terminal confession style", "like ReelDNA run 01", or a new video from a script in this style.
---

# Terminal-confession kinetic reel

A style packaged by ReelDNA (Phase 7) after a validated run on three reference reels. The style contract is `style_spec.json` next to this file; `build_composition.py` turns it plus your copy into a HyperFrames project. Reply in the user's language.

## Inputs

- A script of **8 beats** (see "Beats"). If the user gives free text, split it into these beats and show them the split before building.
- Optional: a project label for the HUD (default `reeldna · run 01`) and a closing URL.

## Beats (copy lives in the `scenes` list of `build_composition.py`)

| # | Time | Beat | Copy shape |
|---|---|---|---|
| 1 | 0.0–1.1 s | hook | one lowercase mono line, ≤ 14 characters, typed |
| 2 | 1.1–2.6 s | slam | two-line statement, ≤ 12 characters per line, second line ends with a period (accent) |
| 3 | 2.6–4.6 s | counterpoint | two short italic serif lines + one mono line |
| 4 | 4.6–6.6 s | proof | one typed mono line (≤ 22 chars), then a two-line statement on an inverted paper frame |
| 5 | 6.6–7.1 s | flash | full-bleed accent frame, two-word statement + mono label |
| 6 | 7.1–9.8 s | turn | serif lead-in + two-line statement |
| 7 | 9.8–12.2 s | action | mono label + typed command or URL (≤ 34 chars) + serif line |
| 8 | 12.2–15 s | lockup | two-line name (second line accent) + serif tagline + mono URL |

Keep the cut grammar: the full-frame flashes and the paper inversion are what give the measured 0.60 cuts/s and 0.67 cuts/s in the hook. Do not remove them; change the copy, not the structure.

## Procedure

1. Create the workspace: `mkdir -p motion/analysis motion/output` and copy `style_spec.json` into `motion/analysis/`.
2. `cd motion && npx hyperframes init composition --non-interactive --example blank --resolution portrait`.
3. Resolve the SFX into the composition (offline, no account):
   ```bash
   cd composition
   for i in "keyboard typing ticks" "heavy impact hit" "glitch digital burst" "riser build up" "fast whoosh transition"; do
     npx hyperframes media-use resolve --type sfx --intent "$i" --project . --local-only
   done
   ```
   Check `.media/index.md`: the order must be typing, impact, glitch, riser (about 10 s), whoosh as `sfx_001`…`sfx_005`. If it differs, fix the `sfx` list in the script.
4. Copy `build_composition.py` into the project, edit the copy in `scenes`, and run `python build_composition.py motion`.
5. `cd motion/composition && npx hyperframes check` — zero errors. Then `npx hyperframes snapshot --at 0.8,1.6,3.8,5.9,6.8,8.6,10.5,14` and look at every frame.
6. Render from `motion/`: `npx hyperframes render composition --output output/final.mp4`.
7. Parity audit before delivering:
   - `ffprobe`: 1080x1920, 30 fps, 15.0 s.
   - `ffmpeg -i output/final.mp4 -vf "select='gt(scene,0.3)',showinfo" -an -f null -` → about 9 cuts (0.60/s ±25%), 2 of them before 3.0 s.
   - Loudness peak below 0 dBFS (`ffmpeg -i output/final.mp4 -af ebur128=peak=true -f null -`).
   - No cut-off text in the snapshots.

## Rules

- Original copy only. This style came from analyzing structure; never reuse lines, names or visuals from the original references.
- One accent colour (`#E8643A`) for one emphasis per frame.
- Fonts are HyperFrames built-ins (League Gothic, Playfair Display, JetBrains Mono); no downloads needed.
