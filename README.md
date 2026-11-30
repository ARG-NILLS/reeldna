<p align="center">
  <img src="assets/banner.svg" alt="ReelDNA — reverse-engineer any reel's editing style into a reusable AI agent skill" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-14E39A?style=flat-square&labelColor=0B0D12"></a>
  <img alt="Claude Code skill" src="https://img.shields.io/badge/Claude%20Code-skill%20%2B%20hooks-8B6CFF?style=flat-square&labelColor=0B0D12">
  <img alt="Engine: HyperFrames" src="https://img.shields.io/badge/engine-HyperFrames-14E39A?style=flat-square&labelColor=0B0D12">
  <img alt="Status: beta" src="https://img.shields.io/badge/status-beta-F2A623?style=flat-square&labelColor=0B0D12">
</p>

<p align="center">
  <a href="assets/demo/reeldna-trailer.mp4"><img src="assets/demo/reeldna-trailer.gif" alt="ReelDNA trailer (22 s)" width="100%"></a>
  <br><sub>The trailer above is a ReelDNA run: one reference showreel → <code>style_spec.json</code> → HyperFrames. <a href="assets/demo/reeldna-trailer.mp4">MP4 with sound</a> · <a href="demo/film">source</a></sub>
</p>

<p align="center">
  <b>English</b> · <a href="README.es.md">Español</a>
</p>

---

**ReelDNA** teaches your AI coding agent to watch three reference reels, extract the *grammar* that makes them work (cut rhythm, typography, palette, transitions, hook), and produce brand-new videos in that style, with no manual editor.

It is an **Agent Skill** (`SKILL.md`) plus **guard hooks**. It is not an MCP server and it ships no binaries.

> **You give it:** 3 reference videos + a script.
> **It gives you:** `style_spec.json` (the style contract) and a rendered `final.mp4`, then packages the style as a reusable skill.

## How it works

<p align="center">
  <img src="assets/pipeline.svg" alt="ReelDNA pipeline: 3 references, contact sheet, style_spec.json, HyperFrames, final.mp4" width="100%">
</p>

The amber **gate** steps are enforced by hooks: the agent cannot compose without a `style_spec.json`, and cannot finish without a valid `final.mp4`.

The method combines two ideas:

| Layer | Idea | In ReelDNA |
|---|---|---|
| **REA** (Reverse Engineer Anything) | Decompose without source code, verify parity | Frames → contact sheet → measurable `style_spec.json` → audit of the render against it |
| **RAE** (Reverse API Engineer) | Wrap every external tool as a deterministic contract with a fallback | `gallery-dl`, `ffmpeg`, HyperFrames, Higgsfield MCP, Fish Audio, Pixabay, each with a local fallback |

## What's inside

```text
ReelDNA/
├── skills/reeldna/SKILL.md        # the brain: 7-phase workflow + rules
├── hooks/
│   ├── claude-code/               # 3 guard scripts + settings.json (tested)
│   ├── hermes/                    # experimental
│   └── openclaw/                  # experimental
├── templates/style_spec.template.json
├── examples/style_spec.example.json
├── docs/                          # install + compatibility
└── install.sh                     # one-command install for Claude Code
```

| Hook | Event | What it does |
|---|---|---|
| `rea_compose_gate.sh` | `PreToolUse` · `Write\|Edit` | Blocks writing to `composition/` if `analysis/style_spec.json` is missing |
| `rea_cache_hint.sh` | `PreToolUse` · `mcp__higgsfield.*` | Reminds the agent to reuse `assets/images/` before spending credits |
| `rea_stop_gate.sh` | `Stop` | Blocks finishing unless `output/final.mp4` exists, is non-empty and has a video stream (`ffprobe`) |

## Quick start

```bash
git clone https://github.com/<your-user>/reeldna.git
cd reeldna
bash install.sh
```

Then, inside Claude Code:

```text
/reverse-video   (or just: "replicate the style of these 3 reels: <links>")
```

`install.sh` copies the skill to `~/.claude/skills/reeldna/` and the hooks to `~/.claude/hooks/reverse-video/`, then prints the snippet to merge into your `settings.json`. It never edits your settings for you.

**Requirements:** `ffmpeg` + `ffprobe`, `node`/`npx`, `gallery-dl` (and `yt-dlp` for direct video downloads), plus the HyperFrames skills (`npx skills add heygen-com/hyperframes`). Optional: Higgsfield MCP (images), Fish Audio API (voice), Pixabay API (music).

Full steps: [docs/INSTALL.md](docs/INSTALL.md).

## Compatibility

| Agent | Skill | Hooks | Status |
|---|---|---|---|
| Claude Code | yes | yes | Hook scripts tested with simulated inputs |
| OpenAI Codex CLI / Cursor / Gemini CLI | yes (`SKILL.md`) | no | Skill only, untested |
| Hermes Agent | yes | experimental | Hook schema not verified |
| OpenClaw | yes | experimental | Hook schema not verified |

## Status, honestly

This is a **beta**. The hook scripts are tested; the full 7-phase pipeline has **not yet been validated end-to-end** on a public set of references. Issues and PRs with real-world runs are very welcome.

## Responsible use

ReelDNA extracts **structure, timing and visual language**, never scripts, brands or protected material from the references. Only use references you are allowed to analyze, and respect the terms of every platform you download from.

## Credits

- The 7-step workflow is adapted from Lorena Bordonaba's video [Ingeniería inversa para editar vídeos con Claude](https://www.youtube.com/watch?v=7Z8BTSx8TNs).
- Principles from [REA](https://github.com/songshikang0111/awesome-REA-cases/blob/main/INDEX.en.md) and [RAE](https://medium.com/@technicalbot/rae-termux-reverse-engineer-any-website-793c4f8fc292).
- Banner and diagrams use [Bricolage Grotesque](https://fonts.google.com/specimen/Bricolage+Grotesque), [Instrument Sans](https://fonts.google.com/specimen/Instrument+Sans) and [Geist Mono](https://github.com/vercel/geist-font) (SIL OFL 1.1), converted to outlines.
- Trailer structure extracted (not copied) from the [Prompt Motion showreel prompt](https://prompt-motion.com/samuel-spitz-974923) by Samuel Spitz. Sound effects: HyperFrames bundled offline set.
- Rendering by [HyperFrames](https://github.com/heygen-com/hyperframes) (HeyGen); check its license before redistributing derived work.

## Brand

Logo, palette and type rules live in [`BRAND/`](BRAND/BRAND.md).

## License

[MIT](LICENSE)
