<p align="center">
  <img src="assets/banner.svg" alt="ReelDNA — reverse-engineer a reel's editing style into a reusable AI agent skill" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-14E39A?style=flat-square&labelColor=0B0D12"></a>
  <a href="https://github.com/ARG-NILLS/reeldna/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/ARG-NILLS/reeldna/ci.yml?branch=main&style=flat-square&labelColor=0B0D12&label=hook%20tests"></a>
  <img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin%20%C2%B7%20skill%20%2B%20hooks-8B6CFF?style=flat-square&labelColor=0B0D12">
  <img alt="Engine: HyperFrames" src="https://img.shields.io/badge/engine-HyperFrames-14E39A?style=flat-square&labelColor=0B0D12">
  <img alt="Status: beta" src="https://img.shields.io/badge/status-beta-F5A524?style=flat-square&labelColor=0B0D12">
</p>

<p align="center">
  <a href="assets/demo/reeldna-trailer.mp4"><img src="assets/demo/reeldna-trailer.gif" alt="ReelDNA trailer (22 s)" width="100%"></a>
  <br><sub>Trailer made with ReelDNA's method: a style decomposed into <a href="demo/film/analysis/style_spec.json"><code>style_spec.json</code></a>, then composed and rendered with HyperFrames. A single-reference, 16:9 demo, not a full 3-reference run. <a href="assets/demo/reeldna-trailer.mp4">MP4 with sound</a> · <a href="demo/film">source</a></sub>
</p>

<p align="center">
  <b>English</b> · <a href="README.es.md">Español</a>
</p>

---

**ReelDNA** teaches your AI coding agent to watch three reference reels, extract the *grammar* that makes them work (cut rhythm, typography, palette, transitions, hook), and produce brand-new videos in that style, without a manual editor.

> **You give it:** 3 reference videos + a script.
> **It gives you:** a contact sheet, `style_spec.json` (the style contract), a rendered `final.mp4`, and a reusable skill that makes the next video from just a new script.

It is a **Claude Code plugin**: one Agent Skill (`SKILL.md`) plus three guard hooks. No MCP server, no binaries, no accounts, and ReelDNA itself collects nothing (HyperFrames has its own opt-out telemetry: `npx hyperframes telemetry`).

## Install

```bash
claude plugin marketplace add ARG-NILLS/reeldna
claude plugin install reeldna@reeldna
npx skills add heygen-com/hyperframes   # the render engine ReelDNA drives
```

Start a new Claude Code session and ask:

```text
replicate the style of these 3 reels: <link> <link> <link>
```

Or invoke it directly: `/reeldna:reeldna` with the plugin, `/reeldna` with the manual install (plugin skills are namespaced).

The agent first asks for your script and a production mode: **hybrid with images**, **100% HTML motion graphics** (no credits), or **edit your own footage**.

Needs `ffmpeg`/`ffprobe`, `node`/`npx` and Python 3 (`pip install gallery-dl yt-dlp`). Manual install, Windows notes and other agents: [docs/INSTALL.md](docs/INSTALL.md).

### Try it in 5 minutes (no downloads, no credits)

Skip the reference analysis and start from the example spec:

```bash
mkdir -p motion/analysis
curl -fsSL https://raw.githubusercontent.com/ARG-NILLS/reeldna/main/examples/style_spec.example.json   -o motion/analysis/style_spec.json
```

Then ask Claude Code: *"Use ReelDNA in 100% HTML motion graphics mode with the existing motion/analysis/style_spec.json and make a 10-second reel from this script: ..."*

You get a vertical `motion/output/final.mp4` built from the spec, and you can watch both gates work along the way.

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

The amber **gate** steps are enforced by hooks on the agent's file-writing tools and on finishing a turn. They are guardrails for a cooperative agent, not a sandbox (a shell command can still write files):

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
├── .claude-plugin/          # plugin + marketplace manifests
├── skills/reeldna/SKILL.md  # the 7-phase workflow + rules
├── hooks/
│   ├── hooks.json           # plugin hook wiring
│   ├── claude-code/         # 3 guard scripts + manual settings.json snippet
│   ├── hermes/              # experimental
│   └── openclaw/            # experimental
├── templates/               # style_spec.template.json
├── examples/                # a fictional style_spec.example.json to start from
├── tests/hooks.test.sh      # 19 hook behavior tests
├── demo/film/               # the trailer's HyperFrames source
├── BRAND/                   # logo, palette, type
└── install.sh               # manual install (alternative to the plugin)
```

## Compatibility

| Agent | Skill | Hooks |
|---|---|---|
| Claude Code | yes | yes, covered by `tests/hooks.test.sh` |
| Codex CLI / Cursor / Gemini CLI | yes (`SKILL.md` format) | no |
| Hermes Agent / OpenClaw | yes | experimental, schema not verified |

Details: [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md).

## Status, honestly

**Beta.** The hooks are covered by tests and the plugin installs cleanly. The full 7-phase pipeline has **not yet been validated end-to-end on three real references**; the trailer is a single-reference demo. Real-world run reports are the most useful contribution ([template](.github/ISSUE_TEMPLATE/run_report.md)).

## Responsible use

ReelDNA extracts **structure, timing and visual language**: never scripts, voices, music, logos or footage from the references. The skill tells the agent to download only references you're allowed to analyze, respect each platform's terms, never bypass logins or protections, keep references out of the output and the repo, and announce any paid generation before running it.

Creators: if you believe ReelDNA was used to copy your work rather than learn from its structure, open an issue and we will help however we can.

## Credits

- 7-step workflow adapted from Lorena Bordonaba's [Ingeniería inversa para editar vídeos con Claude](https://www.youtube.com/watch?v=7Z8BTSx8TNs).
- Principles from [REA](https://github.com/songshikang0111/awesome-REA-cases/blob/main/INDEX.en.md) and [RAE](https://medium.com/@technicalbot/rae-termux-reverse-engineer-any-website-793c4f8fc292).
- Trailer structure decomposed (not copied) from the [Prompt Motion showreel](https://prompt-motion.com/samuel-spitz-974923) by Samuel Spitz; no footage or audio from it is used.
- Rendering by [HyperFrames](https://github.com/heygen-com/hyperframes) (HeyGen, Apache-2.0). Trailer SFX from the HyperFrames bundled library (Pixabay Content License, not redistributed; see [CREDITS](demo/film/assets/sfx/CREDITS.md)).
- Type: [Bricolage Grotesque](https://fonts.google.com/specimen/Bricolage+Grotesque), [Instrument Sans](https://fonts.google.com/specimen/Instrument+Sans), [Geist Mono](https://github.com/vercel/geist-font) (SIL OFL 1.1).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), the [code of conduct](CODE_OF_CONDUCT.md) and the [security policy](SECURITY.md). Brand rules live in [`BRAND/`](BRAND/BRAND.md).

## License

[MIT](LICENSE)
