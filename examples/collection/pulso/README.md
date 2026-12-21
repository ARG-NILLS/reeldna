# PULSO · Buenos Aires

A fictional electronic festival spot in Argentine Spanish. The event, date and ticket invitation are part of the creative brief. No real tickets are offered.

The five scenes share a 120 BPM clock. Projected 3D rings expand on the kick. One waveform splits into two forms before the camera dives into the tunnel. The last four seconds hold the date and call to action.

## Rebuild from this folder

Use Python 3.10+, FFmpeg with libx264 and AAC, and ffprobe on PATH. Pick new output paths to keep previous renders. FFmpeg overwrites its target.

```sh
python -m pip install numpy scipy Pillow opencv-python-headless
python ../../../skills/reeldna/scripts/direction.py brief.json --out plan
python make.py pulso.mp4
python make.py opening-b.mp4 --opening B --pilot
python make.py board.jpg --sheet
python ../../../skills/reeldna/scripts/audit_render.py render pulso.mp4 --lang es --spec style_spec.json --out audit.json
```

The default is opening A. Change the two-word questions in [brief.json](brief.json) and use `--opening A`, `B` or `C`. The timeline reads the frame boundaries from that file. Edit the fixed title layouts in `frame()` and keep the body copy in the brief synchronized. Check accented letters at phone size after every edit. The 3 s opening, 12 s score and 30 fps clock are deliberate. Rework the music if changing duration.

This is an offline Python and FFmpeg bake for ReelDNA, with an [authored specification](style_spec.json). The still board comes from source frames. Check the actual encoded movie separately. Bricolage Grotesque and Geist Mono use the bundled [OFL fonts and notices](../../../demo/film/assets/fonts/). All curves, oscillator parts, percussion and effects are generated locally in [make.py](make.py). No samples, external footage, hosted services or voice models are required.
