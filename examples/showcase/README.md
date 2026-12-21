# ReelDNA · EN FIN. and Firma

[English](../../README.md) · [Español](../../README.es.md) · [All downloads](https://github.com/ARG-NILLS/reeldna/releases/tag/v0.7.0) · [Verification index](index.json)

Every entry includes a downloadable film, a timed brief or comparison plan and an audit of the exact file. Use these as planning examples. The briefs describe the shots without bundling proprietary fonts, model weights or editable sponsor artwork.

## EN FIN.

![Three original objects from the news pilots](../../assets/showcase/news.jpg)

Three 30-second news sketches in Spanish. Each uses two synthetic voices, a 3D object, an original score and a 1080 × 1920 Canvas composition at 30 fps. The dialogue is scripted. These are editorial demos, not recordings of the people mentioned in the stories.

| Story | Film | Project | Subtitles |
|---|---|---|---|
| A football result becomes a family voice note | [El audio del tío](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/01-El-audio-del-tio.mp4) | [Brief and checks](news/river/) | [ES](news/river/captions.srt) |
| Two students turn a question back on the interviewer | [¿Quién entrevistó a quién?](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/02-Quien-entrevisto-a-quien.mp4) | [Brief and checks](news/bbc/) | [ES](news/bbc/captions.srt) |
| A tool demonstration leads to a sponsor break | [El balde · A](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/03-El-balde.mp4) | [Brief and checks](news/bucket-a/) | [ES](news/bucket-a/captions.srt) |
| Keep the action visible with the brand | [El balde · B](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/El-balde-B.mp4) | [Brief and checks](news/bucket-b/) | [ES](news/bucket-b/captions.srt) |

### Compare the endings

[![Original and revised Barimentum end cards](../../assets/showcase/comparison.jpg)](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/Barimentum-A-B.mp4)

[Watch both endings together](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/Barimentum-A-B.mp4) · [Frame timing](comparison/timing.json) · [Evidence](comparison/evidence.json) · [Motion recipe](../../skills/reeldna/references/ad-break.md)

Only the ad at 23–30 seconds was recomposed. The decoded first 690 frames and the complete AAC payload match. B keeps the brand, service and invitation together through the last 48 frames of the animation. Compression can change individual pixel values. The button is part of the artwork. The demonstration reports neither audience recall nor sales.

## Firma

![Bilingual kinetic type, engravings and the ReelDNA mark](../../assets/showcase/signature.jpg)

Compare voices over one 15-second edit per language at 60 fps. The AR variants use Spanish with voseo. They have a general Latin American accent. The US variants use American English. All four are synthesized locally with Kokoro. Select a resolution to download the MP4.

| Voice | 1080 × 1920 | 1440 × 2560 | Project and captions |
|---|---|---|---|
| Español · female | [Story](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/Firma-AR-F-1080.mp4) | [Master](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/Firma-AR-F-1440.mp4) | [Brief](signature/es/brief.json) · [SRT](signature/es/F.srt) |
| Español · male | [Story](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/Firma-AR-M-1080.mp4) | [Master](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/Firma-AR-M-1440.mp4) | [Brief](signature/es/brief.json) · [SRT](signature/es/M.srt) |
| English · female | [Story](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/Firma-US-F-1080.mp4) | [Master](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/Firma-US-F-1440.mp4) | [Brief](signature/en/brief.json) · [SRT](signature/en/F.srt) |
| English · male | [Story](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/Firma-US-M-1080.mp4) | [Master](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/Firma-US-M-1440.mp4) | [Brief](signature/en/brief.json) · [SRT](signature/en/M.srt) |

## Try the workflow

From a repository checkout with Python 3.10+ and FFmpeg on PATH, run the following commands. Download the B file first for the last command.

```sh
python -B skills/reeldna/scripts/direction.py examples/showcase/news/bucket-b/brief.json --project . --out motion
python -B skills/reeldna/scripts/check_voice.py examples/showcase/news/bucket-a/captions.srt --transcript examples/showcase/news/bucket-a/transcript.json --lang es --duration 30
python -B skills/reeldna/scripts/audit_render.py verify El-balde-B.mp4 --lang es --spec examples/showcase/news/bucket-b/style_spec.json --audit examples/showcase/news/bucket-b/audit.json
```

Read `motion/analysis/tool_plan.json` for the engine choice and missing dependencies. The second command should report two differences. Listening to the narration confirmed the voseo in “barrés” and the intended spelling of “Bluesky”. The review preserves both captions. These are machine transcripts of our own synthetic dialogue.

## Sources and production notes

- EN FIN. uses a prompt by [Baran Robin](https://prompt-motion.com/baran-robin-12a52b) and the format of Argentine satirical journalism as creative references. No footage, music, marks or presenter voices from a television show were reused.
- Reported events and figures come from [AFA](https://www.afa.com.ar/es/posts/river-vencio-4-0-a-belgrano-y-se-consagro-con-el-titulo-del-trofeo-de-campeones-2026), [NPR via Texas Public Radio](https://www.tpr.org/2026-12-16/a-bbc-interview-with-2-schoolgirls-in-1971-has-gone-viral-heres-why) and [WIRED](https://www.wired.com/story/multipail-creator-has-big-plans-for-his-viral-bucket/). The chat is fictional. The blue bucket is an illustrative model. The Barimentum demonstration is separate from the manufacturer.
- Firma draws on [the engraving prompt](https://prompt-motion.com/lexnlin-038035) and [The Met Open Access ledger](../run-02/image_credits.json). The ReelDNA mark was modeled in Three.js. Both productions use original scores and sound effects.
- The repository license covers the code. Brand identities, third-party names and any separately licensed assets retain their respective rights. Use your own identity and cleared assets when adapting a brief.
