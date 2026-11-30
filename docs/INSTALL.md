# Installing ReelDNA

ReelDNA is a skill (`skills/reeldna/SKILL.md`) plus guard hooks. Pick one path.

## Requirements

| Tool | Why | Install |
|---|---|---|
| `bash` | Hooks are bash scripts | macOS/Linux: built in. Windows: Git Bash (Claude Code on Windows uses it) |
| `ffmpeg` + `ffprobe` | Frame extraction, measurements, render check | `brew install ffmpeg` · `sudo apt install ffmpeg` · `winget install Gyan.FFmpeg` |
| `node` + `npx` | HyperFrames CLI | [nodejs.org](https://nodejs.org) |
| `python3` + `pip` | `gallery-dl` / `yt-dlp` downloads | `pip install gallery-dl yt-dlp` |
| HyperFrames skills | Composition and render engine | `npx skills add heygen-com/hyperframes` |

Optional, by production mode: Higgsfield MCP (image generation, credits), `FISH_AUDIO_API_KEY` (paid TTS), `PIXABAY_API_KEY` (music). Set API keys as environment variables; never commit them.

## A. Claude Code plugin (recommended)

```bash
claude plugin marketplace add ARG-NILLS/reeldna
claude plugin install reeldna@reeldna
```

Start a new session. The skill and all three hooks are active; no `settings.json` edit is needed. Disable any time with `claude plugin disable reeldna@reeldna`.

## B. Manual install for Claude Code

```bash
git clone https://github.com/ARG-NILLS/reeldna.git
cd reeldna
bash install.sh
```

`install.sh` copies the skill to `~/.claude/skills/reeldna/` and the hooks to `~/.claude/hooks/reeldna/` (or under `$CLAUDE_HOME` if set). It then prints a `hooks` block with the real install path. Merge that block into `~/.claude/settings.json` **without overwriting your existing hooks**: each event (`PreToolUse`, `Stop`) is an array, so append ReelDNA's entries to it. Check the result with `/hooks` inside Claude Code.

## C. Other agents (skill only)

`SKILL.md` follows the Agent Skills format, so agents that read it (Codex CLI, Cursor, Gemini CLI, Hermes, OpenClaw) can use the workflow. Copy `skills/reeldna/` into that agent's skills folder as described in its own documentation. The phase gates then rely on the agent following the skill; there are no enforced hooks.

Experimental hook ports (schemas not verified against their docs; read the files before using them):

- **Hermes:** `hooks/hermes/video_rea_guard.sh` + `hooks/hermes/config_snippet.yaml`. Advisory only: prints the cache hint and a warning, never blocks.
- **OpenClaw:** `hooks/openclaw/video-gates/` (`HOOK.md` + `handler.ts`). Stop gate only.

## When do the hooks activate?

Only inside a ReelDNA workspace: a project with a `motion/` folder (the skill creates it), or a project whose root contains a `.reeldna` marker file. Everywhere else they exit immediately, so a global install does not affect your other projects.

| Hook | Blocks when |
|---|---|
| Compose gate | A tool writes a file under `composition/` and `analysis/style_spec.json` is missing |
| Stop gate | `composition/index.html` exists and `output/final.mp4` is missing, empty or not a video. Lets the turn end on the second attempt (loop guard) |
| Cache hint | Never blocks; adds a reminder before Higgsfield calls when `assets/images/` has files |

## Verify

```bash
bash tests/hooks.test.sh
```
