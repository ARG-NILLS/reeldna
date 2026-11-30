# Compatibility

ReelDNA's core is a standard [Agent Skill](https://agentskills.io) (`SKILL.md`), so it is agent-agnostic. Enforced gates depend on each agent's hook system.

| Agent | Skill | How to install | Enforced gates |
|---|---|---|---|
| Codex (CLI / app) | ✅ verified | `npx skills add ARG-NILLS/reeldna -a codex` | instructions only |
| Cursor | ✅ verified | `npx skills add ARG-NILLS/reeldna -a cursor` | instructions only |
| Gemini CLI | ✅ verified | `npx skills add ARG-NILLS/reeldna -a gemini-cli` | instructions only |
| GitHub Copilot | ✅ verified | `npx skills add ARG-NILLS/reeldna -a github-copilot` | instructions only |
| Antigravity | ✅ verified | `npx skills add ARG-NILLS/reeldna -a antigravity` | instructions only |
| Windsurf | ✅ verified | `npx skills add ARG-NILLS/reeldna -a windsurf` | instructions only |
| Claude Code | ✅ verified | `npx skills add …` or `claude plugin install reeldna@reeldna` | ✅ with the plugin or `install.sh` (tested) |
| Hermes Agent | ✅ via installer | `npx skills add ARG-NILLS/reeldna -a hermes-agent` | 🧪 advisory port (`hooks/hermes/`) |
| OpenClaw | ✅ via installer | `npx skills add ARG-NILLS/reeldna -a openclaw` | 🧪 stop gate port (`hooks/openclaw/`) |
| OpenCode, Cline, Goose, Kiro, Roo, Zed, Continue, Amp, Qwen Code and 60+ more | ✅ via installer | `npx skills add ARG-NILLS/reeldna -a <agent>` | instructions only |

- **verified**: `npx skills add ARG-NILLS/reeldna` installed the skill into that agent's skills folder in our test.
- **via installer**: the agent is in the [`skills` CLI](https://github.com/vercel-labs/skills) list but we have not run the install for it yet.
- **instructions only**: the agent follows the gates written in `SKILL.md`; nothing stops it from skipping one.
- **tested** (hooks): `tests/hooks.test.sh` feeds the scripts crafted hook JSON on stdin and checks the exit codes (19 cases; CI runs them on every push). They have not yet been exercised through a complete real 7-phase session.

**Hermes and OpenClaw hook ports:** their hook schemas were not verified against their documentation. Treat those files as starting points.

**Porting the gates:** the scripts in `hooks/claude-code/` are plain bash (JSON on stdin, exit 2 to block). Any agent with pre-tool and stop hooks can reuse them through an adapter; see [INSTALL.md § D](INSTALL.md#d-enforced-gates-in-other-agents).

**Windows:** the hook scripts need `bash` (Git Bash works; that is where they were developed and tested). The skill itself has no OS requirement beyond `ffmpeg`, `node` and Python.
