# ReelDNA · Collection 01

Three fictional campaigns in Argentine Spanish. Each runs 12 seconds at 1080 × 1920 and 30 fps. The scores and pictures were generated locally. The briefs describe authored targets. These examples use no reference clips, paid services, stock audio or voice models.

| Project | Build | Inspect | Watch with sound |
|---|---|---|---|
| [NÁCAR](nacar/) | OpenGL glass study with HyperFrames titles | [Brief](nacar/brief.json) · [Style](nacar/style_spec.json) · [Audit](nacar/audit.json) | [MP4](https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/nacar.mp4) |
| [PULSO](pulso/) | Projected curves and a 120 BPM score with FFmpeg | [Brief](pulso/brief.json) · [Style](pulso/style_spec.json) · [Audit](pulso/audit.json) | [MP4](https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/pulso.mp4) |
| [CUMBRE](cumbre/) | Illustrated landscape with Canvas and HyperFrames | [Brief](cumbre/brief.json) · [Style](cumbre/style_spec.json) · [Audit](cumbre/audit.json) | [MP4](https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/cumbre.mp4) |

## Check a release download

From the repository root, place the downloaded `pulso.mp4` in the current directory. Substitute the other names to check their masters.

```sh
python skills/reeldna/scripts/direction.py examples/collection/pulso/brief.json --out motion
python skills/reeldna/scripts/audit_render.py verify pulso.mp4 --audit examples/collection/pulso/audit.json --lang es --spec examples/collection/pulso/style_spec.json
```

Verification binds the published audit to the video and specification. For a fresh render run `render` with your own output path first. Different encoders can change checksums. Build instructions live in each project. Use a full checkout to resolve font paths.

## Editorial notes

Four separate agent reviews covered comprehension without sound, technical integrity, art direction and a blind comparison of two introductions. Six-second pilots join the opening to a selected three-second passage. This is a qualitative check without audience data.

- NÁCAR keeps the label visible. The other opening obscured the volume. The detector missed the three cuts against a shared amber background.
- PULSO asks a question about the music before the event reveal. The master has headroom. An AAC preview overshot at the first beat, so the preview encoder now reserves 4 dB.
- CUMBRE keeps the climbing question to set up the summit reveal. The comparison reader preferred the geographic invitation. The full edit holds the trip length for two seconds.

## Cómo usar la colección

Descargá un MP4 con sonido y abrí el proyecto correspondiente. Cada carpeta incluye el guion por planos, los objetivos visuales, el código y la auditoría. Para adaptar una pieza, cambiá también los textos en el generador y revisá la lectura en pantalla chica. Los nombres, la fecha del festival y las ofertas son ficticios.

[Posters](../../assets/collection/) · [Pilot procedure](../../skills/reeldna/references/direction.md) · [Production tools](../../skills/reeldna/references/production.md)
