# Changelog

## 0.11.0 — 2026-12-21

- Apply [Humanizer 5.0.2](skills/reeldna/references/humanizer/spoken.md) automatically to new scripts, opening variants and authorized rewrites before timing or recording. Include the complete guide, upstream editing exercises and [MIT notice](skills/reeldna/references/humanizer/LICENSE).
- Preserve approved copy and existing frame plans. Support regional speech, including Rioplatense Spanish, with a separate spoken editing guide.
- Compare local drafts for changes to figures, quotes, links and required phrases. Keep draft text out of the report.

## 0.10.0 — 2026-12-21

- Preserve approved copy, timecodes and local design overrides when preparing a new cut.
- Simplify the bilingual gallery and verify each linked example against its captions and render audit.
- Test the installer and the production workflow from a fresh directory.

## 0.9.0 — 2026-12-21

- ReelDNA automatically uses [Visual Craft Workflow](skills/reeldna/references/routing.md#visual-craft-workflow) when installed for composition, motion and pilot review.
- The planner reports local availability and selects review frames from approved shot boundaries and anchors. The direction CLI adds visual guidance to `MOTION.md` without duplicating timing data.
- Existing briefs work unchanged. Set `routing.visual_craft` to false to skip discovery. The standalone package contains only ReelDNA.

## 0.8.0 — 2026-12-21

- Match script beats to historical CC0 works using a public vocabulary. Keep a local rights record and reuse verified images offline.
- Animate four editorial treatments with private type, palette and logo settings. Export a vertical MP4 with an optional timed mix.
- [Read the workflow](skills/reeldna/references/archive.md) and use the local-only planner before retrieval.

## 0.7.0 — 2026-12-21

- The direction CLI writes a [tool plan](skills/reeldna/references/routing.md) for each brief. It honors existing engines and reports missing dependencies and fallback options.
- Check SRT timing offline. Compare text against existing transcripts or explicitly supplied local Whisper weights. Review pronunciation flags without rewriting the source.
- Explore [EN FIN. and Firma](examples/showcase/), with bilingual voice variants, briefs, captions and file-bound audits.
- Fresh installations exercise the planner and caption checker. Upgrade the complete skill directory together.

## 0.6.0 — 2026-12-21

- Explore [Mika and the two Story openings](examples/megaphone/). Download the Spanish campaign, editable sound, captions and ProRes masters from the release.
- Build interactive scenes with Three.js, WebGPU, WebGL 2 fallback and a TSL shader. Export the character and megaphone as self-contained animated GLBs.
- Regenerate a deterministic 220-particle preset with optional C++17 tooling. CI now compiles the generator, checks its output and bundles both scenes.
- Rebuilt the Collection 01 audits using the LF specifications stored in Git. The original MP4 downloads are unchanged. Regression tests check the published specification hashes.

## 0.5.0 — 2026-12-21

- Analyze one authorized reference or a coherent set of three. Keep measured observations separate from original creative targets. The migration tool preserves existing style profiles.
- Compare three openings against a shared body, map shots to audio frames and prepare a six-second pilot. Four independent review roles track findings and invalidate decisions when inputs change.
- Build an editable five-beat HyperFrames composition in Spanish or English. The SVG path includes two OFL fonts. An optional Sculta and Three.js example bakes 90 transparent frames for a spatial demonstration.
- Check the actual MP4, language, timing and local assets. Claude Code hooks distinguish drafts, pending pilots and deliveries. A changed asset or render requires a fresh audit.
- Explore the new [collection](examples/collection/) and its editable sources. The [installation guide](docs/INSTALL.md) covers the dependencies and the upgrade from 0.4.x.

## 0.4.1 — 2026-11-30 (beta)

- **Run 02 official narration, rebuilt.** New scene-by-scene script (EN + ES), one clear line per part of the reel.
- **Pro take selection** ([docs/voiceover/gen_voice_pro.py](docs/voiceover/gen_voice_pro.py)): 8–12 Chatterbox takes per line, ranked by reference-free speech quality (torchaudio SQUIM: PESQ + SI-SDR), then gated by a strict Whisper large-v3 transcript check (every word in order, nothing invented; runaway tails cut).
- **Audio-first retiming:** each line owns its scenes; a scene group stretches to fit its line (motion slows through a proxy tween, never freezes) and sound effects follow the warp.
- Brand name always uses the same English take, also inside the Spanish lines.
- Music regenerated at 24 s with the same prompt and seed; mixes at −15.8 / −16.6 LUFS.

## 0.4.0 — 2026-11-30 (beta)

- **Run 02 narrated** with the official ReelDNA voices (Chatterbox, EN preset C, ES preset B), each line on its scene, music ducked; every clip verified alone by transcript.
- Trailer (EN + ES) re-rendered with the draw-on fix: the mark's ring and strands now draw progressively instead of popping.
- **Run 02** ([examples/run-02](examples/run-02/README.md)): an engraving reel built from one specific reference's style, in English and Spanish, 60 fps, with 25 CC0 images from The Met, local MusicGen music (CC-BY-NC) and editable sources. Four parity-audited iterations.
- **Local narrator research** ([docs/voiceover](docs/voiceover/LOG.md)): Chatterbox Multilingual (MIT) on GPU, quality gate (duration + transcript + fuzzy tail cut), retimer that fits scenes to the voice, per-language presets; documented for folding into the skill.
- Draw-on lesson: GSAP rounds `strokeDashoffset`, so `pathLength="1"` strokes pop at 50%; use `pathLength="1000"`.
- Spanish (Latin American) versions of both videos: `assets/demo/reeldna-trailer.es.mp4` (source `demo/film-es/`) and `examples/run-01/final.es.mp4` (source `examples/run-01/composition.es/`). Same timing, cuts and audio as the originals.

## 0.3.0 — 2026-11-30 (beta)

- **First end-to-end run on three real references** ([examples/run-01](examples/run-01/README.md)): measured decomposition, both gates exercised, parity audit caught a cut-density mismatch and one iteration fixed it, style packaged as the `terminal-confession-kinetic` skill and reused in a fresh workspace.
- Credits: the trailer is stated as original work, inspired by a public prompt in the Prompt Motion library.
- SKILL.md Phase 1 suggests where to find references (own reels, Pinterest, Prompt Motion).
- BRAND: documents the origin of `reference/logo-concepts.png` (concept board supplied by the project owner).

## 0.2.1 — 2026-11-30 (beta)

- **Agent-agnostic positioning.** ReelDNA is documented as an open Agent Skill for any AI agent. Primary install is `npx skills add ARG-NILLS/reeldna` (verified for Codex, Cursor, Gemini CLI, GitHub Copilot, Antigravity, Windsurf and Claude Code; 70+ agents supported by the installer). The Claude Code plugin is the option that adds enforced gates.
- `SKILL.md` no longer assumes Claude Code: gates are the agent's own discipline everywhere, enforced by hooks where supported; Phase 7 packaging works with any agent's skills folder or `npx skills`.
- Banner and social preview: "a reel's editing style into a reusable skill for any AI agent", chip "Any AI agent".
- INSTALL and COMPATIBILITY rewritten per agent, with a section on porting the gates.

## 0.2.0 — 2026-11-30 (beta)

Driven by an Elephant-Goldfish review (4 fresh-context reviewers).

- **Claude Code plugin:** install with `claude plugin marketplace add ARG-NILLS/reeldna` + `claude plugin install reeldna@reeldna`. Hooks are wired by `hooks/hooks.json`; no `settings.json` edit needed.
- **Hooks only act in a ReelDNA workspace** (`motion/` or a `.reeldna` marker). Before, any project with `assets/` or `composition/` triggered them.
- **Stop gate** fires only once `composition/index.html` exists (it used to block from the empty scaffold on). Without ffprobe it now checks the MP4 header instead of accepting any file.
- **Compose gate** checks only the target path (it used to grep the whole tool input, including file content) and also covers `MultiEdit` and `NotebookEdit`.
- `install.sh` prints the snippet with the real install path (honors `CLAUDE_HOME`).
- Hermes guard is advisory (it blocked every tool, including writing the spec). OpenClaw manifest lists only the event it handles.
- **SKILL.md in English**, with a responsible-use section, measured spec fields (`resolution`, cut density via scene detection), `npx hyperframes` commands verified against v0.8, a concrete Phase 7 packaging recipe, and Phase 1 no longer creating `composition/`.
- `tests/hooks.test.sh` (19 cases) and GitHub Actions CI (ShellCheck, JSON, tests, installer smoke test).
- `SECURITY.md`, `CODE_OF_CONDUCT.md`, PR template. Docs rewritten: README (plugin install, scope, honest demo caption), INSTALL (no stale inline copies), COMPATIBILITY (corrected claims).
- Removed HyperFrames boilerplate (`demo/film/AGENTS.md`, `CLAUDE.md`).
- Re-audit follow-ups: compose gate guards only the workspace's `composition/` and requires the spec's core keys; spec gains `production_mode`; Phase 5 uses `hyperframes init --non-interactive --resolution`; README adds a 5-minute path, the plugin slash name, telemetry and takedown notes, and no longer claims the gates are unskippable.

## 0.1.1 — 2026-11-30 (beta)

- Fixed: the slash command is `/reeldna` (docs said `/reverse-video`, which does not exist).
- Hooks now install to `~/.claude/hooks/reeldna/` (was `reverse-video/`). If you installed 0.1.0, update the paths in your `settings.json`.
- Shell scripts are committed as executable (needed by the Hermes hook).
- Status badge uses the brand `gate` color `#F5A524`.

## 0.1.0 — 2026-11-29 (beta)

- Renamed from `reverse-video-motion-studio` to **ReelDNA**.
- Claude Code hooks rewritten with the real nested schema; they now block with `exit 2`.
- New gates: compose-requires-style-spec, final.mp4 validation via `ffprobe`, loop-safe Stop hook.
- `SKILL.md` frontmatter reduced to supported fields (`name`, `description`).
- Paths unified under `./motion/`; hooks auto-detect it.
- Hermes and OpenClaw hooks kept as experimental (schemas unverified).
- Removed watermarked diagrams.
