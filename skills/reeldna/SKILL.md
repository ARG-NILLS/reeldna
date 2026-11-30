---
name: reeldna
description: Reverse-engineers the editing style of 3 reference videos (reels, shorts, motion graphics) into a contact sheet and a style_spec.json, then produces new videos in that style with HyperFrames, optional voice/image/music services, a parity audit and packaging as a reusable skill. Use when the user asks to replicate or copy the style of a reel, reverse-engineer a video edit, make a video "like these references", or invokes /reeldna. Works in any language; reply in the user's language.
---

# ReelDNA — reverse-engineer a reel's style, render new videos in it

Step-by-step operating procedure for an AI agent to replicate an editing style (motion graphics, narrated reels, B-roll pieces, or the user's own footage) through systematic reverse engineering, without a manual video editor.

Adapted from the 7-step workflow in [Ingeniería inversa para editar vídeos con Claude (Lorena Bordonaba)](https://www.youtube.com/watch?v=7Z8BTSx8TNs), structured with the principles of [REA — Reverse Engineer Anything](https://github.com/songshikang0111/awesome-REA-cases/blob/main/INDEX.en.md) and [RAE — Reverse API Engineer](https://medium.com/@technicalbot/rae-termux-reverse-engineer-any-website-793c4f8fc292).

**Scope.** The renderer is HyperFrames (HTML → MP4), so the strongest fit is motion graphics and kinetic typography, optionally layered over the user's own footage. Live-action editing styles can be analyzed, but only reproduced to the extent HTML compositing allows; say so when it applies.

---

## 0. Responsible use (always applies)

- Extract **structure, timing and visual grammar** only. Never reproduce the references' scripts, voices, music, logos, characters, footage or any other protected material in the output.
- Only download references the user says they are allowed to analyze. Respect each platform's terms of service; if a download requires bypassing a login, paywall or technical protection, stop and ask the user to provide the file instead.
- Keep downloaded references in `references/` for analysis only. Never commit them, ship them, or reuse their frames in the new video.
- Tell the user before any action that spends money or credits (image generation, paid TTS), with an estimate when one is available.

---

## 1. Principles (REA + RAE)

| Layer | Principle | Concrete application |
| :--- | :--- | :--- |
| **REA** | Decompose without source code | Never imitate "from memory". Analyze 3 coherent references, extract frames, build `contact_sheet.png` + `style_spec.json` with observable metrics (cut rhythm, typography, palette, entrances/exits). |
| **REA** | Verifiable behavioral parity | Abstract the visual grammar that makes the format work, then audit the final render against `style_spec.json` before delivering. |
| **RAE** | Wrap every tool as a contract | Treat each external service (gallery-dl, Higgsfield, Fish Audio, Pixabay, HyperFrames) as a deterministic interface with inputs, outputs, auth and a local fallback. |
| **RAE** | State and budget control via gates | Phase gates (enforced by hooks where the agent supports them) keep the phase order, require a valid render before finishing, and push reuse of cached assets before spending credits. |

---

## 2. Workspace layout

All paths below are relative to the video workspace root, **`./motion/`** inside the user's project. The hooks only activate in a project that has `./motion/` (or a `.reeldna` marker file at its root, to use the project root as the workspace), so they stay silent elsewhere.

In Phase 1, create everything **except `composition/`**, which is created in Phase 5:

```text
motion/
├── references/          # 3 reference videos of the same style (analysis only, never committed)
├── analysis/
│   ├── frames/          # extracted frames
│   ├── contact_sheet.png
│   └── style_spec.json  # the style contract
├── assets/
│   ├── images/          # local, downloaded or generated images
│   ├── icons/
│   ├── voice/           # user recording or generated narration
│   └── audio/           # music and SFX
├── composition/         # HyperFrames project (Phase 5)
└── output/              # final.mp4 and previews
```

---

## 3. Integrations and fallbacks

| Capability | Primary tool | Setup | Deterministic fallback |
| :--- | :--- | :--- | :--- |
| Download references/resources | [`gallery-dl`](https://github.com/mikf/gallery-dl), `yt-dlp` | `pip install gallery-dl yt-dlp` (needs Python 3) | Files the user drops into `references/` or `assets/` |
| Decomposition and A/V metrics | `ffmpeg` + `ffprobe` | Local CLI | The agent environment's own media inspection |
| Composition and render | [HyperFrames](https://github.com/heygen-com/hyperframes) | `npx skills add heygen-com/hyperframes` installs the `/hyperframes` and `/media-use` skills; the CLI runs as `npx hyperframes <command>` | None (required) |
| SFX, icons | [`/media-use`](https://github.com/heygen-com/hyperframes/blob/main/skills/media-use/SKILL.md) | Ships with HyperFrames | Local library in `assets/audio/` |
| Image generation | [Higgsfield MCP](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP) (Nano Banana / Pro) | MCP connector `https://mcp.higgsfield.ai/mcp`, OAuth; **spends credits** ([rules](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp)) | 100% HTML/CSS motion graphics, or `assets/images/` |
| Voice-over (TTS / cloning) | [Fish Audio](https://fish.audio/text-to-speech/) | [REST API](https://docs.fish.audio/api-reference/introduction), env `FISH_AUDIO_API_KEY`; paid | User recording in `assets/voice/`, or `npx hyperframes tts` (local) |
| Transcription / word timing | `npx hyperframes transcribe` | Ships with HyperFrames | Manual timestamps from the script |
| Royalty-free music | Pixabay API | env `PIXABAY_API_KEY` | Local tracks in `assets/audio/` or `/media-use` |

---

## 4. Guard hooks

The gates in Section 5 apply in every agent: you must respect them yourself. Agents with lifecycle hooks can also **enforce** them; today ReelDNA ships enforcement for Claude Code (plugin `hooks/hooks.json`, or `install.sh` + a `settings.json` snippet). Never edit the user's agent settings yourself; if they want enforcement, point them to the repository's `docs/INSTALL.md`. The hook names below are those of the Claude Code version.

| Hook | Event / matcher | Effect |
| :--- | :--- | :--- |
| `rea_compose_gate.sh` | PreToolUse `Write\|Edit\|MultiEdit\|NotebookEdit` | Blocks (exit 2) writing a file under `composition/` while `analysis/style_spec.json` is missing. Only the target path is checked. |
| `rea_cache_hint.sh` | PreToolUse `mcp__higgsfield.*` | Never blocks; reminds you to reuse `assets/images/` before spending credits. |
| `rea_stop_gate.sh` | Stop | Once `composition/index.html` exists, blocks ending the turn until `output/final.mp4` exists and has a video stream (ffprobe, or an MP4 header check). If blocked and you genuinely need the user's input, explain why and end the turn again: the loop guard lets the second attempt through. |

Phases 2 and 4 checks (contact sheet, measured audio duration) are your discipline, not hooks.

---

## 5. The 7 phases

Move through the phases in order and respect every gate. **Do not skip phases.**

### Phase 1 — Reference curation and scoping
- **Goal:** one coherent visual language before any code or prompt.
- **Ask the user for:** 3 reference videos with a consistent style (links or local files), a script (or permission to draft one), and the production mode. Good places to find references: the user's own saved reels, Pinterest boards, or the [Prompt Motion](https://prompt-motion.com/) library, which publishes motion-graphics videos together with the prompt that made them (useful as both visual reference and brief). Modes:
  - `hybrid with images` (generated or local images + motion graphics),
  - `100% HTML motion graphics` (no image generation, no credits),
  - `edit own footage` (overlays and typography on the user's clip).
- **REA rule:** if the references contradict each other, stop and ask which style wins. One project = one style.
- **Gate 1:** 3 valid references confirmed + production mode chosen. Create the workspace (Section 2).

### Phase 2 — Ingest and REA decomposition
- **Cost:** use a fast/cheap model or subagent for downloading and frame extraction if your agent supports model routing.
- **Actions:**
  1. Check for `gallery-dl`, `yt-dlp` and `ffmpeg`; if missing, tell the user what you will install and install it (or ask them to).
  2. Download the 3 references into `references/` (Section 0 applies).
  3. Measure each reference with `ffprobe` (resolution, fps, duration) and detect cuts with ffmpeg scene detection (e.g. `select='gt(scene,0.3)'`) to compute cut density.
  4. Extract frames: dense in the first 3 seconds (the hook), then 1 fps plus every scene change.
  5. Build `analysis/contact_sheet.png` (chronological grid with timestamps).
  6. Inspect the sheet and write `analysis/style_spec.json`. Fill measured fields (`aspect_ratio`, `resolution`, `fps`, `cut_density_per_sec`, `duration_sec`) from the measurements, not by eye, and record the Phase 1 choice in `production_mode`. Minimum schema:

```json
{
  "style_name": "style-name",
  "production_mode": "100% HTML motion graphics",
  "aspect_ratio": "9:16",
  "resolution": "1080x1920",
  "fps": 30,
  "hook_pattern": {
    "duration_sec": 3.0,
    "visual_trigger": "exact description of the visual and typographic hook",
    "cut_density_per_sec": 1.5
  },
  "typography": {
    "hierarchy": ["headline", "narrative subtitle", "highlight label"],
    "animation_style": "pop-in / kinetic / typewriter / slide",
    "safe_zones": "margins kept clear for platform UI"
  },
  "color_palette": {
    "background": "#000000",
    "primary_text": "#FFFFFF",
    "accent": "#14E39A"
  },
  "visual_layers": ["background", "image/cutout", "kinetic type", "overlays"],
  "audio_design": {
    "pacing": "fast / calm",
    "sfx_cues": ["click on text entrance", "whoosh on scene transition"],
    "music_mood": "description of the musical mood"
  },
  "viral_mechanics": "what keeps attention, described abstractly, without copying content"
}
```

- **Gate 2:** `analysis/contact_sheet.png` exists and `analysis/style_spec.json` is **complete**: every key of the schema above is present, measured fields come from ffprobe/scene detection, and no value is left as a placeholder. (The compose hook checks that `style_name`, `aspect_ratio`, `resolution`, `fps`, `hook_pattern`, `typography` and `color_palette` exist.) Offer the user a look at both before producing.

### Phase 3 — Environment setup
1. Install HyperFrames if missing: `npx skills add heygen-com/hyperframes`.
2. Confirm the `/hyperframes` and `/media-use` skills are available and `npx hyperframes --help` runs.
3. Check only the connectors the chosen mode needs: Higgsfield MCP (OAuth done), `FISH_AUDIO_API_KEY` or a local voice file, `PIXABAY_API_KEY` if music will be downloaded.
- **Gate 3:** HyperFrames works and each needed connector is verified, or its local fallback is declared.

### Phase 4 — Script, voice and assets
- **Audio first:** produce or load the voice **before** fixing animation timing, so every cut lands on the narration.
1. **Script:** use the user's script, or draft one paced to `style_spec.json` if they asked for a test script.
2. **Voice:** generate with Fish Audio (expressive tags in brackets) or use the user's recording; save as `assets/voice/narration.mp3`. Measure its duration with `ffprobe` and get word timestamps with `npx hyperframes transcribe`.
3. **Visual assets:** check `assets/images/` and `assets/icons/` first. Then, by mode:
   - hybrid: generate missing images with Higgsfield (Nano Banana / Pro), prompts consistent with `color_palette` and `visual_layers`; announce credit use first;
   - 100% HTML: no image generation; solve everything with SVG, CSS and animated type;
   - own footage: ingest the user's clip and plan overlays on top of it.
4. **SFX and music:** request SFX matching `sfx_cues` through `/media-use`; optionally fetch music via Pixabay into `assets/audio/`.
- **Gate 4:** every referenced asset exists on disk; narration (if any) has a measured duration.

### Phase 5 — Composition in HyperFrames
1. From `motion/`, create the project non-interactively at the spec's resolution, e.g. `npx hyperframes init composition --non-interactive --example blank --resolution portrait` (`portrait` = 1080x1920, `landscape` = 1920x1080, `square` = 1080x1080; see `npx hyperframes init --help`). Then translate `style_spec.json` + timed script + `assets/` paths into it. HyperFrames needs assets inside its project: copy or link what you use into `composition/assets/`.
2. Map every beat explicitly (e.g. `0.0–3.0 s` hook, development, close) using the spec's `aspect_ratio`, `resolution`, `fps`, typography, safe zones, transitions and SFX cues.
3. Run `npx hyperframes check` (fix every error), and offer `npx hyperframes preview` if the user wants to adjust layers or text by hand.
- **Gate 5:** `npx hyperframes check` passes with no errors and no broken asset paths.

### Phase 6 — Parity audit and final render
1. Render: `npx hyperframes render composition --output output/final.mp4` (run from `motion/`; adapt flags to the installed HyperFrames version, see `npx hyperframes render --help`).
2. **Parity checklist (required before delivering):**
   - [ ] `output/final.mp4` exists and is larger than 0 bytes.
   - [ ] `ffprobe` resolution, aspect ratio and fps equal the spec's `resolution`, `aspect_ratio` and `fps`.
   - [ ] Cut density of the first 3 s (ffmpeg scene detection) is within ±25% of `hook_pattern.cut_density_per_sec`.
   - [ ] Audio (voice + SFX + music) does not clip and is in sync with the cuts.
   - [ ] No cut-off text, unreadable overlaps or missing images (check stills with `npx hyperframes snapshot`).
3. If any item fails, fix `composition/` and re-render (at most 2 automatic iterations, then ask the user).

### Phase 7 — Package as a reusable skill
- **Goal:** go from one hand-made video to dozens with the same style by invoking a skill with a new script.
1. Create a project-scoped skill in your agent's project skills folder at the project root (not inside `motion/`), e.g. `.agents/skills/<style-name>/SKILL.md`, `.claude/skills/…` or `.windsurf/skills/…`; or package it in a folder and install it with `npx skills add <path>` (e.g. `motion-graphic-reel`) with:
   - frontmatter `name` and a `description` that says when to use it;
   - the validated `style_spec.json` (copied next to the SKILL.md);
   - the composition used as a template (copied next to it), and which parts change per video (script, voice, images);
   - Phases 4–6 above as its procedure, minus reference analysis.
2. **Scope promotion:** keep it in the project until the user confirms the style works, then offer to install it user-wide (your agent's global skills folder, or `npx skills add <path> -g`) so it is available in every project.
3. **Asset library:** keep reusable icons, textures, SFX and music in `assets/` so later videos reuse them instead of regenerating.

---

## 6. Ready-to-use prompts

1. **Extraction (fast model):**
   > "Download these 3 reference videos into `motion/references/`, measure them with ffprobe, build `analysis/contact_sheet.png` and write `analysis/style_spec.json` with cut rhythm, typography, palette, transitions and attention mechanics, without copying their content."
2. **Full production (main model):**
   > "Using `analysis/style_spec.json` and this script: `[PASTE SCRIPT]`, generate the voice, reuse or generate the images, compose in HyperFrames, add SFX with `/media-use`, and render `output/final.mp4`."
3. **Packaging:**
   > "Package this process and the validated style as a skill called `motion-graphic-reel` that makes a new video from just a script."

---

## 7. Quality and safety rules

- **No hallucinated paths or commands:** verify every file in `assets/` exists and read the real output of `ffprobe` and `npx hyperframes render` before reporting success.
- **Credits:** announce batch image generation before starting; prefer local assets and pure HTML/CSS animation.
- **Clean failure:** when an external tool fails (rate limit, expired token, private URL), switch to the Section 3 fallback at once and tell the user the exact cause.
