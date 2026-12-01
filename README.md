<p align="center">
  <img src="assets/banner.svg" alt="ReelDNA — reverse-engineer a reel's editing style into a reusable skill for any AI agent" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-14E39A?style=flat-square&labelColor=0B0D12"></a>
  <a href="https://github.com/ARG-NILLS/reeldna/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/ARG-NILLS/reeldna/ci.yml?branch=main&style=flat-square&labelColor=0B0D12&label=hook%20tests"></a>
  <img alt="Agent Skill: works with 70+ AI agents" src="https://img.shields.io/badge/Agent%20Skill-70%2B%20AI%20agents-8B6CFF?style=flat-square&labelColor=0B0D12">
  <img alt="Engine: HyperFrames" src="https://img.shields.io/badge/engine-HyperFrames-14E39A?style=flat-square&labelColor=0B0D12">
  <img alt="Status: beta" src="https://img.shields.io/badge/status-beta-F5A524?style=flat-square&labelColor=0B0D12">
</p>

<p align="center">
  <sub><b>Works with</b> Codex · Cursor · Gemini CLI · GitHub Copilot · Claude Code · Windsurf · Antigravity · OpenCode · Cline · Goose · Kiro · Roo · Zed · <a href="docs/COMPATIBILITY.md">and more</a></sub>
</p>

<p align="center">
  <a href="assets/demo/reeldna-trailer.mp4"><img src="assets/demo/reeldna-trailer.gif" alt="ReelDNA trailer (22 s)" width="100%"></a>
  <br><sub>Trailer made with ReelDNA's method: a style decomposed into <a href="demo/film/analysis/style_spec.json"><code>style_spec.json</code></a>, then composed and rendered with HyperFrames. A single-reference, 16:9 demo, not a full 3-reference run. <a href="assets/demo/reeldna-trailer.mp4">MP4 with sound</a> · <a href="demo/film">source</a></sub>
</p>

<p align="center">
  <b>English</b> · <a href="README.es.md">Español</a>
</p>

---

**ReelDNA** teaches your AI agent to watch three reference reels, extract the *grammar* that makes them work (cut rhythm, typography, palette, transitions, hook), and produce brand-new videos in that style, without a manual editor.

> **You give it:** 3 reference videos + a script.
> **It gives you:** a contact sheet, `style_spec.json` (the style contract), a rendered `final.mp4`, and a reusable skill that makes the next video from just a new script.

It is an **open [Agent Skill](https://agentskills.io)** (`SKILL.md`), so it runs in any AI coding agent that reads skills, plus optional **guard hooks** that enforce the workflow where the agent supports them. No MCP server, no binaries, no accounts, and ReelDNA itself collects nothing (HyperFrames has its own opt-out telemetry: `npx hyperframes telemetry`).

## Made with ReelDNA

<table>
  <tr>
    <td align="center" width="50%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.4.1/reeldna-run02-narrated.en.mp4"><img src="assets/demo/run02-preview.en.gif" alt="Run 02, English: engraving reel narrated by the ReelDNA voice (preview, no sound)" width="300"></a></td>
    <td align="center" width="50%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.4.1/reeldna-run02-narrated.es.mp4"><img src="assets/demo/run02-preview.es.gif" alt="Run 02, Spanish: engraving reel narrated by the ReelDNA voice (preview, no sound)" width="300"></a></td>
  </tr>
  <tr>
    <td align="center"><b>Run 02 · English</b> · 22 s · 9:16<br><sub><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.4.1/reeldna-run02-narrated.en.mp4">▶ Watch with sound</a></sub></td>
    <td align="center"><b>Run 02 · Español</b> · 22 s · 9:16<br><sub><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.4.1/reeldna-run02-narrated.es.mp4">▶ Ver con sonido</a></sub></td>
  </tr>
</table>

A vertical reel for Stories, Reels, TikTok and Shorts. The agent copied the editing style of one reference reel and rebuilt it with ReelDNA's own brand. The images are public-domain engravings from The Met, the music was generated locally with MusicGen, and the narration is a local Chatterbox voice. Each line was chosen from 8–12 takes, scored for speech quality and checked against the script. How it was made: [examples/run-02](examples/run-02/README.md).

## Install

**Any AI agent** (Codex, Cursor, Gemini CLI, Copilot, Claude Code, Windsurf, Antigravity, OpenCode and 70+ more):

```bash
npx skills add ARG-NILLS/reeldna         # detects your agents and installs the skill for them
npx skills add heygen-com/hyperframes    # the render engine ReelDNA drives
```

Pick specific agents with `-a` (e.g. `-a codex -a cursor`) or install user-wide with `-g`. The installer is the open-source [`skills` CLI](https://github.com/vercel-labs/skills).

**Claude Code, with enforced gates** (adds the three hooks on top of the skill):

```bash
claude plugin marketplace add ARG-NILLS/reeldna
claude plugin install reeldna@reeldna
```

Then ask your agent:

```text
replicate the style of these 3 reels: <link> <link> <link>
```

The agent first asks for your script and a production mode: **hybrid with images**, **100% HTML motion graphics** (no credits), or **edit your own footage**. You can also invoke the skill by name where your agent supports it (`/reeldna`; `/reeldna:reeldna` with the Claude Code plugin).

Needs `ffmpeg`/`ffprobe`, `node`/`npx` and Python 3 (`pip install gallery-dl yt-dlp`). Manual install, Windows notes and per-agent details: [docs/INSTALL.md](docs/INSTALL.md).

### Try it in 5 minutes (no downloads, no credits)

Skip the reference analysis and start from the example spec:

```bash
mkdir -p motion/analysis
curl -fsSL https://raw.githubusercontent.com/ARG-NILLS/reeldna/main/examples/style_spec.example.json -o motion/analysis/style_spec.json
```

Then ask your agent: *"Use ReelDNA in 100% HTML motion graphics mode with the existing motion/analysis/style_spec.json and make a 10-second reel from this script: ..."*

You get a vertical `motion/output/final.mp4` built from the spec.

## How it works

<p align="center">
  <img src="assets/pipeline.svg" alt="ReelDNA pipeline: 3 references, contact sheet, style_spec.json, HyperFrames, final.mp4" width="100%">
</p>

1. **Curate:** 3 references of one style, one production mode.
2. **Decompose:** ffprobe measurements, scene-cut detection, frames, contact sheet, `style_spec.json`.
3. **Set up:** HyperFrames plus only the connectors your mode needs.
4. **Audio first:** voice and word timings before animation timing; reuse local assets before generating.
5. **Compose:** HyperFrames composition built from the spec, checked with `hyperframes check`.
6. **Render + parity audit:** resolution, fps and hook cut density measured against the spec.
7. **Package:** the validated style becomes its own skill for the next videos.

Every agent follows the phases and gates written in `SKILL.md`. Where the agent supports lifecycle hooks (today: the Claude Code plugin), the amber **gate** steps are also **enforced** on its file-writing tools and on finishing a turn. They are guardrails for a cooperative agent, not a sandbox (a shell command can still write files):

| Hook | Event | What it does |
|---|---|---|
| `rea_compose_gate.sh` | `PreToolUse` · `Write\|Edit\|MultiEdit\|NotebookEdit` | Blocks writing under `composition/` until `analysis/style_spec.json` exists |
| `rea_stop_gate.sh` | `Stop` | Once a composition exists, blocks finishing until `output/final.mp4` is a real video (ffprobe) |
| `rea_cache_hint.sh` | `PreToolUse` · `mcp__higgsfield.*` | Reminds the agent to reuse `assets/images/` before spending credits |

The hooks only act inside a ReelDNA workspace (a project with `motion/`, or a `.reeldna` marker). In every other project they exit immediately.

## Why not just HyperFrames?

[HyperFrames](https://github.com/heygen-com/hyperframes) renders HTML to video and ships great authoring skills. ReelDNA sits one step earlier: it turns *someone else's style* into a measurable contract, forces the agent to respect it (gates), audits the render against it, and packages it so you can make the 2nd to the 50th video in the same style.

**Best fit:** motion graphics, kinetic typography and narrated explainer reels, optionally over your own footage. Live-action editing styles can be analyzed but only reproduced as far as HTML compositing allows.

## What's inside

```text
reeldna/
├── skills/reeldna/SKILL.md  # the skill: 7-phase workflow + rules (any agent)
├── .claude-plugin/          # Claude Code plugin + marketplace manifests
├── hooks/
│   ├── hooks.json           # hook wiring for the Claude Code plugin
│   ├── claude-code/         # 3 guard scripts (bash) + manual settings.json snippet
│   ├── hermes/              # experimental
│   └── openclaw/            # experimental
├── templates/               # style_spec.template.json
├── examples/                # example spec; run-01 (3 references, full run); run-02 (one reference, engraving reel, EN + ES)
├── tests/hooks.test.sh      # 19 hook behavior tests
├── demo/film/               # the trailer's HyperFrames source
├── BRAND/                   # logo, palette, type
└── install.sh               # manual Claude Code install (alternative to the plugin)
```

## Compatibility

| Agent | Skill (`npx skills add`) | Enforced gates |
|---|---|---|
| Codex · Cursor · Gemini CLI · GitHub Copilot · Antigravity · Windsurf | ✅ install verified | instructions only |
| Claude Code | ✅ install verified (or plugin) | ✅ hooks, covered by `tests/hooks.test.sh` |
| OpenCode · Cline · Goose · Kiro · Roo · Zed and 60+ more | ✅ supported by the installer | instructions only |
| Hermes Agent · OpenClaw | ✅ supported by the installer | 🧪 experimental hook ports |

Details: [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md).

## Status, honestly

**Beta, validated once end-to-end.** [Run 01](examples/run-01/README.md) took three real reference reels through all 7 phases. Both gates fired as designed, the parity audit caught a real mismatch (0.13 vs 0.60 cuts/s), and one correction iteration brought the render to the spec on every measured metric. The style was then packaged as a reusable skill. [Run 02](examples/run-02/README.md) copied the style of one specific reel into an English and Spanish engraving piece built from public-domain art, with local music. Still to come: runs in the image and own-footage modes, runs in other agents, and gates exercised inside a live plugin session. Run reports are the most useful contribution ([template](.github/ISSUE_TEMPLATE/run_report.md)).

## Responsible use

ReelDNA extracts **structure, timing and visual language**: never scripts, voices, music, logos or footage from the references. The skill tells the agent to download only references you're allowed to analyze, respect each platform's terms, never bypass logins or protections, keep references out of the output and the repo, and announce any paid generation before running it.

Creators: if you believe ReelDNA was used to copy your work rather than learn from its structure, open an issue and we will help however we can.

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
