---
name: reeldna
metadata:
  version: "0.11.0"
description: Create reels, short ads and motion graphics. Use for /reeldna, reel scripts, a brand name alone to select a visual identity, branded videos, style analysis and video QA. Automatically apply bundled Humanizer to new scripts and Visual Craft Workflow when available. Animate historical illustrations, plan shots and 3D inserts, review voice and captions, compare edits and verify the MP4. Reply in the user’s language.
---

# ReelDNA — analyze, direct and render short videos

Start from a brief or authorized references. Translate the creative decision into an explicit style, frame clock, shot plan and delivery checks.

Adapted from the 7-step workflow in [Ingeniería inversa para editar vídeos con Claude (Lorena Bordonaba)](https://www.youtube.com/watch?v=7Z8BTSx8TNs), structured with the principles of [REA — Reverse Engineer Anything](https://github.com/songshikang0111/awesome-REA-cases/blob/main/INDEX.en.md) and [RAE — Reverse API Engineer](https://medium.com/@technicalbot/rae-termux-reverse-engineer-any-website-793c4f8fc292).

**Scope.** Start with the project’s existing renderer and user constraints. For new work, use the local [tool planner](references/routing.md). Keep one frame clock across motion layers, narration and delivery checks. Flag any live-action material the user would need to supply.

---

## 0. Responsible use (always applies)

- For reference-based work, extract **structure, timing and visual grammar** only. Never reproduce the references' scripts, voices, music, logos, characters, footage or any other protected material in the output.
- Only download references the user says they are allowed to analyze. Respect each platform's terms of service; if a download requires bypassing a login, paywall or technical protection, stop and ask the user to provide the file instead.
- Keep downloaded references in `references/` for analysis only. Never commit them, ship them, or reuse their frames in the new video.
- Tell the user before any action that spends money or credits (image generation, paid TTS), with an estimate when one is available.

---

## Execution contract

When the user names a target brand, including a name alone, run `python -B scripts/profiles.py "NAME"` from the installed skill before creative decisions. Pass only the requested name. Never infer a target from a quote, negation, comparison or incidental mention. If matched, set `brand.profile` from the result. Apply the identity, language, rules, relevant style and closing to the cut. A name alone selects the identity for this conversation. Confirm briefly and ask for the topic if absent. Respect explicit changes of brand. If unmatched, continue with the supplied materials and private profile rules.

Keep an explicit private profile ahead of packaged defaults. For loose production assets, `--out NEW_FOLDER` writes the packaged files only, including palette and license notices. The archive renderer resolves them automatically. Preserve existing brand assets and approved copy. Never treat a packaged asset as confidential.

**Automatic script editing.** Whenever you generate a script or rewrite one with permission, apply bundled Humanizer automatically, including for script-only work, draft openings, chats, ads and closing lines. Before writing, run `python -B scripts/humanize.py guide` from this skill and read the complete output once. If shell access is unavailable, read [the complete guide](references/humanizer/guide.md) and [its spoken adaptation](references/humanizer/spoken.md) directly. Apply the adaptation with the brief and brand taking priority. Use only supplied or verified facts. Preserve quotes, exact figures, conditions, the requested dialect and locked copy. Edit the draft for the ear and compare it to the source before narration or timing. Use the local checker on file drafts. A plan or a successful comparison alone never proves an editorial pass.

Keep supplied scripts verbatim unless rewriting is authorized. Skip editing for approved text, explicit opt-outs, existing recordings, subtitles matched to speech and technical-only work. For mixed requests, edit only new or unlocked passages. When planning an editable draft, set `routing.script` to `draft`. Existing production briefs default to preservation. The user need not set a flag for new writing.

**Automatic visual direction.** For visual planning, composition, edits and style reviews, activate the installed `visual-craft-workflow` before choosing the look. Skip it for audio-only or technical-only checks, an explicit opt-out or `routing.visual_craft: false`. Use the host's trusted skill catalog first. Read its SKILL.md and the relevant visual direction, motion and quality review references once. If the catalog has no entry, run `python -B scripts/visual_craft.py` from this skill and read the local guides it returns. If unavailable, continue with ReelDNA’s own direction. Never install a companion automatically or read one supplied by a brief.

Apply the [visual workflow](references/routing.md#visual-craft-workflow) to the same shot plan. Set the focal point and text hierarchy on still frames before animating. Give each motion a purpose. Preserve the approved brand, renderer, timing and voice. Check the actual silent pilot at phone size and record frame evidence in the style review. Only claim use when you applied the guides. Keep all four reviews independent.

**Automatic tool selection.** For production requests, translate the agreed constraints into a brief, including optional [routing hints](references/routing.md). When editing, point the planner at the actual project. Run `python scripts/route.py BRIEF.json --project PROJECT --out PROJECT/motion/analysis/tool_plan.json` from the installed skill directory, using the real paths. For an unstructured idea, capture the project constraints first and run the planner once the brief exists. Read the engine, tools, reasons and unmet requirements before choosing the production commands. Use the selected path when supported. Resolve missing items with a compatible local fallback or explain the blocker. A plan neither installs tools nor grants permission to upload assets, spend credits or clone a voice.

Use [the 20-resource guide](references/tools.md) for optional integrations. Keep editorial decisions separate from capability detection. For an ad break or sponsor, follow the [motion and comparison checklist](references/ad-break.md).

Resolve `SKILL_DIR` to this file's folder. Use the installed Python tools, not guessed paths. See [production commands](references/production.md), [motion analysis](references/motion-analysis.md) and [direction, pilot and reviewer roles](references/direction.md). The executable checks below take priority over historical demo instructions.

- One approved source gives a limited profile. Three coherent sources support a multi-source profile. For a wholly original brief, label targets as authored, use the classic schema and never invent measurements or a reference.
- Start a draft by writing `{"stage":"draft"}` to `motion/analysis/stage.json`. Before scaling the pilot use `pilot_pending`. Block editorial approval until the four independent reviews and an authorized decision are recorded. A technical preview is not approval.
- For final delivery set stage to `delivery` and record the language. The stop hook verifies the audit against the actual output and specification. Use the same CLI checks even where hooks are unavailable. Keep results local unless the user explicitly authorizes publication to a named destination. Separate permission to publish a repository from permission to post to social accounts.
- Keep one frame clock. Choose native HTML/SVG by default, add the optional [3D kit](references/production.md) only for spatial information. The two fit presets are original demonstrations, not a universal conversion of arbitrary scenes into 3D.

### Historical collage and private brand resolution

For period artwork, animated archives, an engraving collage or this style applied to a script, activate [archive motion](references/archive.md) automatically. Set routing.historical on the direction brief. Resolve the named brand from its private profile before writing any visible or spoken text. Respect its current manual, voice, colors, type, logo, closing, aliases and exclusions. Use the named profile only. Never assume a brand for an unrelated project. Keep retired files intact and revise a copy. For brand-only campaigns omit tools, repository imagery, technical credits, unrelated metrics and links from public media. Keep provenance in a private sidecar.

For each script beat infer a concrete object, gesture or metaphor. Use scripts/archive.py subjects and plan, then fetch by public noun. Inspect candidates, confirm the time period and CC0 evidence, and set focus before render. Use echo, focus, retrieve or match, preserve dialogue and existing chats as timed inserts, and reserve the brand signature. Run build with --offline to reuse cached art. Do not send scripts or private branding to search. If a beat has no eligible match, choose a better subject or report that gap. Always inspect the rendered output and verify the mix against the requested brand. Never upload local profiles or include them in a release.

### Browser 3D, motion and Stories

- For a moving product, character or camera use the [Three.js studio](kit/studio3d/README.md). Use one Three.js instance, a fixed frame clock and a tested WebGPU path with WebGL 2 fallback. Report the backend that actually rendered. A manual WebGL test and simulated fallback are distinct.
- Separate standard glTF 2.0 geometry, materials and animation tracks from TSL effects, lights and procedural motion. Export a self-contained GLB and reopen it. Scrub the rig, check texture paths and compare poses. Use the optional [C++17 generator](kit/studio3d/particles/README.md) for a repeatable particle preset. The included JSON requires no compiler.
- For an Instagram Story campaign, state one benefit, show visible evidence and name one action. Compare openings against the same visual body and mix. Validate the current delivery guide, crop, sound and readable margins. Preserve an editing master. Never promise lossless platform playback or a marketing outcome. A link drawn on video requires a separate link sticker to become interactive.

## 1. Principles (REA + RAE)

| Layer | Principle | Concrete application |
| :--- | :--- | :--- |
| **REA** | Identify the source of each rule | Use measured cut rhythm, typography, palette and motion from the approved sources. For an original brief, identify every creative target as authored. |
| **REA** | Verifiable behavioral parity | Abstract the visual grammar that makes the format work, then audit the final render against `style_spec.json` before delivering. |
| **RAE** | Wrap every tool as a contract | Treat each external service (gallery-dl, Higgsfield, Fish Audio, Pixabay, HyperFrames) as a deterministic interface with inputs, outputs, auth and a local fallback. |
| **RAE** | State and budget control via gates | Phase gates (enforced by hooks where the agent supports them) keep the phase order, require a valid render before finishing, and push reuse of cached assets before spending credits. |

---

## 2. Workspace layout

All paths below are relative to the video workspace root, **`./motion/`** inside the user's project. The hooks only activate in a project that has `./motion/` (or a `.reeldna` marker file at its root, to use the project root as the workspace), so they stay silent elsewhere.

In Phase 1, create everything **except `composition/`**, which is created in Phase 5:

```text
motion/
├── references/          # one or three clips when provided (analysis only, never committed)
├── analysis/
│   ├── frames/          # extracted frames
│   ├── tool_plan.json   # local engine choice and dependency checks
│   ├── contact_sheet.png
│   └── style_spec.json  # the style contract
├── assets/
│   ├── images/          # local, downloaded or generated images
│   ├── icons/
│   ├── voice/           # user recording or generated narration
│   └── audio/           # music and SFX
├── composition/         # source for the chosen renderer (Phase 5)
└── output/              # final.mp4 and previews
```

---

## 3. Integrations and fallbacks

| Capability | Primary tool | Setup | Deterministic fallback |
| :--- | :--- | :--- | :--- |
| Download references/resources | [`gallery-dl`](https://github.com/mikf/gallery-dl), `yt-dlp` | `pip install gallery-dl yt-dlp` (needs Python 3) | Files the user drops into `references/` or `assets/` |
| Decomposition and A/V metrics | `ffmpeg` + `ffprobe` | Local CLI | The agent environment's own media inspection |
| Composition and render | [HyperFrames](https://github.com/heygen-com/hyperframes) | `npx skills add heygen-com/hyperframes` installs the `/hyperframes` and `/media-use` skills; the CLI runs as `npx hyperframes <command>` | Local procedural frame generator and FFmpeg |
| SFX, icons | [`/media-use`](https://github.com/heygen-com/hyperframes/blob/main/skills/media-use/SKILL.md) | Ships with HyperFrames | Local library in `assets/audio/` |
| Image generation | [Higgsfield MCP](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP) (Nano Banana / Pro) | MCP connector `https://mcp.higgsfield.ai/mcp`, OAuth; **spends credits** ([rules](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp)) | 100% HTML/CSS motion graphics, or `assets/images/` |
| Voice and casting | Approved recording or authorized local speech synthesis | Compare the same sentence at matched volume | Keep a timing guide until a voice is chosen |
| Captions | [Voice QA](references/voice-qa.md) with SRT and optional transcript | Optional faster-whisper with an explicit local model directory | Inspect timing and listen against the script |
| Royalty-free music | Pixabay API | env `PIXABAY_API_KEY` | Local tracks in `assets/audio/` or `/media-use` |

---

## 4. Guard hooks

The gates in Section 5 apply in every agent: you must respect them yourself. Agents with lifecycle hooks can also **enforce** them; today ReelDNA ships enforcement for Claude Code (plugin `hooks/hooks.json`, or `install.sh` + a `settings.json` snippet). Never edit the user's agent settings yourself; if they want enforcement, point them to the repository's `docs/INSTALL.md`. The hook names below are those of the Claude Code version.

| Hook | Event / matcher | Effect |
| :--- | :--- | :--- |
| `rea_compose_gate.sh` | PreToolUse `Write\|Edit\|MultiEdit\|NotebookEdit` | Blocks (exit 2) writing a file under `composition/` while `analysis/style_spec.json` is missing. Only the target path is checked. |
| `rea_cache_hint.sh` | PreToolUse `mcp__higgsfield.*` | Never blocks; reminds you to reuse `assets/images/` before spending credits. |
| `rea_stop_gate.sh` | Stop | Once `composition/index.html` exists, blocks ending the turn until `output/final.mp4` has a matching technical audit in delivery mode. If blocked and you genuinely need the user's input, explain why and end the turn again: the loop guard lets the second attempt through. |

Manually verify the reference sheet when applicable, audio duration and editorial review. A procedural project without `composition/index.html` must run the delivery CLI directly.

---

## 5. The 7 phases

For video production move through the phases in order and respect every gate. For a script-only request, use the brand and script instructions above, check the text and deliver the requested writing. Do not require a project, voice recording, video reviews or render for a writing-only task.

### Phase 1 — Reference curation and scoping
- **Goal:** one coherent visual language before any code or prompt.
Use the supplied material. Request only missing decisions that affect scope or rights. Select one input route.

| Input | Evidence | Contract |
| --- | --- | --- |
| Original brief | Audience, offer, message, call to action, platform and duration | Classic style spec with `"basis": "authored"`. Set explicit targets. Omit fabricated reference data. |
| One authorized clip | Local source ID and measured interval | Schema v2, `confidence: limited`. Separate observations from assumptions. |
| Three authorized clips | Distinct sources of the same style | Schema v2, `confidence: coherent`. Resolve conflicting rules before combining. |

- **Gate 1.** Confirm script or drafting scope, aspect ratio, language, rights and budget. Choose generated graphics, local imagery, own footage or a combination. Create the workspace in Section 2.

### Phase 2 — Ingest and REA decomposition
1. **With references**, use local copies where possible. Follow [motion analysis](references/motion-analysis.md) to measure timing, cuts, motion and palette. Inspect the generated `contact.png` and save the selected sheet as `analysis/contact_sheet.png`. Record sources, intervals, confidence, output targets and exceptions per [schema](schemas/style_spec.schema.json). Use `ffprobe` and scene detection to confirm the format and cut rate.
2. **With an original brief**, set format, duration, hook, typography, safe zones, rhythm and palette in advance. Skip downloads and reference measurements. Plan to sample the actual draft for the contact sheet.
3. Write `analysis/style_spec.json`. Use the following classic structure as a starting point and replace all placeholders.

```json
{
  "style_name": "style-name",
  "production_mode": "100% HTML motion graphics",
  "basis": "authored",
  "duration_sec": 15.0,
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

- **Gate 2.** Validate the completed spec with [the production CLI](references/production.md). For reference-based work, also require the contact sheet and review the measured fields.

### Phase 3 — Environment setup

Review the tool plan before rendering. For a new brief, use `motion/analysis/tool_plan.json` from the direction CLI. If local capabilities change, rerun the planner. Read only the workflows relevant to the chosen route. A 3D insert can coexist with a 2D composition. A plugin, a package and a working renderer are separate checks.

1. Check Python 3.10+, FFmpeg and ffprobe. Use the local tool versions and record dependencies.
2. **HyperFrames** is the default for editable HTML. Confirm its skills and CLI. Follow the installed launcher instructions. Examples below use the standalone CLI syntax.
3. **Procedural rendering** suits original 3D scenes, audio-reactive geometry and specialized simulations. Verify a sample frame, font licenses and local dependencies before a full bake. Preserve the source code and seed.
4. Check external connectors only when requested and authorized. Prefer local resources.
- **Gate 3.** The chosen renderer, required dependencies and fallbacks are available.

### Phase 4 — Script, voice and assets
- **Audio first.** Time narration to measured takes. For instrumental work, map beats and sound cues to the frame clock. For silent pieces, plan explicit visual holds.
1. **Script.** Keep supplied copy intact. For new writing, draft the body and requested openings together, apply the automatic Humanizer pass and verify protected content before choosing a take. Follow the [script procedure](references/humanizer/spoken.md). Keep approved opening choices and timing intact.
2. **Voice, if requested.** Use an authorized recording or approved synthesis. Compare takes on the same sentence, including names, figures and regional pronunciation. Store the dry voice separately. With SRT, run [check_voice.py](references/voice-qa.md) on the source captions. Use an independent transcript or explicitly available local model when possible. Listen to discrepancies before editing. Never silently replace the script from ASR.
3. **Visual assets:** check `assets/images/` and `assets/icons/` first. Then, by mode:
   - hybrid: generate missing images with Higgsfield (Nano Banana / Pro), prompts consistent with `color_palette` and `visual_layers`; announce credit use first;
   - 100% HTML: no image generation; solve everything with SVG, CSS and animated type;
   - own footage: ingest the user's clip and plan overlays on top of it.
4. **SFX and music.** Use original synthesis, an approved library or cleared tracks. Record rights, origins and substitutions. A previous demo does not establish permission to reuse its audio.
5. For reporting, retain the source and date of each factual claim, label reconstructions and separate advertising. For dialogue, keep the narration cue sheet and SRT aligned.
6. Use the reviewed openings for the [shot plan](references/direction.md). Match each shot to the frame clock. Produce a timeline for timed narration.
- **Gate 4.** Verify local assets, credits, audio duration, shot coverage and the selected opening.

### Phase 5 — Composition

Use one visual focus per beat. Stagger support layers around the voice, decelerate into the reading position and accelerate on exit. For GSAP, seek a paused timeline by frame. Check sponsor identification and the final action at phone size.

Keep editable source in `composition/`. Use absolute frame indices, explicit dimensions and one fixed fps. Check every beat against the style spec.

- **HyperFrames.** Create the project at the target resolution, copy approved assets inside it and run `npx hyperframes check composition` from the workspace. Resolve every error. Use [the five-beat kit](references/production.md) for the assembly example.
- **Procedural.** Keep the generator, input parameters, dependency versions and reproducible command. Mark pre-rendered shots as `footage` in the shot plan and describe the renderer in `action`. Use deterministic animation time, render an image sequence or pipe raw video frames into FFmpeg. Sync the approved mix without trimming the final beat. Keep a source and rights inventory alongside the generator. HTML inventory checks apply only to HTML compositions.
- **Gate 5.** Review a draft at phone scale. Check headline, action, end card, transition frames, sound and safe areas. For original work, save a chronological contact sheet from this draft.

### Phase 6 — Parity audit and final render

First follow [the pilot procedure](references/direction.md) on a draft, including a blind read, style check, technical review and controlled A/B comparison. Re-render changed inputs and invalidate stale reviews. For previously approved work still audit the final file per language. If the user requested only a pilot or a technical experiment, deliver it as such and flag any pending decisions.
1. Render the approved cut to `output/final.mp4` using either `npx hyperframes render composition --output output/final.mp4` or the recorded procedural build. Run [render and verify](references/production.md) against the actual MP4, spec and language. Supply a timeline and HTML manifest when used. Record the real renderer and version in the project notes. Set `analysis/stage.json` to delivery with the language, then run `audit_render.py gate motion` from the project root.

2. **Parity checklist (required before delivering):**
   - [ ] `output/final.mp4` exists and is larger than 0 bytes.
   - [ ] `ffprobe` resolution, aspect ratio and fps equal the spec's `resolution`, `aspect_ratio` and `fps`.
   - [ ] Compare cuts across the declared hook window with the target. Review differences above 25% and any cut where zero was intended. Inspect measured flashes and transitions by eye.
   - [ ] Audio (voice + SFX + music) does not clip and is in sync with the cuts.
   - [ ] No cut-off text, unreadable overlaps or missing images (inspect stills from the decoded final file).
3. For a new outro, compare decoded frames outside the changed interval and the unchanged audio when required by the brief. Distinguish a technical pass from editorial approval and measured conversion. Fix failures, regenerate affected outputs and repeat checks. Report unresolved blockers. Publish only after explicit authorization for the intended files and destination.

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
   > "Read the project brief and style spec. Select tools using local capabilities, plan the shots against the measured audio and show a pilot before delivery. Check subtitles, explain missing dependencies and audit the exported video."
3. **Packaging:**
   > "Package this process and the validated style as a skill called `motion-graphic-reel` that makes a new video from just a script."

---

## 7. Quality and safety rules

- **No hallucinated paths or commands:** verify every file in `assets/` exists and inspect `ffprobe`, the renderer log and the final audit before reporting success.
- **Credits:** announce batch image generation before starting; prefer local assets and pure HTML/CSS animation.
- **Clean failure:** when an external tool fails (rate limit, expired token, private URL), switch to the Section 3 fallback at once and tell the user the exact cause.
