# Choose tools for a cut

Use one approved [direction brief](direction.md) and one frame clock. The planner reads the brief and local project markers. It never runs a renderer, installs packages, loads voice models, calls a service or uploads material. A plan is a recommendation. Rendering and editorial approval remain separate steps.

## Run from the repository root

The direction CLI automatically saves `analysis/tool_plan.json` under the output directory alongside the shot plan. To inspect routing separately, use the standalone CLI.

```sh
python -B skills/reeldna/scripts/direction.py brief.json --project . --out motion
python -B skills/reeldna/scripts/route.py examples/megaphone/brief.json
python -B skills/reeldna/scripts/route.py brief.json --project . --out motion/analysis/tool_plan.json
```

For a standalone install, use the installed skill's `scripts/route.py`. Without `--project`, discovery starts in the brief's directory. Point it at the actual composition root if the brief lives elsewhere. Without `--out`, `route.py` prints JSON to stdout. The output must be separate from the brief.

## Optional routing preferences

Existing briefs work unchanged. Add a top-level `routing` object to express production needs. This example describes an offline vertical ad with a supplied voice track, captions and a 3D insert.

```json
{
  "routing": {
    "engine": "auto",
    "procedural": true,
    "three_d": true,
    "choreography": true,
    "voice": "recorded",
    "captions": true
  }
}
```

| Field | Options and behavior |
| --- | --- |
| `engine` | `auto` by default. Choose `hyperframes`, `canvas`, `remotion` or `ffmpeg` to pin an engine, even when its dependencies are absent. |
| `procedural` | Defaults to false. Set true for a new scene drawn frame by frame in a browser. |
| `historical` | Set true for branded archival animation. A top-level `style` of `"historical"` or `"archive"` with a nonempty `brand.profile` also enables it. An explicit false always opts out. |
| `three_d` | Omit to infer from `shots[].candidate_3d` and GLB or glTF assets in `brand.assets`. Set true to request Three.js or false to stay flat. |
| `choreography` | Defaults to true for HyperFrames, Canvas or spatial inserts. Enable to prefer GSAP when detected. Disable for an existing timeline with its own easing. |
| `voice` | `none` by default. `recorded` uses an approved existing track. `local` looks for Kokoro ONNX or Piper. A brand voice description alone never opts into synthesis. |
| `script` | The agent uses `draft` for editable scripts. Existing complete briefs default to `approved` and keep their exact wording. |
| `captions` | Defaults to false. With speech, prefer local faster-whisper or Whisper for independent review. Otherwise plan a manual check of supplied cues. |
| `visual_craft` | Defaults to true. Detect the optional Visual Craft Workflow. Set false to skip discovery and use ReelDNA alone. |

## Visual Craft Workflow

The agent automatically uses the installed `visual-craft-workflow` for visual work. Prefer the trusted host catalog, including for a visual edit without a brief. If necessary, run `python -B scripts/visual_craft.py` **from the installed ReelDNA folder** to read the available guides locally. Keep its output in the agent session. Never commit or publish it.

The planner looks in the skills directories of configured Codex and Claude homes, the configured Hub's frontend-design group, then the user's Agents, Codex, Claude, Cursor, Gemini and Hermes skills. Only absolute configured homes are used. The first readable `SKILL.md` with the expected name and a body wins. The reader accepts UTF-8 Markdown up to 128 KiB per guide. It follows installed directory links and ignores reference files outside the resolved skill. It never searches the project, downloads files or runs companion code.

- `visual_craft.status = selected` means local guides are available. The plan records relative guide names and zero-based review frames for shot boundaries and approved anchors. The direction CLI adds guidance to `MOTION.md` and keeps frame numbers in `analysis/tool_plan.json`.
- `builtin` means local discovery found no usable guide. Use a trusted host-only copy if available. Otherwise follow ReelDNA's own direction.
- `disabled` skips the companion, including host lookup. Use `{"routing":{"visual_craft":false}}` in the brief or honor a direct request to skip it.

Plan selection alone does not prove the review happened. The agent applies the guides in three passes within the existing production.

1. **Direction.** Check the opening and closing stills against the actual brand. Choose one focal point per beat. Check type size, contrast and safe areas with the approved copy.
2. **Motion.** Connect each move to an action or reveal. Keep the approved anchors. Check that captions and the closing mark remain readable through transitions.
3. **Pilot.** Inspect the listed frames that fall within the pilot, then watch the transitions muted at phone size. Record the frame, observation and correction in the style review. Inspect remaining frames on the final cut. Do not feed these notes to the blind reviewer.

The companion cannot change missing prerequisites, approval requirements or the renderer. To compare the two paths, rerun the same brief with the flag off and a separate output directory. Compare `shot_plan.json` and the three variants.

## Selection order

1. Respect an explicit engine.
2. Preserve a known project. Look for Remotion config or dependencies, HyperFrames configuration or dependencies, and the composition attribute or a canvas in a local HTML entry point. Unrelated React projects do not select Remotion. Conflicting markers require a narrower project root or explicit engine. When no marker exists, a root `style_spec.json` can identify the engine through `production_mode`.
3. Prefer Canvas for new historical or procedural scenes. Otherwise, assemble a footage-only brief with FFmpeg.
4. Default to editable HTML/SVG with HyperFrames. For a new project without HyperFrames or Node, use local Canvas frames if a browser is detected.
5. Add layers only where needed. A 3D candidate warrants a small comparison render. Record the actual renderer and check the asset before promoting it into the cut. Use the [3D kit](../kit/studio3d/README.md) for WebGPU or WebGL 2 tests.

## Read the result

- `humanizer.mode` is `edit` for drafts and `preserve` for supplied or approved scripts. The agent applies [the bundled guide](humanizer/spoken.md) to new writing before voice work, even without a planning file. The planner records the mode and checks guide integrity for drafts. It never rewrites the brief or signs off a script.
- `engine` and `reason` explain the composition choice. `tools` lists the selected stack, including required components that still need setup. `candidate_shots` retains the original shot IDs even when an explicit override disables 3D.
- `status: needs_setup` means at least one required local signal is absent. Inspect `missing` and `fallback`. Resolve the missing dependency or choose an approved alternative and regenerate the plan. Never silently replace the project's renderer or spend credits.
- `status: planned` means discovery found the required signals. Run the [production checks](production.md) before a render. Neither status certifies a GPU, browser automation, installed weights, audio rights, package compatibility or available credits.
- `brief_sha256` covers the parsed JSON using the same canonical digest as the direction planner. Replan after changing a brief, project, environment or renderer. A valid plan exits with code zero even if it requires setup. Invalid input exits nonzero.

Discovery checks executable names on PATH, project-local Node entry points, known Chrome locations, Three.js or GSAP files in the project's `node_modules` or `assets`, and Python module metadata. A declaration in `package.json` can indicate intent even when no CLI is installed. Check externally managed runtimes and shared packages separately.

## Apply the plan

- **Historical imagery.** The planner records the CC0 catalog, profile source and rendering steps without contacting the museum. Keep brand files outside the public project. Use `brand.profile` for a local profile slug or supply `--profile` to each archive command. Verify Python Playwright, a working browser, FFmpeg and ffprobe. Use `archive.py plan` for local subject selection and `archive.py fetch` for public subject queries. Review the image, date, licensing evidence and relevance before `archive.py render`. For an existing or explicitly selected non-Canvas engine, bring the pre-rendered result into its timeline as a timed insert. Keep the original frame rate and audio.
- **Motion.** Give one event the viewer's attention. Stagger supporting elements, decelerate entries and accelerate exits. In an ad, hold the action and brand together long enough to read on a phone. With [GSAP](https://gsap.com/docs/v3/GSAP/Timeline/seek%28%29/), seek a paused timeline to `frame / fps`. Check that revisiting a frame reproduces the visual. Adapt the [motion design principles](https://github.com/LottieFiles/motion-design-skill) to the shot.
- **Speech.** Confirm permission, model availability and pronunciation before recording. Compare equal-level takes with the same script. Review names, regional forms and numbers on the dry track. Keep the approved transcript and listen to each disagreement flagged by [Whisper](https://github.com/openai/whisper). A detected ASR package can lack weights. Keep it offline and switch to human review if needed.
- **Proof.** Compare a single changed section against the original. Keep the audio and remaining frames fixed when testing a visual change. Review the pilot without sound, confirm subtitle bounds and run the delivery audit for every language. Technical checks do not measure conversion.
