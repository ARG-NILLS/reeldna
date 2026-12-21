# Three.js studio · ReelDNA

Use this small browser scene to check a GPU, inspect a portable animation or preview an effect before committing to a full shoot. The example models a megaphone, exports a binary glTF, loads that GLB back, then animates the imported model against a TSL sound wave. Everything renders locally. The existing SVG and baked WebGL paths remain available.

## Ready-made examples

- [Mika viewer](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Studio-3D.html) and [animated character](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Mika.glb).
- [Megaphone viewer](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Three.html) and [animated megaphone](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Megaphone.glb).
- [C++17 particle preset](particles/README.md) for the Mika scene. The viewer reads the bundled JSON, so a compiler is optional.

Download the HTML files and open them locally. Each viewer includes the dependencies it needs.

## Run the example

Start in this directory, in a fresh working copy. Node.js, Chrome and Python 3.10+ are required for the automated check. A virtual environment keeps the test packages separate. Use your own local paths if dependencies are already installed.

```sh
npm install --prefix ./deps three@0.187.0 esbuild@0.25.12
python -m pip install playwright Pillow numpy
python verify.py preview --modules deps/node_modules
```

Open the generated `preview/index.html`. The top label shows the active renderer. Play, pause or drag the timeline. **Save GLB** downloads the object, four materials and a three-second clip with position and quaternion tracks. The responsive page starts paused when the browser requests reduced motion.

To require a real WebGPU pass in addition to automatic selection and forced WebGL 2, run the following in a second, fresh folder.

```sh
python verify.py gpu-preview --modules deps/node_modules --require-webgpu
```

The check validates the GLB bytes, timing, tracks, controls, repeatable frames, visual agreement and mobile width. One isolated test page hides the WebGPU API to exercise automatic fallback. The `simulated-no-webgpu` result describes that test. The `webgl2` result uses the real forced backend. The script writes the HTML, bundle, captures, downloaded models and `report.json` to your output folder. A run with only WebGL 2 does not establish WebGPU support. Do not publish generated dependency trees. When shipping the bundled demo, retain the embedded Three.js MIT notice and the ReelDNA license.

For a browser-only build, skip Python. Run `node build.mjs demo.mjs demo.js deps/node_modules` and open `index.html`. The bundler maps the base library and the addons to one Three.js instance. Keep `demo.js` next to the page.

## Direct your own scene

- Set the canvas width and height in pixels before calling `await createStudio(canvas, {backend: 'auto'})`. Read the returned `backend` alongside `renderer`. The adapter uses [WebGPURenderer](https://threejs.org/docs/pages/WebGPURenderer.html). Automatic mode falls back to WebGL 2 when WebGPU cannot initialize. Request `webgl2` to force that path or `webgpu` to require WebGPU. Reload with a fresh canvas when switching. For deployed sites, use HTTPS or localhost and check browser support.
- Place a camera, lights and the model in your scene. The renderer uses one output pixel per canvas pixel, antialiasing, sRGB output, ACES filmic tone mapping at exposure 1.12 and PCF shadows. Enable shadow casting and receiving on the appropriate objects.
- Add `makeHalo({color: 0x14e39a, accent: 0x8b6cff, opacity: 0.6})` as a transparent 2 × 2 plane facing +Z. Place it behind the subject. The [TSL](https://github.com/mrdoob/three.js/wiki/Three.js-Shading-Language) graph shades the ring with two colors and an adjustable glow.
- For instanced confetti, add the [particle layer](particles/README.md). Its optional C++17 generator runs offline. Keep the generated preset with the browser sources.
- For offline capture, call `mixer.setTime(frame / fps)`, `halo.updateTime(frame / fps)` and `renderer.render(scene, camera)`. Immediately read the canvas in the same task. A wall-clock animation loop is appropriate only for interactive playback. Dispose renderer, geometries, textures and materials when the host stays open after a project closes.
- Use `await saveGLB(group, clips)` to export a self-contained GLB [with animation tracks](https://threejs.org/docs/pages/GLTFExporter.html). Use named nodes and standard glTF-compatible materials. Export the physical model separately from procedural shaders, stage lights and post-processing. Keep runtime effects and the source scene alongside the GLB.
- `await loadGLB(arrayBuffer)` returns the [loaded glTF](https://threejs.org/docs/pages/GLTFLoader.html) with `scene` and `animations`. Use trusted, embedded assets only. External sidecars are disabled and no compression decoders are configured. Compare poses and materials after import before rendering a full cut.

## Uso rápido

Abrí el HTML generado para ver el megáfono y mover el control de tiempo. Guardá el GLB para inspeccionar la animación fuera del navegador. El halo se calcula en vivo y se conserva en el código de la escena. Para confirmar ambos motores, usá `--require-webgpu` y revisá los resultados de cada modo en `report.json`.
