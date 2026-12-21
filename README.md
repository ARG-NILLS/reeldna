# ReelDNA

[English](README.md) · [Español](README.es.md)　 /　 [📦 Install](docs/INSTALL.md) · [🎬 Examples](examples/showcase/) · [v0.11.0](CHANGELOG.md)

**Turn a brief into a video you can make again.** ReelDNA selects tools for your project, plans each shot and checks the narration, captions and exported MP4.

**[🗂️ Historical motion](skills/reeldna/references/archive.md)** · Match script beats to CC0 museum works, animate details and use your own fonts and logo.

[![ReelDNA surrounded by an illustrated eye, a television and animated type](assets/showcase/hero.jpg)](examples/showcase/)

```sh
npx skills add ARG-NILLS/reeldna --skill reeldna
```

> Use ReelDNA for a 30-second vertical news sketch. Write a dialogue for two voices. Animate one object to tell the story and check that the punchline works on mute.

## EN FIN. · Two 30-second stories

A football result turns into an endless family voice note. In the second story, two schoolgirls turn the tables on an interviewer. Watch the Spanish dialogue with captions or open the shot plans.

**[▶ The voice note](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/01-El-audio-del-tio.mp4)** · **[▶ The interview](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/02-Quien-entrevisto-a-quien.mp4)** · [Shot plans and checks](examples/showcase/)

<details>
<summary>Preview the three animated EN FIN. openings</summary>

![A football, a TV and a bucket in three animated openings](assets/showcase/preview.gif)

[Static alternative](assets/showcase/news.jpg)
</details>

## What the skill selects

- **[Humanizer](skills/reeldna/references/humanizer/spoken.md).** The agent edits new lines for speech before recording, including alternate openings. Supplied scripts stay intact unless you ask for a rewrite. The complete guide ships with ReelDNA.
- **[Visual Craft Workflow](skills/reeldna/references/routing.md#visual-craft-workflow).** When installed, it guides composition, movement and the silent pilot review automatically. ReelDNA marks frames to check in the tool plan and works independently without the companion.
- **Engine.** Honor an explicit choice or keep the existing project. New projects can use HyperFrames, Canvas or FFmpeg. ReelDNA also recognizes Remotion projects.
- **Layers.** Select Three.js for depth and GSAP for coordinated movement. Report missing dependencies before rendering.
- **Voice.** Check SRT timing and compare words with a transcript. Offline speech recognition is optional.

[Routing](skills/reeldna/references/routing.md) · [Tool guide](skills/reeldna/references/tools.md) · [Caption checks](skills/reeldna/references/voice-qa.md) · [Four voices for Firma](examples/showcase/#firma)

## 3D Studio · Meet Mika

[![Mika with her megaphone in the interactive ReelDNA viewer](assets/studio/mika.png)](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Studio-3D.html)

**[Download the viewer](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Studio-3D.html)** and open it in your browser. Rotate Mika, toggle the effects and export the animated model. You can also [download the GLB](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Mika.glb) directly.

### Two openings for one campaign

[![Five frames from the ReelDNA Story campaign](assets/studio/stories.jpg)](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-B-1440.mp4)

Each Spanish Story runs 15 seconds. The first question and voice line change. The last 12 seconds keep the demonstration and invitation fixed.

[Story A · Starting over](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-A-1440.mp4) · [Story B · Keeping your style](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-B-1440.mp4) · [Source and downloads](examples/megaphone/) · [3D kit](skills/reeldna/kit/studio3d/)

## Collection 01 · Three fictional campaigns

Each film runs 12 seconds. Select a preview to download the full film with sound.

<table>
<tr><td width="33%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/nacar.mp4"><img width="100%" src="assets/collection/nacar.gif" alt="NÁCAR · Amber glass serum bottle"></a></td><td width="33%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/pulso.mp4"><img width="100%" src="assets/collection/pulso.gif" alt="PULSO · Electronic music festival"></a></td><td width="33%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/cumbre.mp4"><img width="100%" src="assets/collection/cumbre.gif" alt="CUMBRE · Patagonia trek"></a></td></tr>
<tr><td align="center"><b>NÁCAR</b><br>3D product film<br><a href="examples/collection/nacar/">Source</a> · <a href="assets/collection/nacar.jpg">Poster</a></td><td align="center"><b>PULSO</b><br>Kinetic type<br><a href="examples/collection/pulso/">Source</a> · <a href="assets/collection/pulso.jpg">Poster</a></td><td align="center"><b>CUMBRE</b><br>Animated illustration<br><a href="examples/collection/cumbre/">Source</a> · <a href="assets/collection/cumbre.jpg">Poster</a></td></tr>
</table>

1080 × 1920 · 30 fps · Original scores · [Downloads and audits](examples/collection/)

## Requirements

Use Python 3.10+, FFmpeg and ffprobe. Editable HyperFrames projects also use Node.js. [Setup and upgrades](docs/INSTALL.md) · [Agent compatibility](docs/COMPATIBILITY.md)

> Use ReelDNA for a 12-second coffee ad. Show how the bean changes as it’s ground. Write three openings and compare two with the same audio. Make a pilot and review it before export.

## Workflow

![Brief, style, timing, pilot, review, render and audit](assets/pipeline.svg)

1. **Define the look.** Start with an original brief. Study one authorized reference for a specific technique or compare three to find shared patterns.
2. **Direct each shot.** Record the style, three possible openings and frame anchors. Settle narration and cues before animating.
3. **Review a pilot.** A six-second edit pairs the opening with a critical moment. Four reviewers cover comprehension, technical integrity, style and alternatives. The editor decides.
4. **Render and verify.** Use HTML, SVG, a 3D insert or locally generated frames. Decode the MP4, compare its format and store a checksum. Inspect the cuts and listen to the mix.

[Skill guide](skills/reeldna/SKILL.md) · [Motion analysis](skills/reeldna/references/motion-analysis.md) · [Direction and review](skills/reeldna/references/direction.md) · [Production commands](skills/reeldna/references/production.md)

## Evidence and limits

- [Run 01](examples/run-01/) used three references. [Run 02](examples/run-02/) adapted one style across English and Spanish. The [trailer](assets/demo/reeldna-trailer.mp4) has [editable source](demo/film/).
- Collection 01 uses original briefs. Agent reviews measure neither retention nor sales. The scene detector missed three similar-color cuts in NÁCAR.
- Claude Code offers optional hooks. Hermes and OpenClaw integrations are experimental. Other agents rely on instructions.
- Use authorized material. Keep reference files private and extract timing, structure and visual grammar only. Ask before spending credits or publishing.

[CI](https://github.com/ARG-NILLS/reeldna/actions/workflows/ci.yml) · [Changelog](CHANGELOG.md) · [Report a run](.github/ISSUE_TEMPLATE/run_report.md)

## Credits

- 7-step workflow adapted from Lorena Bordonaba's [Ingeniería inversa para editar vídeos con Claude](https://www.youtube.com/watch?v=7Z8BTSx8TNs).
- Principles from [REA](https://github.com/songshikang0111/awesome-REA-cases/blob/main/INDEX.en.md) and [RAE](https://medium.com/@technicalbot/rae-termux-reverse-engineer-any-website-793c4f8fc292).
- The trailer is original work by ReelDNA. Its brief and shot grammar come from a public prompt in the [Prompt Motion](https://prompt-motion.com/) library ([showreel prompt by Samuel Spitz](https://prompt-motion.com/samuel-spitz-974923)); no footage, frames or audio from it are used.
- Run 02: engravings from [The Met Open Access](https://www.metmuseum.org/about-the-met/policies-and-procedures/image-resources) (CC0, [ledger](examples/run-02/image_credits.json)); music generated locally with MusicGen (CC-BY-NC weights, not redistributed); narration by [Chatterbox Multilingual](https://github.com/resemble-ai/chatterbox) (MIT), run locally with its built-in voice.
- Rendering by [HyperFrames](https://github.com/heygen-com/hyperframes) (HeyGen, Apache-2.0). Trailer SFX from the HyperFrames bundled library (Pixabay Content License, not redistributed; see [CREDITS](demo/film/assets/sfx/CREDITS.md)).
- Type: [Bricolage Grotesque](https://fonts.google.com/specimen/Bricolage+Grotesque), [Instrument Sans](https://fonts.google.com/specimen/Instrument+Sans), [Geist Mono](https://github.com/vercel/geist-font) (SIL OFL 1.1).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), the [code of conduct](CODE_OF_CONDUCT.md) and the [security policy](SECURITY.md). Brand rules live in [`BRAND/`](BRAND/BRAND.md).

## License

[MIT](LICENSE)
