# Repeatable production

Paths below start at the repository root. For standalone installations use the installed skill directory instead of skills/reeldna. Use Python 3.10+, FFmpeg and ffprobe. Install numpy and opencv-python-headless for shot analysis. The four reviewers, their input contracts, changed-input handling and decision procedure are documented in [direction.md](direction.md). Run that procedure before treating a pilot as approved. See [motion-analysis.md](motion-analysis.md) for the measurement CLI.

## Plan before composing

The [direction CLI](direction.md) writes the shot plan and the [local tool choice](routing.md). Inspect the choice before running a renderer. With spoken material, check the SRT and compare it with a transcript using [voice QA](voice-qa.md). For a sponsor, keep a separate clock for the ad within the same absolute frame timeline. See [the comparison procedure](ad-break.md).

## Shared checks

```sh
S=skills/reeldna/scripts
python "$S/audit_render.py" spec motion/analysis/style_spec.json
python "$S/direction.py" brief.json --project . --out motion
python "$S/timeline.py" build approved-plan.json --out motion/analysis/timeline.json
python "$S/timeline.py" check motion/analysis/timeline.json --delivery
python "$S/audit_render.py" inventory motion/composition --credits credits.json --strict --out motion/analysis/assets.manifest.json
python "$S/audit_render.py" render motion/output/final.mp4 --spec motion/analysis/style_spec.json --lang es --timeline motion/analysis/timeline.json --manifest motion/analysis/assets.manifest.json --out motion/output/audit.json
python "$S/audit_render.py" verify motion/output/final.mp4 --lang es --spec motion/analysis/style_spec.json --timeline motion/analysis/timeline.json --manifest motion/analysis/assets.manifest.json --audit motion/output/audit.json
```

For locally generated frames without HTML, skip the inventory command, maintain a separate source and rights log and omit --manifest in both audit commands. Omit --timeline in both commands only if a timeline was never used. Run `python "$S/audit_render.py" gate motion` with the delivery marker after verification.

Use the schema in schemas/timeline.plan.schema.json for approved-plan.json. The creative shot plan and the measured audio plan have different fields. Supply source seconds, line files, permission, verdict and event provenance. Credits are keyed by relative file path, with origin, license and optional substitute. Audit each locale separately. Without a style contract the render report is a measurement. Review visual parity and listen to the mix even when technical checks pass.

## Five-beat demonstrator

Use a new output folder for each invocation. Install GSAP 3.15.1 in a local Node workspace. For the optional WebGL preview add three 0.187.0 and esbuild 0.25.12. The skill includes both OFL typefaces and notices under kit/fonts. Pass --fonts to use your own copies with the same filenames. Change the content JSON, titles and WAV together. Provide a 15 s mix at 48 kHz and five beats of 3 s each. The two palette presets demonstrate one assembly story.

```sh
npm install --save-exact gsap@3.15.1
K=skills/reeldna/kit
python "$K/compose.py" "$K/es.json" svg-project --mix es.wav
python "$K/compose.py" "$K/en.json" dark-project --mix en.wav
# Optional 3D path, with Sculta 0.4.7 on PATH
npm install --save-exact three@0.187.0 esbuild@0.25.12
python -m pip install Pillow playwright
python "$K/parts.py" parts --sculta sculta
python "$K/compose.py" "$K/es.json" preview3d --models parts --mix es.wav
python "$K/compose.py" "$K/es.json" clean --clean --mix es.wav
```

The kit was tested with HyperFrames 0.10.58. Use HyperFrames check and local render on the SVG or clean project at 30 fps, 1080x1920. Preview3d is a trusted local bake source. Its bundled third-party renderer triggers timing checks in HyperFrames. Bake instead of rendering that bundle as a timeline. Use Pillow and Playwright with Chrome for the optional step.

```sh
python "$K/bake.py" preview3d frames --benchmark
python "$K/bake.py" preview3d frames --mix-only --base clean.mp4 --output fit.mp4
```

OpenMotion interchange is optional. Zip only one composition with index.html and relative assets, excluding hidden history directories. Import a copy, edit the title and compare the decoded output and sound with the original. The local archive test exercises the archive modules only. Verify the target editor and engine versions before promising application support. Do not include downloaded references or redistribute unlicensed assets.
