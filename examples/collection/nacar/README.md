# NÁCAR · Sérum de luz

Spanish beauty spot for a fictional product. The 12 s master opens on the label, follows a falling drop, turns the bottle and holds a centered packshot. No stock, footage, sampled music, speech or efficacy claims. The shell mark is drawn from radial strokes.

| Frames at 30 fps | Shot | Copy |
| --- | --- | --- |
| 0–89 | Tilted glass macro | NÁCAR |
| 90–179 | Pipette and release | Gota a gota. |
| 180–269 | Floating bottle | Tu ritual de luz. |
| 270–359 | Hero and CTA | NÁCAR · Descubrí el sérum |

## Rebuild from the repository root

Use Python 3.11+, a desktop OpenGL 3.3 context, Node, Chrome, FFmpeg and ffprobe. The tested workstation had Georgia installed for the printed label and browser titles. Georgia is not included. If needed, supply a licensed serif via `--serif path/to/font.ttf` to the Python commands and change the CSS family in `index.html`. Instrument Sans and its OFL notice come from [the film fonts](../../../demo/film/assets/fonts). GSAP is a local build dependency under its own terms.

Use a fresh scratch directory. The composition includes a high-bitrate 3D plate and a stereo mix. Keep generated files outside the source tree.

```sh
python -m pip install moderngl==5.13.0 numpy pillow
npm install --prefix ../nacar-build gsap@3.15.1
python -B examples/collection/nacar/bake.py ../nacar-build --proof
python -B examples/collection/nacar/assemble.py ../nacar-build/composition --gsap ../nacar-build/node_modules/gsap/dist/gsap.min.js
npx hyperframes@0.10.58 check ../nacar-build/composition --json
npx hyperframes@0.10.58 render ../nacar-build/composition -o ../nacar-build/nacar.mp4 --quality delivery --fps 30 --workers 3
python -B skills/reeldna/scripts/audit_render.py render ../nacar-build/nacar.mp4 --spec examples/collection/nacar/style_spec.json --lang es --hyperframes 0.10.58 --out ../nacar-build/audit.json
```

For an opening comparison, run `python -B examples/collection/nacar/variant.py ../nacar-build/nacar.mp4 ../nacar-build/nacar-b.mp4`. Variant B adds the campaign line over the first 90 frames and copies the matching AAC packets. A keeps the printed mark unobstructed. These are creative alternatives without audience data.

## Edit and verify

- `bottle.frag` models the bottle, metal, rubber, pipette, refractions, light panels and moving camera. Reflections and caustics are stylized approximations. `bake.py` maps the shell and type to the cylinder and renders 360 frames.
- `score.py` synthesizes the stereo score, swells and water sounds at 48 kHz. `index.html` places the titles and final CTA. Change the brief and these sources together when retiming shots.
- Check the title clearance on a phone, inspect the droplet at 5.3 s and listen to the stereo master. HyperFrames reports three grouped text layers in the editor. The final frames show each title on its intended shot.
- The authored cut points are 3, 6 and 9 s. The automatic scene detector reported zero at threshold 0.3. The shots share amber tones. Verify the planned boundaries visually. [Audit](audit.json) describes the release file. Local encoders, fonts and GPU drivers can change hashes.
