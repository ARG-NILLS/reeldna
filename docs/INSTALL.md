# Installing ReelDNA

ReelDNA is an Agent Skill (`skills/reeldna/SKILL.md`) for any AI agent, plus optional guard hooks that enforce its gates. Pick one path.

## Requirements

| Tool | Why | Install |
|---|---|---|
| `bash` | Only for the enforced gates (hook scripts) | macOS/Linux: built in. Windows: Git Bash |
| `ffmpeg` + `ffprobe` | Frame extraction, measurements, render check | `brew install ffmpeg` · `sudo apt install ffmpeg` · `winget install Gyan.FFmpeg` |
| `node` + `npx` | HyperFrames CLI | [nodejs.org](https://nodejs.org) |
| `python3` + `pip` | `gallery-dl` / `yt-dlp` downloads | `pip install gallery-dl yt-dlp` |
| HyperFrames skills | Composition and render engine | `npx skills add heygen-com/hyperframes` |

Optional, by production mode: Higgsfield MCP (image generation, credits), `FISH_AUDIO_API_KEY` (paid TTS), `PIXABAY_API_KEY` (music). Set API keys as environment variables; never commit them.

## A. Any AI agent (recommended)

ReelDNA is a standard [Agent Skill](https://agentskills.io). The open-source [`skills` CLI](https://github.com/vercel-labs/skills) installs it into the skills folder of each agent it detects:

```bash
npx skills add ARG-NILLS/reeldna                       # project scope, detected agents
npx skills add ARG-NILLS/reeldna -g                    # user-wide
npx skills add ARG-NILLS/reeldna -a codex -a cursor    # specific agents
npx skills add heygen-com/hyperframes                  # render engine (required)
```

Verified installs: Codex, Cursor, Gemini CLI, GitHub Copilot, Antigravity, Windsurf and Claude Code. The CLI supports 70+ agents (OpenCode, Cline, Goose, Kiro, Roo, Zed, Continue, Amp, Qwen Code, Hermes Agent, OpenClaw…); run `npx skills add --help` for the current list.

In these agents the phase gates are **instructions** the agent follows from `SKILL.md`. For enforced gates, use Claude Code (B or C) or port the hooks to your agent (see D).

To install by hand instead, copy `skills/reeldna/` into the agent's skills folder as described in its documentation (for example `.agents/skills/reeldna/`).

## B. Claude Code plugin (skill + enforced gates)

```bash
claude plugin marketplace add ARG-NILLS/reeldna
claude plugin install reeldna@reeldna
```

Start a new session. The skill and all three hooks are active; no `settings.json` edit is needed. Disable any time with `claude plugin disable reeldna@reeldna`. If you also installed the skill with `npx skills`, that's fine: the hooks only come from the plugin.

## C. Manual install for Claude Code

```bash
git clone https://github.com/ARG-NILLS/reeldna.git
cd reeldna
bash install.sh
```

`install.sh` copies the skill to `~/.claude/skills/reeldna/` and the hooks to `~/.claude/hooks/reeldna/` (or under `$CLAUDE_HOME` if set). It then prints a `hooks` block with the real install path. Merge that block into `~/.claude/settings.json` **without overwriting your existing hooks**: each event (`PreToolUse`, `Stop`) is an array, so append ReelDNA's entries to it. Check the result with `/hooks` inside Claude Code.

## D. Enforced gates in other agents

The hook scripts in `hooks/claude-code/` are plain bash: they read a JSON event on stdin (`tool_input.file_path`, `stop_hook_active`), use `CLAUDE_PROJECT_DIR` or the current directory as the project root, and block with exit code 2. Any agent with pre-tool and stop hooks can call them through a small adapter. Contributions of tested adapters are welcome.

Experimental ports already in the repo (schemas not verified against their docs; read the files before using them):

- **Hermes Agent:** `hooks/hermes/video_rea_guard.sh` + `hooks/hermes/config_snippet.yaml`. Advisory only: prints the cache hint and a warning, never blocks.
- **OpenClaw:** `hooks/openclaw/video-gates/` (`HOOK.md` + `handler.ts`). Stop gate only.

## When do the enforced gates activate?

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
