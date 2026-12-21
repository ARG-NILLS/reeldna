# Megáfono · ReelDNA Stories

Two 15-second Spanish spots introduce ReelDNA through a conversation. A asks about starting from zero. B names the reel and asks about keeping a visual style. They share the same body, soundtrack and closing action. Keep both opening scripts in [the brief](brief.json) and the [audio sources](audio/) synchronized.

- The first three seconds feature an off-screen question and Mika, a new 3D character. She listens, then answers. A pose and material reference supplied for the production stays outside the project. The model uses original geometry.
- Three portfolio examples appear together. They illustrate the range of the tool. Use a coherent set of references for an actual multi-source analysis.
- PULSO illustrates tempo, authored cuts and palette. These annotations come from the project. CUMBRE demonstrates a change of opening copy within a locked design.
- The final three seconds name ReelDNA and show its GitHub address. Add a real link sticker when posting. A rendered address is plain text.

## Build the character

From the repository root install Node.js dependencies locally. Use Python 3.10+, Chrome, Playwright and FFmpeg with libx264 and AAC. The speech generator has its own environment.

```sh
npm install --prefix ../studio three@0.187.0 esbuild@0.25.12
python -m pip install playwright
node skills/reeldna/kit/studio3d/build.mjs examples/megaphone/stage.mjs ../studio/stage.js ../studio/node_modules
python examples/megaphone/pack_viewer.py ../studio/stage.js ../studio/Mika.html
```

Open the standalone HTML in a supported browser. Inspect the light, orbit, seek, switch the graphics backend and export the GLB. The two-second portable animation has fourteen tracks. The browser supplies the camera, TSL ring, lighting, audio-driven jaw motion and [C++ particle preset](../../skills/reeldna/kit/studio3d/particles/) separately. Use [the studio checks](../../skills/reeldna/kit/studio3d/) before adopting a new GPU.

## Capture both cuts

Place the three MP4s from [Collection 01](https://github.com/ARG-NILLS/reeldna/releases/tag/v0.5.0) and a [CUMBRE](../collection/cumbre/) alternate built with `--alternate` in a source folder. Use the names `nacar.mp4`, `pulso.mp4`, `cumbre.mp4` and `cumbre-b.mp4`. Generate speech, score and timing data using the [audio instructions](audio/). Use fresh build directories.

```sh
python examples/megaphone/capture.py ../preview ../sources ../studio/node_modules ../mix --quick
python skills/reeldna/scripts/direction.py examples/megaphone/brief.json --out motion
python skills/reeldna/scripts/review.py pilot --plan motion/shot_plan.json --source ../preview/draft/A.mp4 --critical-start-frame 270 --input alternative=../preview/draft/B.mp4 --out motion/review
```

Complete [the four reviews](../../skills/reeldna/references/direction.md) before the full export. The opening speaker stays off screen. Speech levels animate the host during the close. Prime shadows after timeline jumps and compare both first frames. Capture resets the renderer at every frame by drawing the pose twice. Output folders contain high-quality JPEG frames and H.264/AAC MP4s. Allow several GB of scratch space.

```sh
python examples/megaphone/capture.py ../delivery ../sources ../studio/node_modules ../mix
python skills/reeldna/scripts/audit_render.py render ../delivery/master/A.mp4 --lang es --spec examples/megaphone/style_spec.json --hyperframes external --out ../delivery/A.json
python skills/reeldna/scripts/audit_render.py verify ../delivery/master/A.mp4 --lang es --spec examples/megaphone/style_spec.json --audit ../delivery/A.json
```

Repeat the audit for B. Capture uses a local loopback server and a 30 fps clock. The [Meta Stories guide](https://business-auth.facebook.com/business/ads-guide/update/video/instagram-story/outcome-leads/mobile-app) informs the 1440 × 2560 layout. Primary copy lives above the bottom controls. Check the current account preview before posting. Platform transcoding can change image quality.

## Cómo evaluar las dos aperturas

Publicá cada variante en condiciones comparables y mantené el mismo enlace y la misma audiencia. Compará el porcentaje de reproducciones que llegan al segundo tres, las finalizaciones y los clics al repositorio por cuenta alcanzada. La revisión editorial elige una hipótesis para probar. Los resultados dependen de datos reales.
