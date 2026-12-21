# ReelDNA · EN FIN. and Firma

[English](../../README.md) · [Español](../../README.es.md) · [Verification index](index.json)

Each example pairs a downloadable film with a timed brief, subtitles and an audit of the exact video file. Open a brief to see how each shot connects to the narration.

## EN FIN.

![Three original objects from the news pilots](../../assets/showcase/news.jpg)

Watch two 30-second news sketches in Spanish. Each uses two synthetic voices, a 3D object, an original score and a 1080 × 1920 Canvas composition at 30 fps. Both use scripted dialogue.

| Story | Film | Project | Subtitles |
|---|---|---|---|
| A football result becomes a family voice note | [El audio del tío](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/01-El-audio-del-tio.mp4) | [Brief and checks](news/river/) | [ES](news/river/captions.srt) |
| Two students turn a question back on the interviewer | [¿Quién entrevistó a quién?](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/02-Quien-entrevisto-a-quien.mp4) | [Brief and checks](news/bbc/) | [ES](news/bbc/captions.srt) |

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

From a repository checkout with Python 3.10+ and FFmpeg on PATH, run the following commands. For the last command, download *El audio del tío* to the repository root first.

```sh
python -B skills/reeldna/scripts/direction.py examples/showcase/news/river/brief.json --project . --out motion
python -B skills/reeldna/scripts/check_voice.py examples/showcase/news/river/captions.srt --transcript examples/showcase/news/river/transcript.json --lang es --duration 30
python -B skills/reeldna/scripts/audit_render.py verify 01-El-audio-del-tio.mp4 --lang es --spec examples/showcase/news/river/style_spec.json --audit examples/showcase/news/river/audit.json
```

Read `motion/analysis/tool_plan.json` for the engine choice and missing dependencies. The second command checks all 12 cues against the supplied transcript. It should report `matched`. Listen to the dialogue to check pronunciation and timing.

## Sources and production notes

- EN FIN. uses a prompt by [Baran Robin](https://prompt-motion.com/baran-robin-12a52b) and the format of Argentine satirical journalism as creative references. No footage, music, marks or presenter voices from a television show were reused.
- Reported events and figures come from [AFA](https://www.afa.com.ar/es/posts/river-vencio-4-0-a-belgrano-y-se-consagro-con-el-titulo-del-trofeo-de-campeones-2026) and [NPR via Texas Public Radio](https://www.tpr.org/2026-12-16/a-bbc-interview-with-2-schoolgirls-in-1971-has-gone-viral-heres-why). The family chat is fictional.
- Firma draws on [the engraving prompt](https://prompt-motion.com/lexnlin-038035) and [The Met Open Access ledger](../run-02/image_credits.json). The ReelDNA mark was modeled in Three.js. Both productions use original scores and sound effects.
- The repository license covers the code. Brand identities, third-party names and any separately licensed assets retain their respective rights. Use your own identity and cleared assets when adapting a brief.
