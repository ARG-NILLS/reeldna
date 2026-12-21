# CUMBRE · Patagonia

An illustrated trip for a fictional trekking operator. The three-day itinerary is copy for a concept ad. The scenery is imaginary. No route guidance or booking is implied.

[Landscape](landscape.js) draws seeded ridges, trees, solar motion, birds and a night stop. [Builder](build.py) synthesizes a stereo score using oscillators, filtered noise and delays. Both use the same twelve-second clock. The brief defines five shots at 0, 3, 5, 7 and 9 seconds. Update the clock, copy and [brief](brief.json) together.

## Build from the repository root

Use Python 3.10+, FFmpeg, Node.js and Chrome. Use a fresh output directory. The project uses the [OFL fonts](../../../demo/film/assets/fonts/) shipped with the repository. GSAP is a local dependency governed by its own terms.

```sh
python -m pip install numpy
npm install --prefix ../cumbre-build gsap@3.15.1
python examples/collection/cumbre/build.py ../cumbre-build/movie --gsap ../cumbre-build/node_modules/gsap/dist/gsap.min.js
npx hyperframes@0.10.58 check ../cumbre-build/movie --json
npx hyperframes@0.10.58 render ../cumbre-build/movie -o ../cumbre-build/cumbre.mp4 --quality delivery --fps 30 --workers 3
python skills/reeldna/scripts/audit_render.py render ../cumbre-build/cumbre.mp4 --spec examples/collection/cumbre/style_spec.json --lang es --hyperframes 0.10.58 --out ../cumbre-build/audit.json
```

Pass `--alternate` to the builder for the second opening. Check both roofs against the night sky and allow the invitation to hold over the last three seconds. The [release audit](audit.json) measures scene changes above 0.30. The first daylight cut stays below that threshold.
